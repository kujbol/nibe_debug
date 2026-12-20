"""Sensor platform for NIBE Smart Debugger & Optimizer."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE, UnitOfEnergy, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import NibeDebugCoordinator

DELTA_T_DEVICE_CLASS = getattr(SensorDeviceClass, "TEMPERATURE_DELTA", None)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up NIBE Smart Debugger sensors."""
    coordinator: NibeDebugCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [
            NibeDiagnosticSummarySensor(coordinator),
            NibeInstantCopSensor(coordinator),
            NibeCop24hSensor(coordinator),
            NibeHeatingEnergySensor(coordinator),
            NibeDhwEnergySensor(coordinator),
            NibeImmersionEnergySensor(coordinator),
            NibeThermalOutputSensor(coordinator),
            NibeHeatingThermalOutputSensor(coordinator),
            NibeDhwThermalOutputSensor(coordinator),
            NibeDeltaTSensor(coordinator),
            NibeCompressorStarts24hSensor(coordinator),
            NibeHealthScoreSensor(coordinator),
            NibeBaselineSavingsSensor(coordinator),
            NibeActiveProblemsSensor(coordinator),
            NibeCost24hSensor(coordinator),
            NibeAnodeStatusSensor(coordinator),
        ]
    )


class _NibeDebugBaseSensor(CoordinatorEntity[NibeDebugCoordinator], SensorEntity):
    """Base sensor entity for NIBE Smart Debugger."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: NibeDebugCoordinator, suffix: str) -> None:
        """Initialize sensor."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.entry.entry_id}_{suffix}"
        self._attr_device_info = coordinator.device_info

    @property
    def _d(self) -> dict[str, Any]:
        """Return latest coordinator data dict."""
        return self.coordinator.data or {}


class NibeDiagnosticSummarySensor(_NibeDebugBaseSensor):
    """Primary diagnostic hub sensor consumed by the NIBE Debug Lovelace card."""

    _attr_translation_key = "diagnostic_summary"
    _attr_icon = "mdi:heat-pump"

    def __init__(self, coordinator: NibeDebugCoordinator) -> None:
        super().__init__(coordinator, "diagnostic_summary")
        self._attr_name = "Diagnostic Summary"

    @property
    def native_value(self) -> str:
        return str(self._d.get("status", "warming_up"))

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        d = self._d
        live = d.get("live", {})
        e24 = d.get("energy_24h", {})
        cycles = d.get("cycles_24h", {})
        return {
            "status": d.get("status"),
            "health_score": d.get("health_score"),
            "telemetry_ready": d.get("telemetry_ready", False),
            "emitter_type": d.get("emitter_type"),
            "tariff_mode": d.get("tariff_mode"),
            "updated_at": d.get("updated_at"),
            "live": live,
            "energy_24h": e24,
            "accumulators": d.get("accumulators", {}),
            "cycles_24h": cycles,
            "recommendations": d.get("recommendations", []),
            "hardware_alerts": d.get("hardware_alerts", []),
            "problem_history": d.get("problem_history", [])[-25:],
            "telemetry_readiness": d.get("telemetry_readiness", {}),
            "optimizer": d.get("optimizer", {}),
            "baseline_snapshot": d.get("baseline_snapshot"),
            "saved_baselines": d.get("saved_baselines", []),
            "selected_baseline_id": d.get("selected_baseline_id"),
            "baseline_comparison": d.get("baseline_comparison"),
            "calibration": d.get("calibration", {}),
            "companion_entities": d.get("companion_entities", {}),
            "tile_entities": d.get("tile_entities", {}),
            "dhw_boost": d.get("dhw_boost", {}),
            "anode": d.get("anode", {}),
            "log_set_content": d.get("log_set_content", ""),
            "history_24h": d.get("history_24h", []),
            "extra_metrics": {
                "carnot_efficiency_pct": live.get("carnot_efficiency_pct"),
                "carnot_cop": live.get("carnot_cop"),
                "evaporator_depression": live.get("evaporator_depression"),
                "supply_overshoot": live.get("supply_overshoot"),
                "dhw_decay_c_per_h": cycles.get("dhw_decay_c_per_h"),
                "cost_per_kwh_th": e24.get("cost_per_kwh_th"),
                "thermal_kwh_per_hdd": e24.get("thermal_kwh_per_hdd"),
                "el_kwh_per_hdd": e24.get("el_kwh_per_hdd"),
                "heating_share_pct": e24.get("heating_share_pct"),
                "dhw_share_pct": e24.get("dhw_share_pct"),
                "cheap_share_pct": e24.get("cheap_share_pct"),
                "lifetime_cpr_starts": e24.get("lifetime_cpr_starts"),
                "lifetime_cpr_hours": e24.get("lifetime_cpr_hours"),
                "lifetime_dhw_hours": e24.get("lifetime_dhw_hours"),
                "lifetime_avg_run_min": e24.get("lifetime_avg_run_min"),
            },
        }


