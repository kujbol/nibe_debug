"""Data coordinator, persistent analytics engine, and local-first optimizer for NIBE Debug."""

from __future__ import annotations

from datetime import datetime, timedelta
import logging
from pathlib import Path
import time
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import ATTR_DEVICE_ID
from homeassistant.core import CALLBACK_TYPE, Event, HomeAssistant, callback
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.event import (
    async_track_state_change_event,
    async_track_time_interval,
)
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.util import dt as dt_util

from .analytics import (
    CycleSummary,
    EnergyAccumulators,
    InstantMetrics,
    TelemetrySnapshot,
    classify_anode_status,
    classify_g12w_slot,
    compute_baseline_comparison,
    compute_health_score,
    compute_instant_metrics,
    detect_hardware_faults,
    evaluate_cycles_and_decay,
    generate_recommendations,
    integrate_energy_step,
    is_defrost_active,
    to_dict,
)
from .const import (
    ALL_RECOMMENDED_REGISTERS,
    BUS_SATURATION_THRESHOLD,
    CONF_AUTO_ENABLE_ENTITIES,
    CONF_BASE_HEAT_OFFSET,
    CONF_BATTERY_SOC_ENTITY,
    CONF_BIVALENCE_TEMP,
    CONF_CHEAP_OFFSET_BOOST,
    CONF_CHEAP_PRICE_PLN,
    CONF_CLIMATE_ENTITY,
    CONF_EMITTER_TYPE,
    CONF_EXTERNAL_POWER_ENTITY,
    CONF_GRID_VOLTAGE,
    CONF_MAX_BACKUP_KW,
    CONF_NAME,
    CONF_NIBE_ENTRY_ID,
    CONF_NOMINAL_FLOW_L_MIN,
    CONF_PEAK_OFFSET_CUT,
    CONF_PEAK_PRICE_PLN,
    CONF_PV_POWER_ENTITY,
    CONF_TARIFF_MODE,
    CONF_WATER_HEATER_ENTITY,
    DEFAULT_AUTO_ENABLE_ENTITIES,
    DEFAULT_BASE_HEAT_OFFSET,
    DEFAULT_BIVALENCE_TEMP,
    DEFAULT_CHEAP_OFFSET_BOOST,
    DEFAULT_CHEAP_PRICE_PLN,
    DEFAULT_EMITTER_TYPE,
    DEFAULT_GRID_VOLTAGE,
    DEFAULT_MAX_BACKUP_KW,
    DEFAULT_NAME,
    DEFAULT_NIBE_MODEL_ID,
    DEFAULT_NOMINAL_FLOW_L_MIN,
    DEFAULT_PEAK_OFFSET_CUT,
    DEFAULT_PEAK_PRICE_PLN,
    DEFAULT_TARIFF_MODE,
    DOMAIN,
    EVENT_PROBLEM,
    HISTORY_MAX_POINTS,
    NIBE_INFO_ALARM_CODES,
    OPTIMIZER_WRITE_COOLDOWN_SECONDS,
    PROBLEM_HISTORY_MAX_ITEMS,
)
from .registers import (
    NibeDiscoveryResult,
    async_enable_recommended_entities,
    discover_nibe_entities,
    generate_log_set_content,
)

_LOGGER = logging.getLogger(__name__)

STORAGE_VERSION = 1
TICK_INTERVAL = timedelta(seconds=60)
HISTORY_BUCKET_SECONDS = 300  # 5-minute chart resolution
PERSIST_INTERVAL_SECONDS = 300


def _parse_float(raw: str | None) -> float | None:
    """Safely parse numeric state string."""
    if raw is None or raw in ("unknown", "unavailable", "none", ""):
        return None
    try:
        return float(raw)
    except (ValueError, TypeError):
        return None


def _parse_int(raw: str | None) -> int | None:
    """Safely parse integer state string."""
    val = _parse_float(raw)
    return int(round(val)) if val is not None else None


def _parse_power_kw(state_obj: Any) -> float | None:
    """Read a power sensor and normalize W vs kW to kW."""
    if state_obj is None:
        return None
    val = _parse_float(state_obj.state)
    if val is None:
        return None
    unit = str(state_obj.attributes.get("unit_of_measurement", "W")).strip().lower()
    if unit == "w":
        return val / 1000.0
    if unit == "mw":
        return val * 1000.0
    return val


class NibeDebugCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinator managing NIBE telemetry, COP/energy integration, diagnostics, and optimizer."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        config_data: dict[str, Any],
        sw_version: str = "0.1.0",
    ) -> None:
        """Initialize the NIBE Debug coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_{entry.entry_id}",
        )
        self.entry = entry
        self.config_data = config_data
        self.sw_version = sw_version
        self._store: Store[dict[str, Any]] = Store(
            hass, STORAGE_VERSION, f"{DOMAIN}_{entry.entry_id}"
        )

        # Persistent runtime state
        self.accumulators = EnergyAccumulators()
        self.history_24h: list[dict[str, Any]] = []
        self.energy_snapshots_24h: list[dict[str, Any]] = []
        self.start_events: list[float] = []
        self.run_durations_min: list[float] = []
        self.defrost_events: list[float] = []
        self.saved_baselines: list[dict[str, Any]] = []
        self.selected_baseline_id: str | None = None
        self.baseline_snapshot: dict[str, Any] | None = None
        self.problem_history: list[dict[str, Any]] = []

        # User-tunable runtime switches & numbers (persisted + overridden by entities)
        self.settings: dict[str, Any] = {
            "smart_optimizer": False,  # Strictly opt-in
            "immersion_guard": True,
            "g12w_thermal_shift": True,
            "bivalence_temp": float(config_data.get(CONF_BIVALENCE_TEMP, DEFAULT_BIVALENCE_TEMP)),
            "cheap_offset_boost": int(config_data.get(CONF_CHEAP_OFFSET_BOOST, DEFAULT_CHEAP_OFFSET_BOOST)),
            "base_heat_offset": int(config_data.get(CONF_BASE_HEAT_OFFSET, DEFAULT_BASE_HEAT_OFFSET)),
        }

        # Ephemeral tracking state
        self._discovery: NibeDiscoveryResult | None = None
        self._last_tick_ts: float | None = None
        self._last_persist_ts: float = 0.0
        self._last_bucket_ts: float = 0.0
        self._prev_cpr_running: bool = False
        self._current_run_start_ts: float | None = None
        self._prev_defrost_active: bool = False
        self._icing_duration_min: float = 0.0
        self._dhw_cycle_start_ts: float | None = None
        self._dhw_cycle_start_bt2: float | None = None
        self._dhw_heating_supply_rise_c: float | None = None
        self._last_write_ts: dict[int, float] = {}
        self._last_write_val: dict[int, Any] = {}
        self._last_optimizer_action: str = "idle"
        self._unsub_listeners: list[CALLBACK_TYPE] = []
        self._active_alert_map: dict[str, dict[str, Any]] = {}
        self._active_rec_map: dict[str, dict[str, Any]] = {}
        self._problem_tracking_initialized: bool = False
        self._prev_battery_soc: float | None = None

    @property
    def device_name(self) -> str:
        """Return configured device name."""
        return str(self.config_data.get(CONF_NAME) or DEFAULT_NAME)

    @property
    def device_info(self) -> DeviceInfo:
        """Return device info linking all entities under one HA device."""
        return DeviceInfo(
            identifiers={(DOMAIN, self.entry.entry_id)},
            name=self.device_name,
            manufacturer="NIBE / Local Debug",
            model="BA-SVM 10-200 / VVM320 + EB101",
            sw_version=self.sw_version,
        )

    async def async_setup(self) -> None:
        """Load persisted history/counters, auto-enable entities if requested, and subscribe."""
        stored = await self._store.async_load()
        if isinstance(stored, dict):
            self._restore_state(stored)

        if self.config_data.get(CONF_AUTO_ENABLE_ENTITIES, DEFAULT_AUTO_ENABLE_ENTITIES):
            await async_enable_recommended_entities(
                self.hass,
                nibe_entry_id=self.config_data.get(CONF_NIBE_ENTRY_ID),
                include_tier2=True,
            )

        self._refresh_discovery()
        self._subscribe_entities()

        self._unsub_listeners.append(
            async_track_time_interval(self.hass, self._async_on_tick, TICK_INTERVAL)
        )
        await self._async_evaluate_and_publish(run_optimizer=False)

    def _restore_state(self, stored: dict[str, Any]) -> None:
        """Restore accumulators, rolling buffers, and user settings from HA storage."""
        acc_data = stored.get("accumulators", {})
        if isinstance(acc_data, dict):
            for field_name in (
                "heating_el_kwh",
                "dhw_el_kwh",
                "immersion_el_kwh",
                "defrost_el_kwh",
                "heating_th_kwh",
                "dhw_th_kwh",
                "cop_heating_el_kwh",
                "cop_heating_th_kwh",
                "cop_dhw_el_kwh",
                "cop_dhw_th_kwh",
                "cop_defrost_el_kwh",
                "cop_valid_hours",
                "g12w_cheap_el_kwh",
                "g12w_peak_el_kwh",
                "pv_covered_el_kwh",
                "battery_covered_el_kwh",
                "total_cost_pln",
                "gross_cost_pln",
                "hdd_accumulated",
            ):
                if field_name in acc_data and isinstance(acc_data[field_name], (int, float)):
                    setattr(self.accumulators, field_name, float(acc_data[field_name]))
            if isinstance(acc_data.get("battery_avg_price_pln"), (int, float)):
                self.accumulators.battery_avg_price_pln = float(acc_data["battery_avg_price_pln"])
            if "gross_cost_pln" not in acc_data:
                self.accumulators.gross_cost_pln = self.accumulators.total_cost_pln

        if isinstance(stored.get("history_24h"), list):
            self.history_24h = stored["history_24h"][-HISTORY_MAX_POINTS:]
            if self.history_24h:
                self._last_bucket_ts = float(self.history_24h[-1].get("ts", 0.0))

        if isinstance(stored.get("energy_snapshots_24h"), list):
            self.energy_snapshots_24h = stored["energy_snapshots_24h"][-HISTORY_MAX_POINTS:]

        if isinstance(stored.get("start_events"), list):
            self.start_events = [float(x) for x in stored["start_events"][-200:]]

        if isinstance(stored.get("run_durations_min"), list):
            self.run_durations_min = [float(x) for x in stored["run_durations_min"][-100:]]

        if isinstance(stored.get("defrost_events"), list):
            self.defrost_events = [float(x) for x in stored["defrost_events"][-100:]]

        def _is_premature_baseline(snap_b: dict[str, Any]) -> bool:
            return (
                (snap_b.get("sample_hours") or 0.0) < 2.0
                and snap_b.get("cop_24h") is None
                and snap_b.get("el_kwh_per_hdd") is None
            )

        if isinstance(stored.get("saved_baselines"), list):
            self.saved_baselines = [
                dict(item)
                for item in stored["saved_baselines"][-20:]
                if isinstance(item, dict) and not _is_premature_baseline(item)
            ]

        if isinstance(stored.get("selected_baseline_id"), str):
            self.selected_baseline_id = stored["selected_baseline_id"]

        if not self.saved_baselines and isinstance(stored.get("baseline_snapshot"), dict):
            snap_b = dict(stored["baseline_snapshot"])
            if not _is_premature_baseline(snap_b):
                snap_b.setdefault("id", "baseline_1")
                snap_b.setdefault("name", "Day 1 Baseline")
                self.saved_baselines = [snap_b]
                self.selected_baseline_id = snap_b["id"]

        self._sync_selected_baseline()

        if isinstance(stored.get("problem_history"), list):
            self.problem_history = [
                dict(item)
                for item in stored["problem_history"][-PROBLEM_HISTORY_MAX_ITEMS:]
                if isinstance(item, dict)
            ]

        saved_settings = stored.get("settings")
        if isinstance(saved_settings, dict):
            for key in self.settings:
                if key in saved_settings:
                    self.settings[key] = saved_settings[key]

    async def _async_persist(self, force: bool = False) -> None:
        """Persist state periodically or on forced shutdown/update."""
        now_mono = time.monotonic()
        if not force and (now_mono - self._last_persist_ts) < PERSIST_INTERVAL_SECONDS:
            return
        self._last_persist_ts = now_mono
        payload = {
            "accumulators": to_dict(self.accumulators),
            "history_24h": self.history_24h[-HISTORY_MAX_POINTS:],
            "energy_snapshots_24h": self.energy_snapshots_24h[-HISTORY_MAX_POINTS:],
            "start_events": self.start_events[-200:],
            "run_durations_min": self.run_durations_min[-100:],
            "defrost_events": self.defrost_events[-100:],
            "saved_baselines": self.saved_baselines[-20:],
            "selected_baseline_id": self.selected_baseline_id,
            "baseline_snapshot": self.baseline_snapshot,
            "problem_history": self.problem_history[-PROBLEM_HISTORY_MAX_ITEMS:],
            "settings": self.settings,
        }
        await self._store.async_save(payload)

    def _refresh_discovery(self) -> NibeDiscoveryResult:
        """Refresh Entity Registry discovery for NIBE registers."""
        self._discovery = discover_nibe_entities(
            self.hass,
            nibe_entry_id=self.config_data.get(CONF_NIBE_ENTRY_ID),
        )
        return self._discovery

    def _watched_entity_ids(self) -> list[str]:
        """Collect all entity IDs whose state changes should update analytics."""
        ids: set[str] = set()
        if self._discovery:
            for item in self._discovery.by_register.values():
                if not item.disabled:
                    ids.add(item.entity_id)
        for conf_key in (
            CONF_CLIMATE_ENTITY,
            CONF_WATER_HEATER_ENTITY,
            CONF_EXTERNAL_POWER_ENTITY,
            CONF_PV_POWER_ENTITY,
            CONF_BATTERY_SOC_ENTITY,
        ):
            val = self.config_data.get(conf_key)
            if isinstance(val, str) and val.strip():
                ids.add(val.strip())
        return sorted(ids)

    def _subscribe_entities(self) -> None:
        """Subscribe to relevant NIBE and optional FoxESS/power entities."""
        watched = self._watched_entity_ids()
        if watched:
            self._unsub_listeners.append(
                async_track_state_change_event(self.hass, watched, self._async_on_entity_change)
            )

    def _resubscribe_entities(self) -> None:
        """Rebuild entity subscriptions after enabling NIBE entities."""
        for unsub in self._unsub_listeners:
            unsub()
        self._unsub_listeners.clear()
        self._subscribe_entities()
        self._unsub_listeners.append(
            async_track_time_interval(self.hass, self._async_on_tick, TICK_INTERVAL)
        )

    @callback
    def _async_on_entity_change(self, _event: Event) -> None:
        """Schedule fast refresh when tracked NIBE or solar entities update."""
        self.hass.async_create_task(self._async_evaluate_and_publish(run_optimizer=False))

    async def _async_on_tick(self, _now: datetime) -> None:
        """Periodic 60-second evaluation, integration, and optional optimizer tick."""
        await self._async_evaluate_and_publish(run_optimizer=True)

    def _get_reg_state(self, address: int) -> Any:
        """Return HA State object for a discovered NIBE register."""
        if not self._discovery:
            return None
        info = self._discovery.by_register.get(address)
        if not info or info.disabled:
            return None
        return self.hass.states.get(info.entity_id)

    def _read_reg_float(self, address: int) -> float | None:
        """Read float value from a NIBE register entity."""
        st = self._get_reg_state(address)
        return _parse_float(st.state if st else None)

    def _read_reg_str(self, address: int) -> str | None:
        """Read string value from a NIBE register entity."""
        st = self._get_reg_state(address)
        if st is None or st.state in ("unknown", "unavailable", "none", ""):
            return None
        return str(st.state)

    def _build_snapshot(self) -> TelemetrySnapshot:
        """Gather normalized instantaneous readings from HA states."""
        climate_id = self.config_data.get(CONF_CLIMATE_ENTITY)
        climate_state = self.hass.states.get(climate_id) if climate_id else None
        room_temp = None
        target_room_temp = None
        if climate_state is not None:
            room_temp = _parse_float(
                str(climate_state.attributes.get("current_temperature", ""))
            )
            target_room_temp = _parse_float(
                str(climate_state.attributes.get("temperature", ""))
            )

        ext_power_id = self.config_data.get(CONF_EXTERNAL_POWER_ENTITY)
        pv_id = self.config_data.get(CONF_PV_POWER_ENTITY)
        soc_id = self.config_data.get(CONF_BATTERY_SOC_ENTITY)

        external_power_kw = _parse_power_kw(
            self.hass.states.get(ext_power_id) if ext_power_id else None
        )
        pv_power_kw = _parse_power_kw(self.hass.states.get(pv_id) if pv_id else None)
        battery_soc = _parse_float(
            self.hass.states.get(soc_id).state if soc_id and self.hass.states.get(soc_id) else None
        )
        grid_import_kw = None
        if isinstance(pv_id, str) and "pv_power_" in pv_id:
            suffix = pv_id.split("pv_power_", 1)[1]
            grid_import_kw = _parse_power_kw(
                self.hass.states.get(f"sensor.{suffix}_grid_consumption")
            )

        hm_heat = self._read_reg_float(42395)
        if hm_heat is None or hm_heat <= 0.0:
            hm_heat = self._read_reg_float(44300)
        hm_hw = self._read_reg_float(42393)
        if hm_hw is None or hm_hw <= 0.0:
            hm_hw = self._read_reg_float(44298)

        return TelemetrySnapshot(
            bt1_outdoor=self._read_reg_float(40004),
            bt2_supply=self._read_reg_float(40008),
            bt3_return=self._read_reg_float(40012),
            calc_supply_s1=self._read_reg_float(43009),
            bt7_hw_top=self._read_reg_float(40013),
            bt6_hw_load=self._read_reg_float(40014),
            bf1_flow=self._read_reg_float(40072),
            degree_minutes=self._read_reg_float(43005),
            int_add_power=self._read_reg_float(43084),
            prio=self._read_reg_str(43086),
            supply_pump_speed=self._read_reg_float(43437),
            bt12_condenser_out=self._read_reg_float(44058),
            bt14_hot_gas=self._read_reg_float(44059),
            bt16_evaporator=self._read_reg_float(44363),
            cpr_freq=self._read_reg_float(44701),
            defrosting=self._read_reg_str(44703),
            eb101_current=self._read_reg_float(44866),
            alarm=_parse_int(self._read_reg_str(45001)),
            eb101_alarm=_parse_int(self._read_reg_str(44075)),
            inverter_temp=self._read_reg_float(44978),
            hm_heat_cpr=self._read_reg_float(44308),
            hm_heat_total=hm_heat,
            hm_hw_cpr=self._read_reg_float(44306),
            hm_hw_total=hm_hw,
            cpr_starts=_parse_int(self._read_reg_str(44069)),
            heat_curve_s1=self._read_reg_float(47007),
            heat_offset_s1=self._read_reg_float(47011),
            hw_comfort_mode=self._read_reg_str(47041),
            dm_start_heating=self._read_reg_float(47206),
            max_int_add_power=self._read_reg_float(47212),
            stop_temp_additive=self._read_reg_float(47376),
            room_temp=room_temp,
            target_room_temp=target_room_temp,
            anode_status=self._read_reg_str(40074),
            external_power_kw=external_power_kw,
            pv_power_kw=pv_power_kw,
            battery_soc=battery_soc,
            bt63_supply=self._read_reg_float(40121),
            bt25_supply=self._read_reg_float(40071),
            eb101_bt3_return=self._read_reg_float(44055),
            eb101_charge_pump_speed=self._read_reg_float(44396),
            eb101_calc_power=self._read_reg_float(44706),
            hm_sys_heat_total=self._read_reg_float(42439),
            hm_sys_hw_total=self._read_reg_float(42437),
            cpr_tot_hours=self._read_reg_float(44071),
            cpr_hw_hours=self._read_reg_float(44073),
            grid_import_kw=grid_import_kw,
        )

    def _effective_analytics_config(self) -> dict[str, Any]:
        """Merge static entry configuration with dynamic runtime number settings."""
        return {
            "emitter_type": self.config_data.get(CONF_EMITTER_TYPE, DEFAULT_EMITTER_TYPE),
            "tariff_mode": self.config_data.get(CONF_TARIFF_MODE, DEFAULT_TARIFF_MODE),
            "cheap_price_pln": float(self.config_data.get(CONF_CHEAP_PRICE_PLN, DEFAULT_CHEAP_PRICE_PLN)),
            "peak_price_pln": float(self.config_data.get(CONF_PEAK_PRICE_PLN, DEFAULT_PEAK_PRICE_PLN)),
            "grid_voltage": float(self.config_data.get(CONF_GRID_VOLTAGE, DEFAULT_GRID_VOLTAGE)),
            "nominal_flow_l_min": float(self.config_data.get(CONF_NOMINAL_FLOW_L_MIN, DEFAULT_NOMINAL_FLOW_L_MIN)),
            "bivalence_temp": float(self.settings["bivalence_temp"]),
        }

    def _update_edge_trackers(
        self,
        snap: TelemetrySnapshot,
        metrics: InstantMetrics,
        now_ts: float,
        dt_seconds: float,
    ) -> None:
        """Track compressor start/stop edges, defrost edges, icing, and 3-way valve anomalies."""
        cpr_running = (snap.cpr_freq or 0.0) >= 15.0 or metrics.mode in ("space_heating", "dhw", "defrost")
        if cpr_running and not self._prev_cpr_running:
            self.start_events.append(now_ts)
            self._current_run_start_ts = now_ts
        elif not cpr_running and self._prev_cpr_running and self._current_run_start_ts is not None:
            dur_min = (now_ts - self._current_run_start_ts) / 60.0
            if 0.5 <= dur_min <= 1440.0:
                self.run_durations_min.append(round(dur_min, 1))
            self._current_run_start_ts = None
        self._prev_cpr_running = cpr_running

        defrost_now = metrics.mode == "defrost"
        if defrost_now and not self._prev_defrost_active:
            self.defrost_events.append(now_ts)
            self._icing_duration_min = 0.0
        self._prev_defrost_active = defrost_now

        # Evaporator icing duration tracker
        if (
            not defrost_now
            and snap.bt1_outdoor is not None
            and snap.bt1_outdoor < 5.0
            and metrics.evaporator_depression is not None
            and metrics.evaporator_depression > 12.0
            and dt_seconds > 0
        ):
            self._icing_duration_min += min(dt_seconds / 60.0, 15.0)
        elif defrost_now or (metrics.evaporator_depression is not None and metrics.evaporator_depression <= 8.0):
            self._icing_duration_min = 0.0

        # Weeping 3-way valve tracker during DHW mode
        if metrics.mode == "dhw" and snap.bt2_supply is not None:
            if self._dhw_cycle_start_ts is None:
                self._dhw_cycle_start_ts = now_ts
                self._dhw_cycle_start_bt2 = snap.bt2_supply
                self._dhw_heating_supply_rise_c = 0.0
            elif (now_ts - self._dhw_cycle_start_ts) >= 600 and self._dhw_cycle_start_bt2 is not None:
                self._dhw_heating_supply_rise_c = round(snap.bt2_supply - self._dhw_cycle_start_bt2, 2)
        else:
            self._dhw_cycle_start_ts = None
            self._dhw_cycle_start_bt2 = None
            self._dhw_heating_supply_rise_c = None

        # Trim 48h event lists
        cutoff_48h = now_ts - 172800.0
        self.start_events = [t for t in self.start_events if t >= cutoff_48h]
        self.defrost_events = [t for t in self.defrost_events if t >= cutoff_48h]

    def _compute_energy_24h(
        self,
        now_ts: float,
        snap: TelemetrySnapshot,
        metrics: InstantMetrics,
    ) -> dict[str, Any]:
        """Compute rolling 24h energy breakdown, COP, weather-normalized metrics, and calibration."""
        cutoff = now_ts - 86400.0
        baseline = None
        for item in self.energy_snapshots_24h:
            if item.get("ts", 0) >= cutoff:
                baseline = item
                break

        sample_hours = (
            round(max(0.0, (now_ts - float(baseline["ts"])) / 3600.0), 2)
            if baseline and baseline.get("ts") is not None
            else 0.0
        )

        def delta(field_name: str, current_val: float) -> float:
            if baseline is None:
                return round(max(0.0, current_val), 3)
            return round(max(0.0, current_val - float(baseline.get(field_name, 0.0))), 3)

        cop_baseline = None
        for item in self.energy_snapshots_24h:
            if item.get("ts", 0) >= cutoff and "cop_heating_el" in item:
                cop_baseline = item
                break

        def cop_delta(field_name: str, current_val: float) -> float:
            if cop_baseline is None:
                return round(max(0.0, current_val), 3)
            return round(max(0.0, current_val - float(cop_baseline.get(field_name, 0.0))), 3)

        heat_el = delta("heating_el", self.accumulators.heating_el_kwh)
        dhw_el = delta("dhw_el", self.accumulators.dhw_el_kwh)
        imm_el = delta("immersion_el", self.accumulators.immersion_el_kwh)
        defrost_el = delta("defrost_el", self.accumulators.defrost_el_kwh)
        heat_th = delta("heating_th", self.accumulators.heating_th_kwh)
        dhw_th = delta("dhw_th", self.accumulators.dhw_th_kwh)
        c_heat_el = cop_delta("cop_heating_el", self.accumulators.cop_heating_el_kwh)
        c_heat_th = cop_delta("cop_heating_th", self.accumulators.cop_heating_th_kwh)
        c_dhw_el = cop_delta("cop_dhw_el", self.accumulators.cop_dhw_el_kwh)
        c_dhw_th = cop_delta("cop_dhw_th", self.accumulators.cop_dhw_th_kwh)
        c_def_el = cop_delta("cop_defrost_el", self.accumulators.cop_defrost_el_kwh)
        cop_window_h = cop_delta("cop_valid_h", self.accumulators.cop_valid_hours)
        c_total_el = round(c_heat_el + c_dhw_el + c_def_el, 3)
        c_total_th = round(c_heat_th + c_dhw_th, 3)
        cheap_el = delta("g12w_cheap", self.accumulators.g12w_cheap_el_kwh)
        peak_el = delta("g12w_peak", self.accumulators.g12w_peak_el_kwh)
        pv_el = delta("pv_covered", self.accumulators.pv_covered_el_kwh)
        battery_el = delta("battery_covered", self.accumulators.battery_covered_el_kwh)
        cost_pln = round(delta("cost_pln", self.accumulators.total_cost_pln), 2)
        gross_cost_pln = round(delta("gross_cost_pln", self.accumulators.gross_cost_pln), 2)
        cost_savings_pln = round(max(0.0, gross_cost_pln - cost_pln), 2)
        hdd = round(delta("hdd", self.accumulators.hdd_accumulated), 3)

        total_el = round(heat_el + dhw_el + defrost_el, 3)
        total_th = round(heat_th + dhw_th, 3)

        heating_share_pct = round((heat_el / total_el) * 100.0, 1) if total_el > 0.05 else None
        dhw_share_pct = round((dhw_el / total_el) * 100.0, 1) if total_el > 0.05 else None

        cop_24h = round(c_total_th / c_total_el, 2) if c_total_el >= 0.2 and c_total_th > 0 else None
        heat_cop = round(c_heat_th / c_heat_el, 2) if c_heat_el >= 0.2 and c_heat_th > 0 else None
        dhw_cop = round(c_dhw_th / c_dhw_el, 2) if c_dhw_el >= 0.1 and c_dhw_th > 0 else None

        cheap_plus_peak = cheap_el + peak_el
        cheap_share = round((cheap_el / cheap_plus_peak) * 100.0, 1) if cheap_plus_peak > 0.05 else None
        peak_share = round(100.0 - cheap_share, 1) if cheap_share is not None else None

        cost_per_kwh_th = round(cost_pln / total_th, 3) if total_th >= 0.5 else None
        thermal_per_hdd = round(heat_th / hdd, 2) if hdd >= 0.5 and heat_th > 0 else None
        el_kwh_per_hdd = round(total_el / hdd, 2) if hdd >= 0.3 and total_el > 0 else None
        heating_el_per_hdd = (
            round((heat_el + defrost_el) / hdd, 2)
            if hdd >= 0.3 and (heat_el + defrost_el) > 0
            else None
        )

        recent_hist = [p for p in self.history_24h if p.get("ts", 0) >= cutoff]
        bt1_vals = [float(p["bt1"]) for p in recent_hist if isinstance(p.get("bt1"), (int, float))]
        avg_outdoor_c = (
            round(sum(bt1_vals) / len(bt1_vals), 1)
            if bt1_vals
            else snap.bt1_outdoor
        )
        min_outdoor_c = round(min(bt1_vals), 1) if bt1_vals else snap.bt1_outdoor
        max_outdoor_c = round(max(bt1_vals), 1) if bt1_vals else snap.bt1_outdoor
        carnot_vals = [
            float(p["carnot_pct"])
            for p in recent_hist
            if isinstance(p.get("carnot_pct"), (int, float))
        ]
        avg_carnot_pct = (
            round(sum(carnot_vals) / len(carnot_vals), 1)
            if carnot_vals
            else metrics.carnot_efficiency_pct
        )

        # Cross-check calculated thermal kWh against NIBE internal Heat Meters (EB101 42395/42393 or System 42439/42437)
        nibe_hm_th_kwh: float | None = None
        agreement_pct: float | None = None
        cal_status = "collecting"
        hm_heat_cur = snap.hm_heat_total if (snap.hm_heat_total or 0) > 0 else snap.hm_sys_heat_total
        hm_hw_cur = snap.hm_hw_total if (snap.hm_hw_total or 0) > 0 else snap.hm_sys_hw_total
        if baseline is not None:
            hm_heat_d = 0.0
            hm_hw_d = 0.0
            has_hm = False
            base_heat = baseline.get("hm_heat_total")
            if base_heat is None or base_heat == 0:
                base_heat = baseline.get("hm_sys_heat_total")
            base_hw = baseline.get("hm_hw_total")
            if base_hw is None or base_hw == 0:
                base_hw = baseline.get("hm_sys_hw_total")
            if hm_heat_cur is not None and base_heat is not None:
                hm_heat_d = max(0.0, hm_heat_cur - float(base_heat))
                has_hm = True
            if hm_hw_cur is not None and base_hw is not None:
                hm_hw_d = max(0.0, hm_hw_cur - float(base_hw))
                has_hm = True
            if has_hm:
                nibe_hm_th_kwh = round(hm_heat_d + hm_hw_d, 2)
                if nibe_hm_th_kwh >= 1.0 and total_th > 0.0:
                    agreement_pct = round((total_th / nibe_hm_th_kwh) * 100.0, 1)
                    cal_status = "calibrated" if 80.0 <= agreement_pct <= 120.0 else "drift_warning"

        calibration = {
            "status": cal_status,
            "agreement_pct": agreement_pct,
            "nibe_hm_th_kwh": nibe_hm_th_kwh,
            "calculated_th_kwh": total_th,
            "power_source": metrics.power_source,
            "thermal_source": metrics.thermal_source,
            "flow_sensor_ok": bool(
                (snap.bf1_flow is not None and snap.bf1_flow > 1.0)
                or (snap.eb101_charge_pump_speed is not None and snap.eb101_charge_pump_speed > 0)
            ),
        }

        hw_cpr_starts_24h: int | None = None
        if (
            baseline is not None
            and snap.cpr_starts is not None
            and baseline.get("cpr_starts") is not None
            and snap.cpr_starts >= int(baseline["cpr_starts"])
        ):
            hw_cpr_starts_24h = int(snap.cpr_starts - int(baseline["cpr_starts"]))

        lifetime_avg_run_min: float | None = None
        if snap.cpr_starts and snap.cpr_starts > 0 and snap.cpr_tot_hours and snap.cpr_tot_hours > 0:
            lifetime_avg_run_min = round((snap.cpr_tot_hours * 60.0) / snap.cpr_starts, 1)

        return {
            "sample_hours": sample_hours,
            "total_el_kwh": total_el,
            "heating_el_kwh": heat_el,
            "dhw_el_kwh": dhw_el,
            "heating_share_pct": heating_share_pct,
            "dhw_share_pct": dhw_share_pct,
            "immersion_el_kwh": imm_el,
            "defrost_el_kwh": defrost_el,
            "total_th_kwh": total_th,
            "heating_th_kwh": heat_th,
            "dhw_th_kwh": dhw_th,
            "cop_24h": cop_24h,
            "heating_cop_24h": heat_cop,
            "dhw_cop_24h": dhw_cop,
            "cop_window_hours": round(cop_window_h, 2),
            "cop_el_kwh": c_total_el,
            "cop_th_kwh": c_total_th,
            "g12w_cheap_el_kwh": cheap_el,
            "g12w_peak_el_kwh": peak_el,
            "cheap_share_pct": cheap_share,
            "peak_share_pct": peak_share,
            "pv_covered_el_kwh": pv_el,
            "battery_covered_el_kwh": battery_el,
            "battery_avg_price_pln": (
                round(self.accumulators.battery_avg_price_pln, 2)
                if self.accumulators.battery_avg_price_pln is not None
                else None
            ),
            "cost_pln": cost_pln,
            "gross_cost_pln": gross_cost_pln,
            "cost_savings_pln": cost_savings_pln,
            "cost_per_kwh_th": cost_per_kwh_th,
            "thermal_kwh_per_hdd": thermal_per_hdd,
            "hdd_24h": hdd,
            "heating_el_kwh_per_hdd": heating_el_per_hdd,
            "el_kwh_per_hdd": el_kwh_per_hdd,
            "avg_outdoor_c": avg_outdoor_c,
            "min_outdoor_c": min_outdoor_c,
            "max_outdoor_c": max_outdoor_c,
            "avg_carnot_efficiency_pct": avg_carnot_pct,
            "hw_cpr_starts_24h": hw_cpr_starts_24h,
            "lifetime_cpr_starts": snap.cpr_starts,
            "lifetime_cpr_hours": snap.cpr_tot_hours,
            "lifetime_dhw_hours": snap.cpr_hw_hours,
            "lifetime_avg_run_min": lifetime_avg_run_min,
            "calibration": calibration,
        }

    def _record_history_bucket(
        self,
        now_ts: float,
        snap: TelemetrySnapshot,
        metrics: InstantMetrics,
        energy_24h: dict[str, Any],
    ) -> None:
        """Append 5-minute rolling history and energy snapshot points."""
        if (now_ts - self._last_bucket_ts) < HISTORY_BUCKET_SECONDS and self.history_24h:
            return
        self._last_bucket_ts = now_ts

        self.history_24h.append({
            "ts": int(now_ts),
            "bt1": snap.bt1_outdoor,
            "bt2": metrics.effective_supply,
            "bt3": metrics.effective_return,
            "calc_s1": snap.calc_supply_s1,
            "bt7": snap.bt7_hw_top,
            "bt6": snap.bt6_hw_load,
            "room": snap.room_temp,
            "cost_24h": energy_24h.get("cost_pln"),
            "dm": snap.degree_minutes,
            "freq": snap.cpr_freq,
            "add_kw": snap.int_add_power,
            "cop": metrics.cop,
            "carnot_pct": metrics.carnot_efficiency_pct,
            "el_kw": metrics.electrical_kw,
            "th_kw": metrics.thermal_kw,
            "mode": metrics.mode,
            "cheap": metrics.is_cheap_tariff,
        })
        cutoff_24h = now_ts - 86400.0
        self.history_24h = [p for p in self.history_24h if p["ts"] >= cutoff_24h][-HISTORY_MAX_POINTS:]

        self.energy_snapshots_24h.append({
            "ts": int(now_ts),
            "heating_el": self.accumulators.heating_el_kwh,
            "dhw_el": self.accumulators.dhw_el_kwh,
            "immersion_el": self.accumulators.immersion_el_kwh,
            "defrost_el": self.accumulators.defrost_el_kwh,
            "heating_th": self.accumulators.heating_th_kwh,
            "dhw_th": self.accumulators.dhw_th_kwh,
            "cop_heating_el": self.accumulators.cop_heating_el_kwh,
            "cop_heating_th": self.accumulators.cop_heating_th_kwh,
            "cop_dhw_el": self.accumulators.cop_dhw_el_kwh,
            "cop_dhw_th": self.accumulators.cop_dhw_th_kwh,
            "cop_defrost_el": self.accumulators.cop_defrost_el_kwh,
            "cop_valid_h": self.accumulators.cop_valid_hours,
            "g12w_cheap": self.accumulators.g12w_cheap_el_kwh,
            "g12w_peak": self.accumulators.g12w_peak_el_kwh,
            "pv_covered": self.accumulators.pv_covered_el_kwh,
            "battery_covered": self.accumulators.battery_covered_el_kwh,
            "cost_pln": self.accumulators.total_cost_pln,
            "gross_cost_pln": self.accumulators.gross_cost_pln,
            "hdd": self.accumulators.hdd_accumulated,
            "hm_heat_total": snap.hm_heat_total,
            "hm_hw_total": snap.hm_hw_total,
            "hm_sys_heat_total": snap.hm_sys_heat_total,
            "hm_sys_hw_total": snap.hm_sys_hw_total,
            "cpr_starts": snap.cpr_starts,
        })
        self.energy_snapshots_24h = [
            p for p in self.energy_snapshots_24h if p["ts"] >= cutoff_24h
        ][-HISTORY_MAX_POINTS:]

    async def _async_write_nibe_number(
        self, register: int, target_val: float, emergency: bool = False
    ) -> bool:
        """Write a writable NIBE number entity with EEPROM cooldown protection."""
        if not self._discovery or register not in self._discovery.by_register:
            return False
        info = self._discovery.by_register[register]
        if info.disabled or info.domain != "number":
            return False

        st = self.hass.states.get(info.entity_id)
        current_val = _parse_float(st.state if st else None)
        if current_val is not None and abs(current_val - target_val) < 0.05:
            return False

        now_mono = time.monotonic()
        last_ts = self._last_write_ts.get(register, 0.0)
        if not emergency and (now_mono - last_ts) < OPTIMIZER_WRITE_COOLDOWN_SECONDS:
            return False

        await self.hass.services.async_call(
            "number",
            "set_value",
            {"entity_id": info.entity_id, "value": target_val},
            blocking=True,
        )
        self._last_write_ts[register] = now_mono
        self._last_write_val[register] = target_val
        return True

    async def _async_write_nibe_select(
        self, register: int, target_option: str
    ) -> bool:
        """Write a writable NIBE select entity with EEPROM cooldown protection."""
        if not self._discovery or register not in self._discovery.by_register:
            return False
        info = self._discovery.by_register[register]
        if info.disabled or info.domain != "select":
            return False

        st = self.hass.states.get(info.entity_id)
        if st is None:
            return False
        options = [str(o) for o in st.attributes.get("options", [])]
        matched = next(
            (o for o in options if o.lower() == target_option.lower()),
            None,
        )
        if matched is None or str(st.state).lower() == matched.lower():
            return False

        now_mono = time.monotonic()
        if (now_mono - self._last_write_ts.get(register, 0.0)) < OPTIMIZER_WRITE_COOLDOWN_SECONDS:
            return False

        await self.hass.services.async_call(
            "select",
            "select_option",
            {"entity_id": info.entity_id, "option": matched},
            blocking=True,
        )
        self._last_write_ts[register] = now_mono
        self._last_write_val[register] = matched
        return True

    async def _async_run_optimizer(
        self,
        snap: TelemetrySnapshot,
        dt_now: datetime,
    ) -> None:
        """Execute strictly opt-in local optimization rules for Immersion Guard and G12w/PV Shift."""
        if not self.settings.get("smart_optimizer"):
            self._last_optimizer_action = "disabled"
            return

        actions: list[str] = []
        bivalence = float(self.settings["bivalence_temp"])
        max_backup = float(self.config_data.get(CONF_MAX_BACKUP_KW, DEFAULT_MAX_BACKUP_KW))
        has_alarm = bool((snap.alarm or 0) > 0 or (snap.eb101_alarm or 0) > 0)

        # 1. Immersion Guard (register 47212 Max int add. power)
        if self.settings.get("immersion_guard"):
            if has_alarm or (snap.bt1_outdoor is not None and snap.bt1_outdoor <= bivalence):
                wrote = await self._async_write_nibe_number(47212, max_backup, emergency=True)
                actions.append(f"backup_allowed:{max_backup}kW" + ("*" if wrote else ""))
            elif snap.bt1_outdoor is not None and snap.bt1_outdoor > bivalence:
                wrote = await self._async_write_nibe_number(47212, 0.0, emergency=False)
                actions.append("backup_blocked:0kW" + ("*" if wrote else ""))

        # 2. G12w & FoxESS PV Thermal Shift (registers 47011 Heat Offset S1 & 47041 HW mode)
        if self.settings.get("g12w_thermal_shift"):
            slot = classify_g12w_slot(dt_now, snap.pv_power_kw, snap.battery_soc)
            base_off = int(self.settings["base_heat_offset"])
            boost = int(self.settings["cheap_offset_boost"])
            peak_cut = int(self.config_data.get(CONF_PEAK_OFFSET_CUT, DEFAULT_PEAK_OFFSET_CUT))

            if slot == "pv_surplus":
                target_offset = min(5, base_off + boost + 1)
                target_hw = "Luxury"
            elif slot in ("cheap_afternoon", "cheap_pre_morning"):
                target_offset = min(5, base_off + boost)
                target_hw = "Normal"
            elif slot == "peak":
                target_offset = max(-5, base_off + peak_cut)
                target_hw = "Economy"
            else:  # cheap_night / cheap_weekend
                target_offset = base_off
                target_hw = "Normal"

            wrote_off = await self._async_write_nibe_number(47011, float(target_offset))
            wrote_hw = await self._async_write_nibe_select(47041, target_hw)
            actions.append(
                f"{slot}:off={target_offset}"
                + ("*" if wrote_off else "")
                + f",hw={target_hw}"
                + ("*" if wrote_hw else "")
            )

        self._last_optimizer_action = " | ".join(actions) if actions else "standby"

    async def _async_evaluate_and_publish(self, run_optimizer: bool = False) -> None:
        """Compute full state snapshot and push to coordinator listeners."""
        dt_now = dt_util.now()
        now_ts = dt_now.timestamp()
        dt_seconds = (now_ts - self._last_tick_ts) if self._last_tick_ts is not None else 0.0
        self._last_tick_ts = now_ts

        discovery = self._refresh_discovery()
        snap = self._build_snapshot()
        cfg = self._effective_analytics_config()

        metrics = compute_instant_metrics(snap, dt_now, cfg)
        if dt_seconds > 0:
            integrate_energy_step(
                self.accumulators,
                metrics,
                snap,
                dt_seconds,
                cfg,
                prev_battery_soc=self._prev_battery_soc,
            )
            self._update_edge_trackers(snap, metrics, now_ts, dt_seconds)
        if snap.battery_soc is not None:
            self._prev_battery_soc = snap.battery_soc

        energy_24h = self._compute_energy_24h(now_ts, snap, metrics)
        self._record_history_bucket(now_ts, snap, metrics, energy_24h)

        cycles: CycleSummary = evaluate_cycles_and_decay(
            self.history_24h,
            self.start_events,
            self.run_durations_min,
            self.defrost_events,
            now_ts,
        )
        if energy_24h.get("hw_cpr_starts_24h") is not None:
            cycles.starts_24h = int(energy_24h["hw_cpr_starts_24h"])

        current_summary = self._build_current_comparison_summary(energy_24h, cycles)
        baseline_comparison = compute_baseline_comparison(
            self.baseline_snapshot, current_summary
        )
        calibration = energy_24h.get("calibration", {})

        telemetry_info = {
            "log_set_enabled": discovery.log_set_enabled,
            "log_set_total": discovery.log_set_total,
            "total_nibe_entities": discovery.total_nibe_entities,
            "total_enabled_entities": discovery.total_enabled_entities,
            "missing_log_set_registers": discovery.missing_log_set_registers,
            "disabled_recommended_count": len(discovery.disabled_recommended_entities),
            "bus_saturated": discovery.total_enabled_entities > BUS_SATURATION_THRESHOLD,
            "nibe_entry_ids": discovery.nibe_entry_ids,
        }

        recommendations = generate_recommendations(
            snap,
            metrics,
            cycles,
            energy_24h,
            telemetry_info,
            cfg,
            history=self.history_24h,
            tz=dt_now.tzinfo,
        )
        hardware_alerts = detect_hardware_faults(
            snap,
            metrics,
            cycles,
            icing_duration_min=self._icing_duration_min,
            dhw_heating_supply_rise_c=self._dhw_heating_supply_rise_c,
        )
        self._track_and_emit_problem_events(now_ts, hardware_alerts, recommendations)

        telemetry_ready = any(
            v is not None
            for v in (snap.bt1_outdoor, metrics.effective_supply, metrics.effective_return, snap.cpr_freq, snap.prio)
        )
        health_score, status_key = compute_health_score(
            hardware_alerts, recommendations, metrics, telemetry_ready
        )

        if run_optimizer:
            try:
                await self._async_run_optimizer(snap, dt_now)
            except Exception as exc:  # pylint: disable=broad-except
                _LOGGER.warning("Optimizer write skipped due to error: %s", exc)

        await self._async_persist(force=False)
        companions = self._resolve_companion_entities()
        anode_info = classify_anode_status(snap.anode_status, snap.alarm)
        if self._discovery and (anode_ent := self._discovery.by_register.get(40074)) and not anode_ent.disabled:
            anode_info["source_entity_id"] = anode_ent.entity_id

        payload = {
            "status": status_key,
            "health_score": health_score,
            "telemetry_ready": telemetry_ready,
            "live": {
                **to_dict(snap),
                **to_dict(metrics),
            },
            "accumulators": {
                **to_dict(self.accumulators),
                "total_el_kwh": round(self.accumulators.total_el_kwh, 3),
                "total_th_kwh": round(self.accumulators.total_th_kwh, 3),
            },
            "energy_24h": energy_24h,
            "cycles_24h": to_dict(cycles),
            "recommendations": recommendations,
            "hardware_alerts": hardware_alerts,
            "problem_history": list(self.problem_history[-PROBLEM_HISTORY_MAX_ITEMS:]),
            "hardware_problem": len(hardware_alerts) > 0,
            "immersion_active": metrics.immersion_el_kw > 0.05,
            "telemetry_readiness": telemetry_info,
            "log_set_content": generate_log_set_content(model_id=DEFAULT_NIBE_MODEL_ID),
            "history_24h": list(self.history_24h),
            "baseline_snapshot": self.baseline_snapshot,
            "saved_baselines": list(self.saved_baselines),
            "selected_baseline_id": self.selected_baseline_id,
            "baseline_comparison": baseline_comparison,
            "calibration": calibration,
            "companion_entities": companions,
            "tile_entities": self._resolve_tile_entities(companions),
            "dhw_boost": self._resolve_dhw_boost(snap, metrics),
            "anode": anode_info,
            "optimizer": {
                **self.settings,
                "last_action": self._last_optimizer_action,
            },
            "emitter_type": cfg["emitter_type"],
            "tariff_mode": cfg["tariff_mode"],
            "updated_at": dt_now.isoformat(),
        }
        self.async_set_updated_data(payload)

    def _resolve_companion_entities(self) -> dict[str, str]:
        """Resolve exact entity_ids created for this config entry from Entity Registry."""
        registry = er.async_get(self.hass)
        prefix = f"{self.entry.entry_id}_"
        mapping: dict[str, str] = {}
        for item in registry.entities.values():
            if item.config_entry_id != self.entry.entry_id:
                continue
            uid = str(item.unique_id or "")
            if uid.startswith(prefix):
                mapping[uid[len(prefix) :]] = item.entity_id
        return mapping

    def _resolve_tile_entities(self, companions: dict[str, str]) -> dict[str, str]:
        """Map each dashboard tile key to the backing HA entity_id for More-Info popups."""
        def _reg_eid(address: int) -> str | None:
            if not self._discovery:
                return None
            info = self._discovery.by_register.get(address)
            if not info or info.disabled:
                return None
            return info.entity_id

        heating_eid = next(
            (eid for addr in (40008, 40071, 40121, 44058) if (eid := _reg_eid(addr))),
            None,
        )
        raw: dict[str, str | None] = {
            "home": self.config_data.get(CONF_CLIMATE_ENTITY) or None,
            "dhw": _reg_eid(40013) or self.config_data.get(CONF_WATER_HEATER_ENTITY) or _reg_eid(40014),
            "heating": heating_eid,
            "cop_now": companions.get("instant_cop"),
            "cop_24h": companions.get("cop_24h"),
            "heating_24h": companions.get("heating_energy"),
            "dhw_24h": companions.get("dhw_energy"),
            "immersion_24h": companions.get("immersion_energy"),
            "delta_t": companions.get("delta_t"),
            "cost_24h": companions.get("cost_24h"),
            "score": companions.get("efficiency_score"),
            "anode": companions.get("anode_status"),
        }
        return {k: str(v) for k, v in raw.items() if v}

    def _resolve_dhw_boost(
        self,
        snap: TelemetrySnapshot | None = None,
        metrics: InstantMetrics | None = None,
    ) -> dict[str, Any]:
        """Resolve native NIBE DHW controls, expected range, and blocker diagnostics."""
        wh_eid = self.config_data.get(CONF_WATER_HEATER_ENTITY)
        if not wh_eid:
            registry = er.async_get(self.hass)
            target_entry_id = self.config_data.get(CONF_NIBE_ENTRY_ID) or (
                self._discovery.nibe_entry_ids[0]
                if self._discovery and self._discovery.nibe_entry_ids
                else None
            )
            for item in registry.entities.values():
                if item.disabled_by is not None or item.domain != "water_heater":
                    continue
                if target_entry_id and item.config_entry_id == target_entry_id:
                    wh_eid = item.entity_id
                    break
                if item.platform == "nibe_heatpump":
                    wh_eid = item.entity_id
                    break

        target_low: float | None = None
        target_high: float | None = None
        current_temp: float | None = None
        wh_state_str = ""
        wh_supports_boost = False

        if wh_eid and (st := self.hass.states.get(wh_eid)) is not None:
            op_list = [str(o).lower() for o in st.attributes.get("operation_list", [])]
            wh_state_str = str(st.state)
            target_low = _parse_float(st.attributes.get("target_temp_low"))
            target_high = _parse_float(st.attributes.get("target_temp_high"))
            current_temp = _parse_float(st.attributes.get("current_temperature"))
            wh_supports_boost = "high_demand" in op_list or wh_state_str.lower() in (
                "heat_pump",
                "high_demand",
            )

        comfort_eid: str | None = None
        comfort_mode: str = ""
        comfort_options: list[str] = []
        if self._discovery and (info := self._discovery.by_register.get(47041)) and not info.disabled:
            comfort_eid = info.entity_id
            if (st_sel := self.hass.states.get(comfort_eid)) is not None:
                comfort_mode = str(st_sel.state)
                comfort_options = [str(o) for o in st_sel.attributes.get("options", [])]

        bt7_eid: str | None = None
        bt6_eid: str | None = None
        if self._discovery:
            if (i7 := self._discovery.by_register.get(40013)) and not i7.disabled:
                bt7_eid = i7.entity_id
            if (i6 := self._discovery.by_register.get(40014)) and not i6.disabled:
                bt6_eid = i6.entity_id

        boost_entity_id: str | None = None
        boost_kind: str | None = None
        boost_active = False
        boost_mode = ""

        if wh_supports_boost and wh_eid:
            boost_entity_id = wh_eid
            boost_kind = "water_heater"
            boost_active = wh_state_str.lower() == "high_demand"
            boost_mode = wh_state_str
        elif comfort_eid:
            boost_entity_id = comfort_eid
            boost_kind = "select"
            boost_active = comfort_mode.upper() == "LUXURY"
            boost_mode = comfort_mode

        blockers: list[dict[str, Any]] = []
        if snap is not None:
            tank_load = snap.bt6_hw_load if snap.bt6_hw_load is not None else snap.bt7_hw_top
            if target_low is not None and target_high is not None and tank_load is not None:
                if boost_active:
                    blockers.append({
                        "id": "temp_window",
                        "status": "ok",
                        "label_en": "Extra heating (Lux)",
                        "label_pl": "Dodatkowe grzanie (Lux)",
                        "detail_en": f"Lux boost active ({tank_load:.1f} °C).",
                        "detail_pl": f"Tryb Lux aktywny ({tank_load:.1f} °C).",
                    })
                elif tank_load >= target_high:
                    blockers.append({
                        "id": "temp_window",
                        "status": "warning",
                        "label_en": "Target range hysteresis",
                        "label_pl": "Histereza zakresu CWU",
                        "detail_en": f"Tank {tank_load:.1f} °C >= stop {target_high:.1f} °C — normal DHW won't start; use Lux to force.",
                        "detail_pl": f"Zasobnik {tank_load:.1f} °C >= stop {target_high:.1f} °C — zwykłe grzanie nie ruszy, użyj Lux.",
                    })
                elif tank_load <= target_low:
                    blockers.append({
                        "id": "temp_window",
                        "status": "ok",
                        "label_en": "Target range hysteresis",
                        "label_pl": "Histereza zakresu CWU",
                        "detail_en": f"Tank {tank_load:.1f} °C <= start {target_low:.1f} °C — ready to heat.",
                        "detail_pl": f"Zasobnik {tank_load:.1f} °C <= start {target_low:.1f} °C — gotowe do grzania.",
                    })
                else:
                    blockers.append({
                        "id": "temp_window",
                        "status": "ok",
                        "label_en": "Target range hysteresis",
                        "label_pl": "Histereza zakresu CWU",
                        "detail_en": f"Tank {tank_load:.1f} °C inside {target_low:.1f}–{target_high:.1f} °C range.",
                        "detail_pl": f"Zasobnik {tank_load:.1f} °C w zakresie {target_low:.1f}–{target_high:.1f} °C.",
                    })

            if is_defrost_active(snap.defrosting) or (metrics and metrics.mode == "defrost"):
                blockers.append({
                    "id": "prio_defrost",
                    "status": "blocked",
                    "label_en": "Defrost / Priority",
                    "label_pl": "Odszranianie / Priorytet",
                    "detail_en": "Defrost in progress (reg 44703) — DHW paused until finished.",
                    "detail_pl": "Trwa odszranianie (reg 44703) — CWU wstrzymane do końca cyklu.",
                })
            elif metrics and metrics.mode == "dhw":
                blockers.append({
                    "id": "prio_defrost",
                    "status": "ok",
                    "label_en": "Defrost / Priority",
                    "label_pl": "Odszranianie / Priorytet",
                    "detail_en": "Actively heating Hot Water right now.",
                    "detail_pl": "Pompa aktywnie grzeje teraz CWU.",
                })
            else:
                prio_txt = snap.prio or "Standby"
                blockers.append({
                    "id": "prio_defrost",
                    "status": "ok",
                    "label_en": "Defrost / Priority",
                    "label_pl": "Odszranianie / Priorytet",
                    "detail_en": f"No defrost blocking (Prio: {prio_txt}).",
                    "detail_pl": f"Brak blokady odszraniania (Prio: {prio_txt}).",
                })

            indoor_alarm = snap.alarm if (snap.alarm and snap.alarm not in NIBE_INFO_ALARM_CODES) else 0
            outdoor_alarm = snap.eb101_alarm or 0
            if indoor_alarm > 0 or outdoor_alarm > 0:
                code = indoor_alarm or outdoor_alarm
                blockers.append({
                    "id": "alarms",
                    "status": "blocked",
                    "label_en": "NIBE Hardware Alarms",
                    "label_pl": "Alarmy sprzętowe NIBE",
                    "detail_en": f"Active NIBE alarm {code} may block DHW heating.",
                    "detail_pl": f"Aktywny alarm NIBE {code} może blokować grzanie CWU.",
                })
            else:
                blockers.append({
                    "id": "alarms",
                    "status": "ok",
                    "label_en": "NIBE Hardware Alarms",
                    "label_pl": "Alarmy sprzętowe NIBE",
                    "detail_en": "No active NIBE alarms.",
                    "detail_pl": "Brak aktywnych alarmów NIBE.",
                })

            if snap.max_int_add_power is not None:
                if snap.max_int_add_power <= 0.05:
                    blockers.append({
                        "id": "immersion_limit",
                        "status": "warning",
                        "label_en": "Immersion Heater Limit (47212)",
                        "label_pl": "Limit grzałki elektrycznej (47212)",
                        "detail_en": "Set to 0 kW — compressor only (~53–55 °C max without immersion).",
                        "detail_pl": "Ustawiono 0 kW — tylko sprężarka (maks. ~53–55 °C bez grzałki).",
                    })
                else:
                    blockers.append({
                        "id": "immersion_limit",
                        "status": "ok",
                        "label_en": "Immersion Heater Limit (47212)",
                        "label_pl": "Limit grzałki elektrycznej (47212)",
                        "detail_en": f"Backup heater allowed up to {snap.max_int_add_power:.1f} kW.",
                        "detail_pl": f"Grzałka pomocnicza dozwolona do {snap.max_int_add_power:.1f} kW.",
                    })

            if not self.settings.get("smart_optimizer"):
                blockers.append({
                    "id": "optimizer_rule",
                    "status": "ok",
                    "label_en": "NIBE Debug Optimizer Rules",
                    "label_pl": "Reguły Optymalizatora NIBE Debug",
                    "detail_en": "Smart Optimizer OFF — no integration rules blocking DHW.",
                    "detail_pl": "Optymalizator WYŁ. — żadna reguła nie blokuje CWU.",
                })
            elif self.settings.get("g12w_thermal_shift") and metrics and not metrics.is_cheap_tariff:
                blockers.append({
                    "id": "optimizer_rule",
                    "status": "blocked",
                    "label_en": "NIBE Debug Optimizer Rules",
                    "label_pl": "Reguły Optymalizatora NIBE Debug",
                    "detail_en": "G12w Peak window active — Optimizer shifts DHW comfort to ECONOMY.",
                    "detail_pl": "Trwa szczyt G12w — Optymalizator ustawia CWU na ECONOMY.",
                })
            elif (
                self.settings.get("immersion_guard")
                and snap.bt1_outdoor is not None
                and snap.bt1_outdoor > float(self.settings.get("bivalence_temp", -7.0))
            ):
                blockers.append({
                    "id": "optimizer_rule",
                    "status": "warning",
                    "label_en": "NIBE Debug Optimizer Rules",
                    "label_pl": "Reguły Optymalizatora NIBE Debug",
                    "detail_en": "Immersion Guard active — holds 47212 at 0 kW above bivalence.",
                    "detail_pl": "Strażnik Grzałki aktywny — trzyma 47212 = 0 kW powyżej biwalencji.",
                })
            else:
                blockers.append({
                    "id": "optimizer_rule",
                    "status": "ok",
                    "label_en": "NIBE Debug Optimizer Rules",
                    "label_pl": "Reguły Optymalizatora NIBE Debug",
                    "detail_en": "Smart Optimizer ON (G12w Off-Peak — DHW allowed).",
                    "detail_pl": "Optymalizator WŁ. (tania taryfa G12w — CWU dozwolone).",
                })

        if not boost_entity_id and not wh_eid and not blockers:
            return {}

        return {
            "entity_id": boost_entity_id,
            "kind": boost_kind,
            "active": boost_active,
            "mode": boost_mode,
            "water_heater_entity_id": wh_eid,
            "water_heater_state": wh_state_str,
            "current_temperature": current_temp,
            "target_temp_low": target_low,
            "target_temp_high": target_high,
            "comfort_select_entity_id": comfort_eid,
            "comfort_mode": comfort_mode,
            "comfort_options": comfort_options,
            "bt7_entity_id": bt7_eid,
            "bt6_entity_id": bt6_eid,
            "blockers": blockers,
        }

    def _sync_selected_baseline(self) -> None:
        """Ensure baseline_snapshot stays synced with selected_baseline_id."""
        if not self.saved_baselines:
            self.selected_baseline_id = None
            self.baseline_snapshot = None
            return
        match = next(
            (b for b in self.saved_baselines if b.get("id") == self.selected_baseline_id),
            None,
        )
        if match is None:
            match = self.saved_baselines[0]
            self.selected_baseline_id = match.get("id")
        self.baseline_snapshot = match

    def _build_current_comparison_summary(
        self,
        energy_24h: dict[str, Any],
        cycles: CycleSummary,
    ) -> dict[str, Any]:
        """Build standardized summary dict for baseline freeze and Before/After comparison."""
        return {
            "sample_hours": energy_24h.get("sample_hours", 0.0),
            "avg_outdoor_c": energy_24h.get("avg_outdoor_c"),
            "min_outdoor_c": energy_24h.get("min_outdoor_c"),
            "max_outdoor_c": energy_24h.get("max_outdoor_c"),
            "heating_el_kwh_per_hdd": energy_24h.get("heating_el_kwh_per_hdd"),
            "el_kwh_per_hdd": energy_24h.get("el_kwh_per_hdd"),
            "heating_cop_24h": energy_24h.get("heating_cop_24h"),
            "dhw_cop_24h": energy_24h.get("dhw_cop_24h"),
            "cop_24h": energy_24h.get("cop_24h"),
            "avg_carnot_efficiency_pct": energy_24h.get("avg_carnot_efficiency_pct"),
            "immersion_el_kwh": energy_24h.get("immersion_el_kwh"),
            "dhw_el_kwh": energy_24h.get("dhw_el_kwh"),
            "cheap_share_pct": energy_24h.get("cheap_share_pct"),
            "cost_per_kwh_th": energy_24h.get("cost_per_kwh_th"),
            "starts_24h": cycles.starts_24h,
        }

    async def async_save_baseline(
        self, trigger: str = "manual", name: str | None = None
    ) -> dict[str, Any]:
        """Freeze current 24h metrics as a named baseline snapshot."""
        dt_now = dt_util.now()
        now_ts = dt_now.timestamp()
        snap = self._build_snapshot()
        cfg = self._effective_analytics_config()
        metrics = compute_instant_metrics(snap, dt_now, cfg)
        energy_24h = self._compute_energy_24h(now_ts, snap, metrics)
        cycles = evaluate_cycles_and_decay(
            self.history_24h,
            self.start_events,
            self.run_durations_min,
            self.defrost_events,
            now_ts,
        )
        if energy_24h.get("hw_cpr_starts_24h") is not None:
            cycles.starts_24h = int(energy_24h["hw_cpr_starts_24h"])

        summary = self._build_current_comparison_summary(energy_24h, cycles)
        snap_id = f"snap_{int(now_ts * 1000)}_{len(self.saved_baselines) + 1}"
        label = (name or "").strip() or f"Baseline {dt_now.strftime('%d.%m %H:%M')}"
        snapshot = {
            **summary,
            "id": snap_id,
            "name": label,
            "captured_at": dt_now.isoformat(),
            "trigger": trigger,
        }
        self.saved_baselines.append(snapshot)
        self.saved_baselines = self.saved_baselines[-20:]
        self.selected_baseline_id = snap_id
        self._sync_selected_baseline()
        await self._async_persist(force=True)
        await self._async_evaluate_and_publish(run_optimizer=False)
        return snapshot

    async def async_select_baseline(self, baseline_id: str) -> bool:
        """Select one of the saved named baseline snapshots for comparison."""
        if not any(b.get("id") == baseline_id for b in self.saved_baselines):
            return False
        self.selected_baseline_id = baseline_id
        self._sync_selected_baseline()
        await self._async_persist(force=True)
        await self._async_evaluate_and_publish(run_optimizer=False)
        return True

    async def async_delete_baseline(self, baseline_id: str | None = None) -> None:
        """Delete a single baseline snapshot by ID, or fall back to clearing selected."""
        target_id = baseline_id or self.selected_baseline_id
        if target_id:
            self.saved_baselines = [
                b for b in self.saved_baselines if b.get("id") != target_id
            ]
        self._sync_selected_baseline()
        await self._async_persist(force=True)
        await self._async_evaluate_and_publish(run_optimizer=False)

    async def async_clear_baseline(self) -> None:
        """Clear all saved baseline snapshots."""
        self.saved_baselines = []
        self.selected_baseline_id = None
        self.baseline_snapshot = None
        await self._async_persist(force=True)
        await self._async_evaluate_and_publish(run_optimizer=False)

    async def async_set_setting(self, key: str, value: Any) -> None:
        """Update a runtime switch/number setting and persist immediately."""
        if (
            key == "smart_optimizer"
            and bool(value)
            and not self.settings.get("smart_optimizer")
            and self.baseline_snapshot is None
            and (self.data or {}).get("energy_24h", {}).get("total_el_kwh", 0.0) > 0.1
        ):
            await self.async_save_baseline(trigger="auto_optimizer_on")

        self.settings[key] = value
        await self._async_persist(force=True)
        await self._async_evaluate_and_publish(run_optimizer=(key == "smart_optimizer" and bool(value)))

    async def async_enable_nibe_entities(self, include_tier2: bool = True) -> dict[str, Any]:
        """Enable curated NIBE entities in the Entity Registry and refresh subscriptions."""
        res = await async_enable_recommended_entities(
            self.hass,
            nibe_entry_id=self.config_data.get(CONF_NIBE_ENTRY_ID),
            include_tier2=include_tier2,
        )
        self._refresh_discovery()
        self._resubscribe_entities()
        await self._async_evaluate_and_publish(run_optimizer=False)
        return res

    async def async_export_log_set_file(self) -> dict[str, Any]:
        """Generate LOG.SET content and attempt writing to <config>/www/LOG.SET."""
        content = generate_log_set_content(model_id=DEFAULT_NIBE_MODEL_ID)
        written_path: str | None = None
        try:
            www_dir = Path(self.hass.config.path("www"))
            www_dir.mkdir(parents=True, exist_ok=True)
            target = www_dir / "LOG.SET"
            await self.hass.async_add_executor_job(
                target.write_bytes, content.encode("ascii", errors="ignore")
            )
            written_path = str(target)
        except Exception as exc:  # pylint: disable=broad-except
            _LOGGER.debug("Could not write LOG.SET to www directory: %s", exc)

        return {
            "filename": "LOG.SET",
            "written_path": written_path,
            "register_count": len(
                [r for r in ALL_RECOMMENDED_REGISTERS if r.tier == 1]
            ),
            "content": content,
        }

    async def async_unload(self) -> None:
        """Clean up listeners and persist final state."""
        for unsub in self._unsub_listeners:
            unsub()
        self._unsub_listeners.clear()
        await self._async_persist(force=True)

    def _track_and_emit_problem_events(
        self,
        now_ts: float,
        hardware_alerts: list[dict[str, Any]],
        recommendations: list[dict[str, Any]],
    ) -> None:
        """Track newly detected/resolved problems, update history, and fire HA logbook events."""
        device = dr.async_get(self.hass).async_get_device(
            identifiers={(DOMAIN, self.entry.entry_id)}
        )
        device_id = device.id if device else None
        iso_now = dt_util.now().isoformat()

        warn_recs = [
            r
            for r in recommendations
            if r.get("severity") in ("critical", "warning")
        ]

        def _sync_category(
            kind: str,
            items: list[dict[str, Any]],
            prev_map: dict[str, dict[str, Any]],
            emit_initial: bool,
        ) -> dict[str, dict[str, Any]]:
            curr_map: dict[str, dict[str, Any]] = {}
            for item in items:
                item_id = str(item.get("id") or "")
                if not item_id:
                    continue
                curr_map[item_id] = item
                if item_id not in prev_map:
                    entry = {
                        "ts": int(now_ts),
                        "detected_at": iso_now,
                        "resolved_at": None,
                        "kind": kind,
                        "id": item_id,
                        "severity": item.get("severity", "warning"),
                        "title_en": item.get("title_en"),
                        "title_pl": item.get("title_pl"),
                        "detail_en": item.get("detail_en"),
                        "detail_pl": item.get("detail_pl"),
                        "register": item.get("register"),
                        "menu_ref": item.get("menu_ref"),
                        "suggested_value": item.get("suggested_value"),
                    }
                    self.problem_history.append(entry)
                    self.problem_history = self.problem_history[-PROBLEM_HISTORY_MAX_ITEMS:]
                    if emit_initial or self._problem_tracking_initialized:
                        self.hass.bus.async_fire(
                            EVENT_PROBLEM,
                            {
                                ATTR_DEVICE_ID: device_id,
                                "action": "detected",
                                "kind": kind,
                                "id": item_id,
                                "severity": entry["severity"],
                                "title_en": entry["title_en"],
                                "title_pl": entry["title_pl"],
                                "detail_en": entry["detail_en"],
                                "detail_pl": entry["detail_pl"],
                                "register": entry["register"],
                                "menu_ref": entry["menu_ref"],
                                "suggested_value": entry["suggested_value"],
                            },
                        )

            for item_id, old_item in prev_map.items():
                if item_id not in curr_map:
                    for hist_entry in reversed(self.problem_history):
                        if (
                            hist_entry.get("id") == item_id
                            and hist_entry.get("kind") == kind
                            and hist_entry.get("resolved_at") is None
                        ):
                            hist_entry["resolved_at"] = iso_now
                            hist_entry["resolved_ts"] = int(now_ts)
                            break
                    self.hass.bus.async_fire(
                        EVENT_PROBLEM,
                        {
                            ATTR_DEVICE_ID: device_id,
                            "action": "resolved",
                            "kind": kind,
                            "id": item_id,
                            "severity": old_item.get("severity", "info"),
                            "title_en": old_item.get("title_en"),
                            "title_pl": old_item.get("title_pl"),
                            "detail_en": old_item.get("detail_en"),
                            "detail_pl": old_item.get("detail_pl"),
                            "register": old_item.get("register"),
                            "menu_ref": old_item.get("menu_ref"),
                            "suggested_value": old_item.get("suggested_value"),
                        },
                    )
            return curr_map

        self._active_alert_map = _sync_category(
            "hardware", hardware_alerts, self._active_alert_map, emit_initial=True
        )
        self._active_rec_map = _sync_category(
            "config", warn_recs, self._active_rec_map, emit_initial=False
        )
        self._problem_tracking_initialized = True