class NibeInstantCopSensor(_NibeDebugBaseSensor):
    """Instantaneous COP sensor."""

    _attr_translation_key = "instant_cop"
    _attr_icon = "mdi:gauge"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 2

    def __init__(self, coordinator: NibeDebugCoordinator) -> None:
        super().__init__(coordinator, "instant_cop")
        self._attr_name = "Instant COP"

    @property
    def native_value(self) -> float | None:
        return self._d.get("live", {}).get("cop")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        live = self._d.get("live", {})
        return {
            "mode": live.get("mode"),
            "thermal_kw": live.get("thermal_kw"),
            "electrical_kw": live.get("electrical_kw"),
            "power_source": live.get("power_source"),
            "thermal_source": live.get("thermal_source"),
            "carnot_cop": live.get("carnot_cop"),
            "carnot_efficiency_pct": live.get("carnot_efficiency_pct"),
        }


class NibeCop24hSensor(_NibeDebugBaseSensor):
    """Rolling 24-hour COP sensor."""

    _attr_translation_key = "cop_24h"
    _attr_icon = "mdi:chart-line"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 2

    def __init__(self, coordinator: NibeDebugCoordinator) -> None:
        super().__init__(coordinator, "cop_24h")
        self._attr_name = "24h COP"

    @property
    def native_value(self) -> float | None:
        return self._d.get("energy_24h", {}).get("cop_24h")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        e24 = self._d.get("energy_24h", {})
        return {
            "heating_cop_24h": e24.get("heating_cop_24h"),
            "dhw_cop_24h": e24.get("dhw_cop_24h"),
            "total_el_kwh_24h": e24.get("total_el_kwh"),
            "total_th_kwh_24h": e24.get("total_th_kwh"),
            "cop_window_hours": e24.get("cop_window_hours"),
            "cop_el_kwh": e24.get("cop_el_kwh"),
            "cop_th_kwh": e24.get("cop_th_kwh"),
        }


class NibeHeatingEnergySensor(_NibeDebugBaseSensor):
    """Cumulative space heating electrical energy (kWh)."""

    _attr_translation_key = "heating_energy"
    _attr_icon = "mdi:radiator"
    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
    _attr_suggested_display_precision = 2

    def __init__(self, coordinator: NibeDebugCoordinator) -> None:
        super().__init__(coordinator, "heating_energy")
        self._attr_name = "Heating Electricity Consumed"

    @property
    def native_value(self) -> float:
        return round(float(self._d.get("accumulators", {}).get("heating_el_kwh", 0.0)), 3)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {
            "heating_el_24h_kwh": self._d.get("energy_24h", {}).get("heating_el_kwh"),
            "heating_th_24h_kwh": self._d.get("energy_24h", {}).get("heating_th_kwh"),
        }


class NibeDhwEnergySensor(_NibeDebugBaseSensor):
    """Cumulative hot tap water (DHW) electrical energy (kWh)."""

    _attr_translation_key = "dhw_energy"
    _attr_icon = "mdi:water-boiler"
    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
    _attr_suggested_display_precision = 2

    def __init__(self, coordinator: NibeDebugCoordinator) -> None:
        super().__init__(coordinator, "dhw_energy")
        self._attr_name = "Hot Water Electricity Consumed"

    @property
    def native_value(self) -> float:
        return round(float(self._d.get("accumulators", {}).get("dhw_el_kwh", 0.0)), 3)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {
            "dhw_el_24h_kwh": self._d.get("energy_24h", {}).get("dhw_el_kwh"),
            "dhw_th_24h_kwh": self._d.get("energy_24h", {}).get("dhw_th_kwh"),
        }


class NibeImmersionEnergySensor(_NibeDebugBaseSensor):
    """Cumulative internal immersion heater electrical energy (kWh)."""

    _attr_translation_key = "immersion_energy"
    _attr_icon = "mdi:heating-coil"
    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
    _attr_suggested_display_precision = 2

    def __init__(self, coordinator: NibeDebugCoordinator) -> None:
        super().__init__(coordinator, "immersion_energy")
        self._attr_name = "Immersion Electricity Consumed"

    @property
    def native_value(self) -> float:
        return round(float(self._d.get("accumulators", {}).get("immersion_el_kwh", 0.0)), 3)


class NibeThermalOutputSensor(_NibeDebugBaseSensor):
    """Cumulative thermal heat delivered (space heating + DHW, kWh)."""

    _attr_translation_key = "thermal_output"
    _attr_icon = "mdi:fire"
    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
    _attr_suggested_display_precision = 2

    def __init__(self, coordinator: NibeDebugCoordinator) -> None:
        super().__init__(coordinator, "thermal_output")
        self._attr_name = "Total Thermal Heat Produced"

    @property
    def native_value(self) -> float:
        return round(float(self._d.get("accumulators", {}).get("total_th_kwh", 0.0)), 3)


class NibeHeatingThermalOutputSensor(_NibeDebugBaseSensor):
    """Cumulative space heating thermal heat produced (kWh_th)."""

    _attr_translation_key = "heating_thermal_output"
    _attr_icon = "mdi:radiator"
    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
    _attr_suggested_display_precision = 2

    def __init__(self, coordinator: NibeDebugCoordinator) -> None:
        super().__init__(coordinator, "heating_thermal_output")
        self._attr_name = "Heating Thermal Heat Produced"

    @property
    def native_value(self) -> float:
        return round(float(self._d.get("accumulators", {}).get("heating_th_kwh", 0.0)), 3)


class NibeDhwThermalOutputSensor(_NibeDebugBaseSensor):
    """Cumulative domestic hot water thermal heat produced (kWh_th)."""

    _attr_translation_key = "dhw_thermal_output"
    _attr_icon = "mdi:water-boiler"
    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
    _attr_suggested_display_precision = 2

    def __init__(self, coordinator: NibeDebugCoordinator) -> None:
        super().__init__(coordinator, "dhw_thermal_output")
        self._attr_name = "Hot Water Thermal Heat Produced"

    @property
    def native_value(self) -> float:
        return round(float(self._d.get("accumulators", {}).get("dhw_th_kwh", 0.0)), 3)


class NibeDeltaTSensor(_NibeDebugBaseSensor):
    """Flow-to-return Delta-T (BT2 - BT3)."""

    _attr_translation_key = "delta_t"
    _attr_icon = "mdi:thermometer-lines"
    _attr_device_class = DELTA_T_DEVICE_CLASS
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_suggested_display_precision = 1

    def __init__(self, coordinator: NibeDebugCoordinator) -> None:
        super().__init__(coordinator, "delta_t")
        self._attr_name = "Supply Return Delta-T"

    @property
    def native_value(self) -> float | None:
        return self._d.get("live", {}).get("delta_t")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        live = self._d.get("live", {})
        return {
            "effective_supply": live.get("effective_supply"),
            "effective_return": live.get("effective_return"),
            "bt2_supply": live.get("bt2_supply"),
            "bt3_return": live.get("bt3_return"),
            "eb101_bt3_return": live.get("eb101_bt3_return"),
            "bt12_condenser_out": live.get("bt12_condenser_out"),
            "condenser_delta_t": live.get("condenser_delta_t"),
            "bf1_flow_l_min": live.get("bf1_flow"),
        }


class NibeCompressorStarts24hSensor(_NibeDebugBaseSensor):
    """Rolling 24h compressor start counter."""

    _attr_translation_key = "compressor_starts_24h"
    _attr_icon = "mdi:restart"
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator: NibeDebugCoordinator) -> None:
        super().__init__(coordinator, "compressor_starts_24h")
        self._attr_name = "Compressor Starts 24h"

    @property
    def native_value(self) -> int:
        return int(self._d.get("cycles_24h", {}).get("starts_24h", 0))

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        c = self._d.get("cycles_24h", {})
        return {
            "starts_1h": c.get("starts_1h", 0),
            "avg_run_min_24h": c.get("avg_run_min_24h"),
            "defrosts_24h": c.get("defrosts_24h", 0),
            "defrost_time_pct_24h": c.get("defrost_time_pct_24h", 0.0),
            "immersion_min_24h": c.get("immersion_min_24h", 0.0),
            "dhw_decay_c_per_h": c.get("dhw_decay_c_per_h"),
        }


class NibeHealthScoreSensor(_NibeDebugBaseSensor):
    """Overall NIBE efficiency & health score (0-100%)."""

    _attr_translation_key = "efficiency_score"
    _attr_icon = "mdi:shield-check"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = PERCENTAGE

    def __init__(self, coordinator: NibeDebugCoordinator) -> None:
        super().__init__(coordinator, "efficiency_score")
        self._attr_name = "Efficiency Score"

    @property
    def native_value(self) -> int:
        return int(self._d.get("health_score", 100))


class NibeBaselineSavingsSensor(_NibeDebugBaseSensor):
    """Weather-normalized energy change (%) relative to saved Day-1 baseline."""

    _attr_translation_key = "baseline_savings_pct"
    _attr_icon = "mdi:compare-horizontal"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_suggested_display_precision = 1

    def __init__(self, coordinator: NibeDebugCoordinator) -> None:
        super().__init__(coordinator, "baseline_savings_pct")
        self._attr_name = "Baseline Energy Change"

    @property
    def native_value(self) -> float | None:
        comp = self._d.get("baseline_comparison")
        if isinstance(comp, dict):
            return comp.get("headline_savings_pct")
        return None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        comp = self._d.get("baseline_comparison")
        if isinstance(comp, dict):
            return {
                "captured_at": comp.get("captured_at"),
                "trigger": comp.get("trigger"),
                "baseline_outdoor_c": comp.get("baseline_outdoor_c"),
                "current_outdoor_c": comp.get("current_outdoor_c"),
                "metrics": comp.get("metrics", {}),
            }
        return {"baseline_saved": False}


class NibeActiveProblemsSensor(_NibeDebugBaseSensor):
    """Human-readable summary of active hardware alerts and configuration warnings."""

    _attr_translation_key = "active_problems"
    _attr_icon = "mdi:alert-circle-outline"

    def __init__(self, coordinator: NibeDebugCoordinator) -> None:
        super().__init__(coordinator, "active_problems")
        self._attr_name = "Active Problems"

    @property
    def native_value(self) -> str:
        d = self._d
        is_pl = (self.hass.config.language or "").lower().startswith("pl")
        hw_alerts = d.get("hardware_alerts", [])
        warn_recs = [
            r
            for r in d.get("recommendations", [])
            if r.get("severity") in ("critical", "warning")
        ]
        items = [*hw_alerts, *warn_recs]
        if not items:
            return "Brak" if is_pl else "None"

        titles = [
            str(
                (item.get("title_pl") or item.get("title_en"))
                if is_pl
                else (item.get("title_en") or item.get("title_pl"))
                or item.get("id")
                or "Problem"
            )
            for item in items
        ]
        summary = "; ".join(titles)
        if len(summary) > 250:
            return summary[:247] + "..."
        return summary

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        d = self._d
        hw_alerts = d.get("hardware_alerts", [])
        warn_recs = [
            r
            for r in d.get("recommendations", [])
            if r.get("severity") in ("critical", "warning")
        ]
        recent_history = list(reversed(d.get("problem_history", [])[-25:]))
        return {
            "problem_count": len(hw_alerts) + len(warn_recs),
            "hardware_alert_count": len(hw_alerts),
            "recommendation_count": len(warn_recs),
            "active_hardware_alerts": hw_alerts,
            "active_recommendations": warn_recs,
            "recent_history": recent_history,
        }


class NibeCost24hSensor(_NibeDebugBaseSensor):
    """Rolling 24-hour estimated net electricity cost (PLN) with G12w, PV, and battery awareness."""

    _attr_translation_key = "cost_24h"
    _attr_icon = "mdi:cash"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = "PLN"
    _attr_suggested_display_precision = 2

    def __init__(self, coordinator: NibeDebugCoordinator) -> None:
        super().__init__(coordinator, "cost_24h")
        self._attr_name = "24h Estimated Cost"

    @property
    def native_value(self) -> float | None:
        return self._d.get("energy_24h", {}).get("cost_pln")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        e24 = self._d.get("energy_24h", {})
        return {
            "gross_cost_pln": e24.get("gross_cost_pln"),
            "cost_savings_pln": e24.get("cost_savings_pln"),
            "cheap_share_pct": e24.get("cheap_share_pct"),
            "battery_covered_el_kwh": e24.get("battery_covered_el_kwh"),
            "pv_covered_el_kwh": e24.get("pv_covered_el_kwh"),
            "battery_avg_price_pln": e24.get("battery_avg_price_pln"),
        }


class NibeAnodeStatusSensor(_NibeDebugBaseSensor):
    """AA8 / FR1 titanium anode health status sensor (reg 40074 + Alarm 166)."""

    _attr_translation_key = "anode_status"

    def __init__(self, coordinator: NibeDebugCoordinator) -> None:
        super().__init__(coordinator, "anode_status")
        self._attr_name = "Titanium Anode (AA8)"

    @property
    def icon(self) -> str:
        status = self._d.get("anode", {}).get("status")
        if status == "fault":
            return "mdi:water-alert"
        return "mdi:water-check"

    @property
    def native_value(self) -> str:
        return str(self._d.get("anode", {}).get("status", "no_telemetry"))

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        anode = self._d.get("anode", {})
        return {
            "raw_value": anode.get("raw_value"),
            "register": anode.get("register", 40074),
            "alarm_166_active": bool(anode.get("alarm_166_active", False)),
            "source_entity_id": anode.get("source_entity_id"),
            "detail_en": anode.get("detail_en"),
            "detail_pl": anode.get("detail_pl"),
        }
