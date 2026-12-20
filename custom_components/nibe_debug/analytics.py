"""Pure physics, COP, energy, G12w tariff, optimization, and hardware fault analytics."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta
from typing import Any

from .const import (
    BATTERY_ROUND_TRIP_EFFICIENCY,
    BUS_SATURATION_THRESHOLD,
    DEFAULT_BIVALENCE_TEMP,
    DEFAULT_CHEAP_PRICE_PLN,
    DEFAULT_EMITTER_TYPE,
    DEFAULT_GRID_VOLTAGE,
    DEFAULT_NOMINAL_FLOW_L_MIN,
    DEFAULT_PEAK_PRICE_PLN,
    DEFAULT_TARIFF_MODE,
    EMITTER_DELTA_T_TARGETS,
    NIBE_ALARM_DESCRIPTIONS,
    NIBE_INFO_ALARM_CODES,
    TARIFF_G12W,
)

# Specific heat capacity of water in kJ/(kg*K) -> kW = (L/min / 60) * 4.186 * dT
WATER_CP_KJ_KG_K = 4.186
MAX_INTEGRATION_STEP_HOURS = 0.25  # Guard against startup / long gap spikes


@dataclass
class TelemetrySnapshot:
    """Normalized instantaneous readings from NIBE BA-SVM / VVM320 + EB101 + FoxESS."""

    bt1_outdoor: float | None = None
    bt2_supply: float | None = None
    bt3_return: float | None = None
    calc_supply_s1: float | None = None
    bt7_hw_top: float | None = None
    bt6_hw_load: float | None = None
    bf1_flow: float | None = None
    degree_minutes: float | None = None
    int_add_power: float | None = None
    prio: str | None = None
    supply_pump_speed: float | None = None
    bt12_condenser_out: float | None = None
    bt14_hot_gas: float | None = None
    bt16_evaporator: float | None = None
    cpr_freq: float | None = None
    defrosting: str | None = None
    eb101_current: float | None = None
    alarm: int | None = None
    eb101_alarm: int | None = None
    inverter_temp: float | None = None
    # Tier 2 & optional external sensors
    hm_heat_cpr: float | None = None
    hm_heat_total: float | None = None
    hm_hw_cpr: float | None = None
    hm_hw_total: float | None = None
    cpr_starts: int | None = None
    heat_curve_s1: float | None = None
    heat_offset_s1: float | None = None
    hw_comfort_mode: str | None = None
    dm_start_heating: float | None = None
    max_int_add_power: float | None = None
    stop_temp_additive: float | None = None
    room_temp: float | None = None
    target_room_temp: float | None = None
    anode_status: str | None = None
    external_power_kw: float | None = None
    pv_power_kw: float | None = None
    battery_soc: float | None = None
    # BA-SVM 10-200 + EB101 split hydrobox registers
    bt63_supply: float | None = None
    bt25_supply: float | None = None
    eb101_bt3_return: float | None = None
    eb101_charge_pump_speed: float | None = None
    eb101_calc_power: float | None = None
    hm_sys_heat_total: float | None = None
    hm_sys_hw_total: float | None = None
    cpr_tot_hours: float | None = None
    cpr_hw_hours: float | None = None
    grid_import_kw: float | None = None


@dataclass
class InstantMetrics:
    """Computed instantaneous thermodynamic and electrical metrics."""

    mode: str  # space_heating, dhw, defrost, immersion_only, cooling, idle
    is_cheap_tariff: bool
    tariff_slot: str
    delta_t: float | None
    condenser_delta_t: float | None
    thermal_kw: float
    electrical_kw: float
    compressor_el_kw: float
    immersion_el_kw: float
    power_source: str  # external_meter, eb101_current, frequency_model, idle
    cop: float | None
    carnot_cop: float | None
    carnot_efficiency_pct: float | None
    evaporator_depression: float | None
    supply_overshoot: float | None
    thermal_source: str = "idle"
    effective_supply: float | None = None
    effective_return: float | None = None


@dataclass
class EnergyAccumulators:
    """Persistent energy & cost counters."""

    heating_el_kwh: float = 0.0
    dhw_el_kwh: float = 0.0
    immersion_el_kwh: float = 0.0
    defrost_el_kwh: float = 0.0
    heating_th_kwh: float = 0.0
    dhw_th_kwh: float = 0.0
    cop_heating_el_kwh: float = 0.0
    cop_heating_th_kwh: float = 0.0
    cop_dhw_el_kwh: float = 0.0
    cop_dhw_th_kwh: float = 0.0
    cop_defrost_el_kwh: float = 0.0
    cop_valid_hours: float = 0.0
    g12w_cheap_el_kwh: float = 0.0
    g12w_peak_el_kwh: float = 0.0
    pv_covered_el_kwh: float = 0.0
    battery_covered_el_kwh: float = 0.0
    battery_avg_price_pln: float | None = None
    total_cost_pln: float = 0.0
    gross_cost_pln: float = 0.0
    hdd_accumulated: float = 0.0

    @property
    def total_el_kwh(self) -> float:
        """Total electrical energy consumed (heating + DHW + defrost + standby)."""
        return self.heating_el_kwh + self.dhw_el_kwh + self.defrost_el_kwh

    @property
    def total_th_kwh(self) -> float:
        """Total thermal energy delivered."""
        return self.heating_th_kwh + self.dhw_th_kwh


def is_g12w_cheap(dt: datetime) -> bool:
    """Return True if timestamp falls within Polish G12w cheap tariff zone."""
    if dt.weekday() >= 5:  # Saturday (5) or Sunday (6)
        return True
    hour = dt.hour
    return hour >= 22 or hour < 6 or (13 <= hour < 15)


def classify_g12w_slot(dt: datetime, pv_power_kw: float | None = None, battery_soc: float | None = None) -> str:
    """Classify current time & solar state into an optimization slot."""
    if pv_power_kw is not None and pv_power_kw >= 2.5 and (battery_soc is None or battery_soc >= 85.0):
        return "pv_surplus"
    if dt.weekday() >= 5:
        return "cheap_weekend"
    hour = dt.hour
    if 13 <= hour < 15:
        return "cheap_afternoon"
    if 4 <= hour < 6:
        return "cheap_pre_morning"
    if hour >= 22 or hour < 4:
        return "cheap_night"
    return "peak"


def normalize_prio(prio: str | None) -> str:
    """Normalize NIBE Prio register value (string mapping or numeric code)."""
    if not prio:
        return "unknown"
    val = str(prio).strip().lower()
    if val in ("10", "off"):
        return "off"
    if val in ("20", "hot water", "cwU", "cwu"):
        return "dhw"
    if val in ("30", "heat", "heating"):
        return "heat"
    if val in ("40", "41", "pool", "pool 2"):
        return "pool"
    if val in ("50", "transfer"):
        return "transfer"
    if val in ("60", "cooling"):
        return "cooling"
    return val


def is_defrost_active(defrosting: str | None) -> bool:
    """Check whether EB101 outdoor unit is currently actively defrosting."""
    if defrosting is None:
        return False
    val = str(defrosting).strip().lower()
    return val in ("1", "active", "yes", "true", "on")


def classify_mode(snap: TelemetrySnapshot) -> str:
    """Determine operating mode from Prio, Defrosting, Compressor Hz, and Immersion power."""
    if is_defrost_active(snap.defrosting) or snap.alarm == 183 or snap.eb101_alarm == 183:
        return "defrost"

    prio = normalize_prio(snap.prio)
    add_kw = max(0.0, snap.int_add_power or 0.0)
    freq = snap.cpr_freq or 0.0

    if prio == "cooling":
        return "cooling"
    if prio == "dhw":
        return "dhw"
    if prio == "heat":
        return "space_heating"
    if add_kw >= 0.2 and freq < 5.0:
        return "immersion_only"
    if freq >= 10.0:
        return "space_heating"
    return "idle"


def compute_instant_metrics(
    snap: TelemetrySnapshot,
    dt_now: datetime,
    config: dict[str, Any] | None = None,
) -> InstantMetrics:
    """Calculate instantaneous thermal power, electrical power, COP, and spreads."""
    cfg = config or {}
    tariff_mode = cfg.get("tariff_mode", DEFAULT_TARIFF_MODE)
    grid_voltage = float(cfg.get("grid_voltage", DEFAULT_GRID_VOLTAGE))
    cheap = is_g12w_cheap(dt_now) if tariff_mode == TARIFF_G12W else True
    slot = classify_g12w_slot(dt_now, snap.pv_power_kw, snap.battery_soc)

    mode = classify_mode(snap)
    supply_temp = next(
        (v for v in (snap.bt2_supply, snap.bt25_supply, snap.bt63_supply, snap.bt12_condenser_out) if v is not None),
        None,
    )
    return_temp = snap.eb101_bt3_return if snap.eb101_bt3_return is not None else snap.bt3_return

    delta_t: float | None = None
    if supply_temp is not None and return_temp is not None:
        delta_t = round(supply_temp - return_temp, 2)

    cond_out = snap.bt12_condenser_out if snap.bt12_condenser_out is not None else supply_temp
    condenser_delta_t: float | None = None
    if cond_out is not None and return_temp is not None:
        condenser_delta_t = round(cond_out - return_temp, 2)

    immersion_kw = round(max(0.0, snap.int_add_power or 0.0), 3)
    freq = max(0.0, snap.cpr_freq or 0.0)
    flow = max(0.0, snap.bf1_flow or 0.0)
    pump_pct = (
        float(snap.eb101_charge_pump_speed)
        if snap.eb101_charge_pump_speed is not None and snap.eb101_charge_pump_speed > 0
        else max(0.0, snap.supply_pump_speed or 0.0)
    )

    # 1. Electrical power input (kW) — 3-tier priority (computed first so Tier-3/4 thermal models can cross-check)
    compressor_el_kw = 0.0
    pump_el_kw = 0.045 * (pump_pct / 100.0) if pump_pct > 0 else 0.015
    power_source = "idle"

    if snap.external_power_kw is not None and snap.external_power_kw >= 0.0:
        electrical_kw = round(snap.external_power_kw, 3)
        compressor_el_kw = max(0.0, electrical_kw - immersion_kw - pump_el_kw)
        power_source = "external_meter"
    elif freq >= 10.0 and snap.eb101_current is not None and snap.eb101_current > 0.2:
        compressor_el_kw = (grid_voltage * snap.eb101_current * 0.96) / 1000.0
        electrical_kw = compressor_el_kw + immersion_kw + pump_el_kw
        power_source = "eb101_current"
    elif freq >= 10.0:
        t_cond = cond_out if cond_out is not None else 35.0
        compressor_el_kw = (0.25 + 0.026 * freq) * (1.0 + 0.018 * max(0.0, t_cond - 35.0))
        electrical_kw = compressor_el_kw + immersion_kw + pump_el_kw
        power_source = "frequency_model"
    elif immersion_kw > 0.05:
        electrical_kw = immersion_kw + pump_el_kw
        power_source = "immersion_only"
    else:
        electrical_kw = pump_el_kw if pump_pct > 5 else 0.015
        power_source = "idle"

    # 2. Thermal power delivered (kW) — 4-tier priority (works with or without physical BF1 flow meter)
    thermal_kw = 0.0
    thermal_source = "idle"
    nominal_flow = float(cfg.get("nominal_flow_l_min", DEFAULT_NOMINAL_FLOW_L_MIN))

    if mode in ("space_heating", "dhw"):
        if flow > 1.0 and snap.bt12_condenser_out is not None and return_temp is not None:
            cpr_th = max(0.0, (flow / 60.0) * WATER_CP_KJ_KG_K * (snap.bt12_condenser_out - return_temp))
            thermal_kw = cpr_th + immersion_kw
            thermal_source = "bf1_hydraulic"
        elif flow > 1.0 and delta_t is not None:
            total_th = max(0.0, (flow / 60.0) * WATER_CP_KJ_KG_K * delta_t)
            thermal_kw = max(total_th, immersion_kw)
            thermal_source = "bf1_hydraulic"
        elif snap.eb101_calc_power is not None and snap.eb101_calc_power > 0.3 and freq >= 10.0:
            thermal_kw = snap.eb101_calc_power + immersion_kw
            thermal_source = "eb101_calc_power"
        elif freq >= 10.0 and condenser_delta_t is not None and 0.8 <= condenser_delta_t <= 18.0:
            active_pump = pump_pct if pump_pct > 5.0 else 65.0
            est_flow = nominal_flow * max(0.30, min(1.0, active_pump / 100.0))
            cpr_th = (est_flow / 60.0) * WATER_CP_KJ_KG_K * condenser_delta_t
            if compressor_el_kw >= 0.25:
                cpr_th = max(compressor_el_kw * 1.3, min(compressor_el_kw * 6.5, cpr_th))
            thermal_kw = cpr_th + immersion_kw
            thermal_source = "pump_delta_t_estimate"
        elif freq >= 10.0 and compressor_el_kw > 0.0:
            t_cond_eff = cond_out if cond_out is not None else (50.0 if mode == "dhw" else (snap.calc_supply_s1 or 30.0))
            t_out_eff = snap.bt1_outdoor if snap.bt1_outdoor is not None else 2.0
            lift = max(12.0, (t_cond_eff + 4.0) - (t_out_eff - 6.0))
            eta_inv = 0.50 - 0.0012 * max(0.0, freq - 55.0)
            est_cop = max(1.6, min(6.2, eta_inv * ((t_cond_eff + 4.0 + 273.15) / lift)))
            thermal_kw = compressor_el_kw * est_cop + immersion_kw
            thermal_source = "ams10_compressor_map"
        else:
            thermal_kw = immersion_kw
            thermal_source = "immersion_only" if immersion_kw > 0.05 else "idle"
    elif mode == "immersion_only":
        thermal_kw = immersion_kw
        thermal_source = "immersion_only"

    thermal_kw = round(thermal_kw, 3)
    electrical_kw = round(electrical_kw, 3)
    compressor_el_kw = round(compressor_el_kw, 3)

    # 3. Instantaneous COP & Carnot Efficiency %
    cop: float | None = None
    carnot_cop: float | None = None
    carnot_eff_pct: float | None = None

    if mode in ("space_heating", "dhw", "immersion_only") and electrical_kw >= 0.12 and thermal_kw > 0.0:
        raw_cop = thermal_kw / electrical_kw
        cop = round(max(0.5, min(8.0, raw_cop)), 2)

    if mode in ("space_heating", "dhw") and cond_out is not None and snap.bt1_outdoor is not None:
        lift = max(5.0, cond_out - snap.bt1_outdoor)
        carnot_cop = round((cond_out + 273.15) / lift, 2)
        if cop is not None and carnot_cop > 0:
            carnot_eff_pct = round(min(90.0, (cop / carnot_cop) * 100.0), 1)

    evap_dep: float | None = None
    if snap.bt1_outdoor is not None and snap.bt16_evaporator is not None and freq >= 10.0:
        evap_dep = round(snap.bt1_outdoor - snap.bt16_evaporator, 2)

    supply_overshoot: float | None = None
    if supply_temp is not None and snap.calc_supply_s1 is not None:
        supply_overshoot = round(supply_temp - snap.calc_supply_s1, 2)

    return InstantMetrics(
        mode=mode,
        is_cheap_tariff=cheap,
        tariff_slot=slot,
        delta_t=delta_t,
        condenser_delta_t=condenser_delta_t,
        thermal_kw=thermal_kw,
        electrical_kw=electrical_kw,
        compressor_el_kw=compressor_el_kw,
        immersion_el_kw=immersion_kw,
        power_source=power_source,
        cop=cop,
        carnot_cop=carnot_cop,
        carnot_efficiency_pct=carnot_eff_pct,
        evaporator_depression=evap_dep,
        supply_overshoot=supply_overshoot,
        thermal_source=thermal_source,
        effective_supply=supply_temp,
        effective_return=return_temp,
    )


def is_cop_valid_step(metrics: InstantMetrics) -> bool:
    """Return False when the unit draws power in heating/DHW mode but no thermal estimate exists."""
    if metrics.mode in ("space_heating", "dhw") and metrics.electrical_kw >= 0.3 and metrics.thermal_kw <= 0.0:
        return False
    return True


def integrate_energy_step(
    acc: EnergyAccumulators,
    metrics: InstantMetrics,
    snap: TelemetrySnapshot,
    dt_seconds: float,
    config: dict[str, Any] | None = None,
    prev_battery_soc: float | None = None,
) -> None:
    """Integrate electrical/thermal energy and PLN cost over a single interval."""
    if dt_seconds <= 0:
        return
    dt_h = min(dt_seconds / 3600.0, MAX_INTEGRATION_STEP_HOURS)
    cfg = config or {}
    cheap_price = float(cfg.get("cheap_price_pln", DEFAULT_CHEAP_PRICE_PLN))
    peak_price = float(cfg.get("peak_price_pln", DEFAULT_PEAK_PRICE_PLN))
    tariff_mode = cfg.get("tariff_mode", DEFAULT_TARIFF_MODE)

    el_kwh = metrics.electrical_kw * dt_h
    th_kwh = metrics.thermal_kw * dt_h
    imm_kwh = metrics.immersion_el_kw * dt_h

    if metrics.mode == "dhw":
        acc.dhw_el_kwh += el_kwh
        acc.dhw_th_kwh += th_kwh
    elif metrics.mode == "defrost":
        acc.defrost_el_kwh += el_kwh
    else:
        acc.heating_el_kwh += el_kwh
        acc.heating_th_kwh += th_kwh

    if is_cop_valid_step(metrics):
        acc.cop_valid_hours += dt_h
        if metrics.mode == "dhw":
            acc.cop_dhw_el_kwh += el_kwh
            acc.cop_dhw_th_kwh += th_kwh
        elif metrics.mode == "defrost":
            acc.cop_defrost_el_kwh += el_kwh
        else:
            acc.cop_heating_el_kwh += el_kwh
            acc.cop_heating_th_kwh += th_kwh

    acc.immersion_el_kwh += imm_kwh

    if metrics.is_cheap_tariff or tariff_mode != TARIFF_G12W:
        acc.g12w_cheap_el_kwh += el_kwh
        unit_price = cheap_price
    else:
        acc.g12w_peak_el_kwh += el_kwh
        unit_price = peak_price

    acc.gross_cost_pln += el_kwh * unit_price

    # Track blended battery charge cost (PV = 0 PLN/kWh vs grid = unit_price / round-trip eff.)
    surplus_pv_kw = max(0.0, (snap.pv_power_kw or 0.0) - 0.6)
    if snap.battery_soc is not None and prev_battery_soc is not None:
        delta_soc = snap.battery_soc - prev_battery_soc
        if delta_soc >= 0.5:
            if surplus_pv_kw > 0.3 and (snap.grid_import_kw or 0.0) < 0.3:
                charge_price = 0.0
            else:
                charge_price = unit_price / BATTERY_ROUND_TRIP_EFFICIENCY
            current_avg = (
                acc.battery_avg_price_pln
                if acc.battery_avg_price_pln is not None
                else (cheap_price / BATTERY_ROUND_TRIP_EFFICIENCY)
            )
            w = min(0.5, delta_soc / max(10.0, snap.battery_soc))
            acc.battery_avg_price_pln = round(
                max(
                    0.0,
                    min(
                        peak_price / BATTERY_ROUND_TRIP_EFFICIENCY,
                        current_avg * (1.0 - w) + charge_price * w,
                    ),
                ),
                4,
            )

    # 3-way split: Grid Import vs Direct PV Surplus vs Battery Discharge
    if snap.grid_import_kw is not None and metrics.electrical_kw > 0.05:
        grid_hp_kw = min(metrics.electrical_kw, max(0.0, snap.grid_import_kw))
        non_grid_kw = max(0.0, metrics.electrical_kw - grid_hp_kw)
        direct_pv_kw = min(non_grid_kw, surplus_pv_kw)
        battery_kw = max(0.0, non_grid_kw - direct_pv_kw)
        grid_kwh = grid_hp_kw * dt_h
        pv_kwh = direct_pv_kw * dt_h
        battery_kwh = battery_kw * dt_h
    else:
        direct_pv_kw = (
            min(metrics.electrical_kw, surplus_pv_kw)
            if metrics.electrical_kw > 0.05
            else 0.0
        )
        pv_kwh = direct_pv_kw * dt_h
        battery_kwh = 0.0
        grid_kwh = max(0.0, el_kwh - pv_kwh)

    battery_unit_price = (
        acc.battery_avg_price_pln
        if acc.battery_avg_price_pln is not None
        else (cheap_price / BATTERY_ROUND_TRIP_EFFICIENCY)
    )
    acc.pv_covered_el_kwh += pv_kwh
    acc.battery_covered_el_kwh += battery_kwh
    acc.total_cost_pln += (grid_kwh * unit_price) + (battery_kwh * battery_unit_price)

    if snap.bt1_outdoor is not None and snap.bt1_outdoor < 15.0:
        # Heating Degree Days (base 18 C)
        acc.hdd_accumulated += max(0.0, 18.0 - snap.bt1_outdoor) * (dt_h / 24.0)


@dataclass
class CycleSummary:
    """Rolling 24h compressor, defrost, and DHW standing-loss metrics."""

    starts_1h: int = 0
    starts_24h: int = 0
    avg_run_min_24h: float | None = None
    defrosts_24h: int = 0
    defrost_time_pct_24h: float = 0.0
    immersion_min_24h: float = 0.0
    dhw_decay_c_per_h: float | None = None


def evaluate_cycles_and_decay(
    history: list[dict[str, Any]],
    start_events: list[float],
    run_durations_min: list[float],
    defrost_events: list[float],
    now_ts: float,
) -> CycleSummary:
    """Compute rolling 1h/24h cycle stats and passive DHW tank decay rate."""
    cutoff_1h = now_ts - 3600.0
    cutoff_24h = now_ts - 86400.0

    starts_1h = sum(1 for ts in start_events if ts >= cutoff_1h)
    starts_24h = sum(1 for ts in start_events if ts >= cutoff_24h)
    defrosts_24h = sum(1 for ts in defrost_events if ts >= cutoff_24h)

    recent_runs = [d for d in run_durations_min[-50:] if d > 0]
    avg_run = round(sum(recent_runs) / len(recent_runs), 1) if recent_runs else None

    recent_hist = [pt for pt in history if pt.get("ts", 0) >= cutoff_24h]
    defrost_pts = sum(1 for pt in recent_hist if pt.get("mode") == "defrost")
    imm_pts = sum(1 for pt in recent_hist if (pt.get("add_kw") or 0) > 0.05)

    defrost_pct = round((defrost_pts / len(recent_hist)) * 100.0, 1) if recent_hist else 0.0
    # Each point in rolling history represents ~5 min (300 s) when steady, or proportional span
    span_hours = 24.0 if len(recent_hist) >= 24 else max(0.0, len(recent_hist) * (5.0 / 60.0))
    imm_min = round((imm_pts / len(recent_hist)) * span_hours * 60.0, 1) if recent_hist else 0.0

    # Passive DHW cooling rate (°C/h) across idle (non-DHW) spans without sudden shower draw (>2.5 °C drop/step)
    decay_rates: list[float] = []
    run_start_pt: dict[str, Any] | None = None
    prev_pt: dict[str, Any] | None = None

    for pt in recent_hist:
        bt7 = pt.get("bt7")
        mode = pt.get("mode")
        ts = pt.get("ts")
        if bt7 is None or ts is None or mode == "dhw":
            if run_start_pt and prev_pt and (prev_pt["ts"] - run_start_pt["ts"]) >= 3600:
                dt_h = (prev_pt["ts"] - run_start_pt["ts"]) / 3600.0
                drop = run_start_pt["bt7"] - prev_pt["bt7"]
                if 0.0 <= drop < 12.0:
                    decay_rates.append(drop / dt_h)
            run_start_pt = None
            prev_pt = None
            continue

        if prev_pt is not None:
            step_drop = prev_pt["bt7"] - bt7
            if step_drop > 2.2 or step_drop < -0.5:
                # Sudden draw (shower) or heat-up: close segment before draw
                if run_start_pt and (prev_pt["ts"] - run_start_pt["ts"]) >= 3600:
                    dt_h = (prev_pt["ts"] - run_start_pt["ts"]) / 3600.0
                    drop = run_start_pt["bt7"] - prev_pt["bt7"]
                    if 0.0 <= drop < 12.0:
                        decay_rates.append(drop / dt_h)
                run_start_pt = pt
            prev_pt = pt
        else:
            run_start_pt = pt
            prev_pt = pt

    if run_start_pt and prev_pt and (prev_pt["ts"] - run_start_pt["ts"]) >= 3600:
        dt_h = (prev_pt["ts"] - run_start_pt["ts"]) / 3600.0
        drop = run_start_pt["bt7"] - prev_pt["bt7"]
        if 0.0 <= drop < 12.0:
            decay_rates.append(drop / dt_h)

    dhw_decay = round(sum(decay_rates) / len(decay_rates), 2) if decay_rates else None

    return CycleSummary(
        starts_1h=starts_1h,
        starts_24h=starts_24h,
        avg_run_min_24h=avg_run,
        defrosts_24h=defrosts_24h,
        defrost_time_pct_24h=defrost_pct,
        immersion_min_24h=imm_min,
        dhw_decay_c_per_h=dhw_decay,
    )


def generate_recommendations(
    snap: TelemetrySnapshot,
    metrics: InstantMetrics,
    cycles: CycleSummary,
    energy_24h: dict[str, Any],
    telemetry_info: dict[str, Any],
    config: dict[str, Any] | None = None,
    history: list[dict[str, Any]] | None = None,
    tz: Any = None,
) -> list[dict[str, Any]]:
    """Generate actionable, BA-SVM menu-mapped optimization recommendations."""
    cfg = config or {}
    emitter = cfg.get("emitter_type", DEFAULT_EMITTER_TYPE)
    bivalence = float(cfg.get("bivalence_temp", DEFAULT_BIVALENCE_TEMP))
    dt_min, dt_max = EMITTER_DELTA_T_TARGETS.get(emitter, (4.0, 7.0))
    recs: list[dict[str, Any]] = []

    # 1. Immersion heater running in mild weather / Stop Temp Additive too high
    if (snap.int_add_power or 0.0) > 0.05 and (snap.bt1_outdoor is None or snap.bt1_outdoor > bivalence):
        recs.append({
            "id": "immersion_mild_weather",
            "severity": "critical",
            "category": "immersion",
            "title_en": "Resistive immersion heater running above bivalence temperature",
            "title_pl": "Grzałka elektryczna działa powyżej temperatury biwalentnej",
            "detail_en": (
                f"Internal heater is drawing {snap.int_add_power:.2f} kW at {snap.bt1_outdoor}°C outdoor "
                f"(COP 1.0 vs ~3.5 compressor). Lower Stop Temp Additive to {bivalence}°C or enable Immersion Guard."
            ),
            "detail_pl": (
                f"Grzałka pobiera {snap.int_add_power:.2f} kW przy {snap.bt1_outdoor}°C na zewnątrz "
                f"(COP 1.0 zamiast ~3.5). Ustaw temp. zatrzymania grzałki na {bivalence}°C lub włącz blokadę grzałki."
            ),
            "menu_ref": "Menu 4.9.2",
            "register": 47376,
            "suggested_value": f"{bivalence} °C",
            "estimated_saving_pct": 25,
        })
    elif snap.stop_temp_additive is not None and snap.stop_temp_additive > bivalence + 2.0:
        recs.append({
            "id": "stop_temp_additive_high",
            "severity": "warning",
            "category": "immersion",
            "title_en": "Stop temperature for additive heat is above bivalence point",
            "title_pl": "Temperatura blokady grzałki jest ustawiona zbyt wysoko",
            "detail_en": (
                f"Register 47376 is {snap.stop_temp_additive}°C (factory +15°C). Lower to {bivalence}°C "
                "so resistive heat only assists during deep frost."
            ),
            "detail_pl": (
                f"Rejestr 47376 ma wartość {snap.stop_temp_additive}°C (fabrycznie +15°C). Obniż do {bivalence}°C, "
                "aby grzałka nie włączała się w łagodną pogodę."
            ),
            "menu_ref": "Menu 4.9.2",
            "register": 47376,
            "suggested_value": f"{bivalence} °C",
            "estimated_saving_pct": 15,
        })

    # 2. Steep heating curve / room overheating / BT2 overshoot
    if (
        snap.room_temp is not None
        and snap.target_room_temp is not None
        and snap.room_temp > snap.target_room_temp + 0.8
        and (snap.heat_curve_s1 or 0) >= 5
    ):
        recs.append({
            "id": "steep_heating_curve",
            "severity": "warning",
            "category": "curve",
            "title_en": "Heating curve appears steeper than needed",
            "title_pl": "Krzywa grzewcza prawdopodobnie zawyżona",
            "detail_en": (
                f"Room is {snap.room_temp:.1f}°C vs {snap.target_room_temp:.1f}°C target. "
                "Lower Heat Curve S1 by 1 step (-2–3% energy per 1°C lower flow temp)."
            ),
            "detail_pl": (
                f"Temperatura w pokoju ({snap.room_temp:.1f}°C) przekracza zadaną ({snap.target_room_temp:.1f}°C). "
                "Obniż krzywą grzewczą S1 o 1 poziom — każdy 1°C mniej na zasilaniu to ok. 2–3% oszczędności."
            ),
            "menu_ref": "Menu 1.9.1",
            "register": 47007,
            "suggested_value": f"{max(1, int((snap.heat_curve_s1 or 6) - 1))}",
            "estimated_saving_pct": 8,
        })
    elif metrics.supply_overshoot is not None and metrics.supply_overshoot > 2.8 and metrics.mode == "space_heating":
        recs.append({
            "id": "supply_overshoot",
            "severity": "warning",
            "category": "hydraulics",
            "title_en": "Supply temperature BT2 overshooting Calc. Supply S1",
            "title_pl": "Temperatura zasilania BT2 przekracza obliczoną S1",
            "detail_en": (
                f"BT2 is +{metrics.supply_overshoot:.1f}°C above Calc. S1. Check for throttled floor/TRV loops "
                "causing heat buildup and premature compressor stops."
            ),
            "detail_pl": (
                f"BT2 jest o +{metrics.supply_overshoot:.1f}°C wyższe od Calc. S1. Sprawdź czy pętle podłogówki / głowice "
                "nie są przymknięte — otwórz pętle i obniż krzywą."
            ),
            "menu_ref": "Menu 1.9.1",
            "register": 47011,
            "suggested_value": "-1",
            "estimated_saving_pct": 6,
        })

    # 3 & 4. Delta-T tuning (too small or too large during steady space heating)
    if metrics.mode == "space_heating" and (snap.cpr_freq or 0) >= 25 and metrics.delta_t is not None:
        if metrics.delta_t < max(2.2, dt_min - 1.5):
            recs.append({
                "id": "delta_t_too_low",
                "severity": "info",
                "category": "hydraulics",
                "title_en": "Flow-to-return Delta-T is very small",
                "title_pl": "Zbyt mała różnica temperatur Delta-T (BT2 - BT3)",
                "detail_en": (
                    f"Delta-T is {metrics.delta_t:.1f}°C (target {dt_min}–{dt_max}°C for {emitter}). "
                    "Circulation pump speed may be too high or a bypass valve is bleeding supply into return."
                ),
                "detail_pl": (
                    f"Delta-T wynosi {metrics.delta_t:.1f}°C (cel {dt_min}–{dt_max}°C). "
                    "Pompa obiegowa może pracować zbyt szybko lub zawór różnicowy/bypass puszcza wodę na powrót."
                ),
                "menu_ref": "Menu 5.1.14",
                "register": 43437,
                "suggested_value": "Auto / lower pump speed",
                "estimated_saving_pct": 4,
            })
        elif metrics.delta_t > dt_max + 2.0:
            recs.append({
                "id": "delta_t_too_high",
                "severity": "warning",
                "category": "hydraulics",
                "title_en": "Flow-to-return Delta-T is elevated (restricted flow)",
                "title_pl": "Zbyt duża Delta-T (ograniczony przepływ wody)",
                "detail_en": (
                    f"Delta-T is {metrics.delta_t:.1f}°C (target {dt_min}–{dt_max}°C). "
                    "Clean the magnetic/mud strainer filter and open closed heating circuits."
                ),
                "detail_pl": (
                    f"Delta-T wynosi {metrics.delta_t:.1f}°C (cel {dt_min}–{dt_max}°C). "
                    "Wyczyść filtr siatkowy/magnetyczny i otwórz przymknięte pętle grzewcze."
                ),
                "menu_ref": "Menu 5.1.14",
                "register": 40072,
                "suggested_value": "> 12 L/min",
                "estimated_saving_pct": 7,
            })

    # 5. Compressor short-cycling
    if cycles.starts_1h >= 3 or (cycles.starts_24h >= 24 and (cycles.avg_run_min_24h or 99) < 25):
        recs.append({
            "id": "compressor_short_cycling",
            "severity": "warning",
            "category": "cycles",
            "title_en": "Frequent compressor starts (short-cycling)",
            "title_pl": "Częste starty sprężarki (taktowanie)",
            "detail_en": (
                f"{cycles.starts_1h} starts/h ({cycles.starts_24h} in 24h). "
                "Widen Degree Minutes start threshold from -60 to -100..-120 and open room loops."
            ),
            "detail_pl": (
                f"{cycles.starts_1h} startów/h ({cycles.starts_24h} w 24h). "
                "Zwiększ próg startu sprężarki (Stopniominuty) z -60 na -100..-120 i otwórz przepływy."
            ),
            "menu_ref": "Menu 4.9.3",
            "register": 47206,
            "suggested_value": "-100 DM",
            "estimated_saving_pct": 6,
        })

    # 6. High DHW standing losses
    if cycles.dhw_decay_c_per_h is not None and cycles.dhw_decay_c_per_h > 1.2:
        recs.append({
            "id": "dhw_high_decay",
            "severity": "warning",
            "category": "dhw",
            "title_en": "Rapid DHW tank cooling between draws",
            "title_pl": "Szybkie wychładzanie zasobnika CWU bez poboru",
            "detail_en": (
                f"Tank cools at {cycles.dhw_decay_c_per_h:.2f}°C/h. Check if hot water recirculation (HWC) runs 24/7 "
                "or inspect 3-way valve QN10 for heat bleed."
            ),
            "detail_pl": (
                f"Zasobnik stygnie w tempie {cycles.dhw_decay_c_per_h:.2f}°C/h. Wyłącz ciągłą cyrkulację CWU (harmonogram) "
                "lub sprawdź szczelność zaworu trójdrogowego QN10."
            ),
            "menu_ref": "Menu 2.9.2",
            "register": 47054,
            "suggested_value": "5 min / 25 min or schedule",
            "estimated_saving_pct": 10,
        })

    # 7. DHW Luxury mode outside PV surplus
    if snap.hw_comfort_mode and snap.hw_comfort_mode.lower() == "luxury" and metrics.tariff_slot != "pv_surplus":
        recs.append({
            "id": "dhw_luxury_constant",
            "severity": "info",
            "category": "dhw",
            "title_en": "Hot water comfort set to Luxury outside solar surplus",
            "title_pl": "Tryb CWU Luksus aktywny poza nadwyżką PV",
            "detail_en": (
                "Keeping DHW tank near 58°C forces high condensing pressure and frequent reheats. "
                "Use Economy/Normal on grid and reserve Luxury for FoxESS PV surplus."
            ),
            "detail_pl": (
                "Utrzymywanie CWU w trybie Luksus (~58°C) obniża COP sprężarki. "
                "Przełącz na Normal/Ekonomiczny i uruchamiaj Luksus tylko przy nadwyżce PV."
            ),
            "menu_ref": "Menu 2.2",
            "register": 47041,
            "suggested_value": "Normal / Economy",
            "estimated_saving_pct": 7,
        })

    # 8. G12w Peak tariff share too high (require >= 18h window to avoid partial-day false positives)
    peak_share = energy_24h.get("peak_share_pct")
    sample_hours = float(energy_24h.get("sample_hours", 24.0))
    if (
        cfg.get("tariff_mode", DEFAULT_TARIFF_MODE) == TARIFF_G12W
        and sample_hours >= 18.0
        and peak_share is not None
        and peak_share > 45.0
    ):
        recs.append({
            "id": "g12w_high_peak_share",
            "severity": "info",
            "category": "tariff",
            "title_en": "High G12w peak-tariff energy consumption",
            "title_pl": "Wysoki udział drogiej taryfy szczytowej G12w",
            "detail_en": (
                f"{peak_share:.0f}% of consumption occurred during expensive G12w hours. "
                "Enable G12w Thermal Shift to pre-heat during 13:00–15:00 (warmest air + cheap rate) and 04:00–06:00."
            ),
            "detail_pl": (
                f"{peak_share:.0f}% energii zużyto w drogiej strefie G12w. "
                "Włącz przesunięcie G12w, aby dogrzewać dom i CWU w oknach 13:00–15:00 (najwyższe COP) oraz 04:00–06:00."
            ),
            "menu_ref": "HA Optimizer",
            "register": 47011,
            "suggested_value": "+1 offset in cheap windows",
            "estimated_saving_pct": 14,
        })

    # 9. RS485 bus overload / missing LOG.SET
    total_enabled = telemetry_info.get("total_enabled_entities", 0)
    if total_enabled > BUS_SATURATION_THRESHOLD:
        recs.append({
            "id": "rs485_bus_overload",
            "severity": "warning",
            "category": "telemetry",
            "title_en": "Too many NIBE entities enabled — RS485 polling slowed",
            "title_pl": "Zbyt wiele aktywnych encji NIBE spowalnia magistralę RS485",
            "detail_en": (
                f"{total_enabled} Nibe entities are enabled (recommended <= 31). Disable unused sensors and load LOG.SET via USB Menu 7."
            ),
            "detail_pl": (
                f"Włączono {total_enabled} encji NIBE (zalecane <= 31). Wyłącz zbędne sensory i wgraj plik LOG.SET przez USB Menu 7."
            ),
            "menu_ref": "Menu 7 (USB)",
            "register": 40004,
            "suggested_value": "Load 20-slot LOG.SET",
            "estimated_saving_pct": 0,
        })

    # 10. Low Carnot efficiency during steady compression
    if (
        metrics.mode in ("space_heating", "dhw")
        and (snap.cpr_freq or 0) >= 30
        and metrics.carnot_efficiency_pct is not None
        and metrics.carnot_efficiency_pct < 26.0
    ):
        recs.append({
            "id": "low_carnot_efficiency",
            "severity": "info",
            "category": "efficiency",
            "title_en": "Low Carnot efficiency relative to outdoor/supply lift",
            "title_pl": "Niska sprawność Carnota względem różnicy temperatur",
            "detail_en": (
                f"Carnot efficiency is {metrics.carnot_efficiency_pct:.1f}% (healthy inverter target 40–55%). "
                "Inspect outdoor coil for ice/leaves and verify BF1 flow & Delta-T."
            ),
            "detail_pl": (
                f"Sprawność Carnota wynosi {metrics.carnot_efficiency_pct:.1f}% (zdrowy zakres 40–55%). "
                "Sprawdź parownik jednostki zewnętrznej (oblodzenie/liście) oraz przepływ BF1."
            ),
            "menu_ref": "Outdoor Unit",
            "register": 44363,
            "suggested_value": "Inspect evaporator & flow",
            "estimated_saving_pct": 8,
        })

    # 11. Excessive daily DHW consumption (> 6.0 kWh_el in 24h)
    dhw_kwh_24h = energy_24h.get("dhw_el_kwh") or 0.0
    if dhw_kwh_24h > 6.0:
        dhw_share = energy_24h.get("dhw_share_pct")
        share_en = f" ({dhw_share:.0f}% of total)" if dhw_share is not None else ""
        share_pl = f" ({dhw_share:.0f}% całości)" if dhw_share is not None else ""
        recs.append({
            "id": "dhw_excessive_daily_kwh",
            "severity": "warning",
            "category": "dhw",
            "title_en": f"High daily DHW energy usage ({dhw_kwh_24h:.1f} kWh/24h)",
            "title_pl": f"Wysokie dobowe zużycie energii na CWU ({dhw_kwh_24h:.1f} kWh/24h)",
            "detail_en": (
                f"Hot water used {dhw_kwh_24h:.1f} kWh{share_en} vs typical 2.5–4.5 kWh/day. "
                "Switch from Luxury to Normal/Economy and schedule HWC recirculation pump."
            ),
            "detail_pl": (
                f"Podgrzew CWU pobrał {dhw_kwh_24h:.1f} kWh{share_pl} (typowo 2,5–4,5 kWh/dzień). "
                "Przełącz tryb z Luksus na Normal/Ekonomiczny i ogranicz czas pompy cyrkulacji CWU."
            ),
            "menu_ref": "Menu 2.2 / 2.9.2",
            "register": 47041,
            "suggested_value": "Normal / Economy + HWC schedule",
            "estimated_saving_pct": 12,
        })

    # 12. Night setback active during cheap G12w hours forcing morning peak recovery
    if history:
        night_setback_pts = 0
        morning_peak_pts = 0
        for pt in history:
            ts = pt.get("ts")
            if not ts:
                continue
            hour = datetime.fromtimestamp(float(ts), tz=tz).hour
            if 1 <= hour <= 5 and pt.get("mode") == "idle" and pt.get("calc_s1") is not None and float(pt["calc_s1"]) <= 17.5:
                night_setback_pts += 1
            if 7 <= hour <= 11 and pt.get("mode") == "space_heating" and (pt.get("dm") or 0) <= -180:
                morning_peak_pts += 1
        if night_setback_pts >= 4 and morning_peak_pts >= 3:
            recs.append({
                "id": "night_setback_in_cheap_tariff",
                "severity": "warning",
                "category": "tariff",
                "title_en": "Night setback blocks heating in cheap G12w night window",
                "title_pl": "Obniżenie nocne blokuje grzanie w taniej taryfie G12w",
                "detail_en": (
                    "Calc. Supply S1 dropped <=17.5°C overnight (cheap G12w) and triggered heavy morning recovery "
                    "during expensive peak hours (06:00–13:00). Disable night setback in Menu 1.9.5."
                ),
                "detail_pl": (
                    "Calc. Supply S1 spadło w nocy do <=17,5°C (tania strefa G12w), wymuszając mocne dogrzewanie "
                    "w drogim szczycie porannym (06:00–13:00). Wyłącz obniżenie nocne w Menu 1.9.5."
                ),
                "menu_ref": "Menu 1.9.5",
                "register": 47011,
                "suggested_value": "Disable night setback",
                "estimated_saving_pct": 15,
            })

    return recs


def classify_anode_status(
    anode_raw: str | None,
    alarm: int | None,
) -> dict[str, Any]:
    """Classify AA8 / FR1 titanium anode health from reg 40074 and Alarm 166."""
    alarm_166_active = alarm is not None and int(alarm) == 166
    raw_clean = str(anode_raw).strip() if anode_raw is not None else ""
    if raw_clean.lower() in ("unknown", "unavailable", "none", ""):
        raw_clean = ""

    if alarm_166_active:
        return {
            "status": "fault",
            "raw_value": raw_clean or None,
            "register": 40074,
            "alarm_166_active": True,
            "detail_en": "Active NIBE Alarm 166 (Electrical anode / AA8 board fault). Check AA8 LED and wiring.",
            "detail_pl": "Aktywny alarm NIBE 166 (błąd anody elektrycznej / płytki AA8). Sprawdź diodę LED na AA8 i przewody.",
        }

    if raw_clean:
        low = raw_clean.lower()
        fault_tokens = ("fault", "error", "alarm", "fail", "broken", "short", "open", "incorrect", "bad")
        ok_tokens = ("ok", "normal", "good", "active", "on")
        if any(tok in low for tok in fault_tokens):
            return {
                "status": "fault",
                "raw_value": raw_clean,
                "register": 40074,
                "alarm_166_active": False,
                "detail_en": f"Register 40074 reports '{raw_clean}'. Inspect AA8 LED and anode wiring.",
                "detail_pl": f"Rejestr 40074 zgłasza „{raw_clean}”. Sprawdź diodę LED na płytce AA8 i okablowanie anody.",
            }
        if any(tok in low for tok in ok_tokens):
            return {
                "status": "ok",
                "raw_value": raw_clean,
                "register": 40074,
                "alarm_166_active": False,
                "detail_en": f"Register 40074 reports '{raw_clean}'. Titanium anode protection OK.",
                "detail_pl": f"Rejestr 40074 zgłasza „{raw_clean}”. Ochrona anody tytanowej OK.",
            }
        return {
            "status": "reported",
            "raw_value": raw_clean,
            "register": 40074,
            "alarm_166_active": False,
            "detail_en": f"Register 40074 raw value: {raw_clean}. Cross-check AA8 LED (green = OK) to confirm meaning.",
            "detail_pl": f"Surowa wartość rejestru 40074: {raw_clean}. Potwierdź diodą LED na AA8 (zielona = OK).",
        }

    return {
        "status": "no_telemetry",
        "raw_value": None,
        "register": 40074,
        "alarm_166_active": False,
        "detail_en": "No Alarm 166 active; register 40074 not enabled or not populated by firmware. Check AA8 LED physically.",
        "detail_pl": "Brak alarmu 166; rejestr 40074 nie jest włączony lub nie jest udostępniany przez firmware. Sprawdź diodę LED na AA8.",
    }


def detect_hardware_faults(
    snap: TelemetrySnapshot,
    metrics: InstantMetrics,
    cycles: CycleSummary,
    icing_duration_min: float = 0.0,
    dhw_heating_supply_rise_c: float | None = None,
) -> list[dict[str, Any]]:
    """Detect hardware-level alarms, refrigerant anomalies, hydraulic blockages, and sensor faults."""
    alerts: list[dict[str, Any]] = []

    # 1. Indoor / Outdoor unit active alarms
    for reg, code, source in (
        (45001, snap.alarm, "Indoor BA-SVM / VVM320"),
        (44075, snap.eb101_alarm, "Outdoor EB101"),
    ):
        if code is not None and int(code) > 0:
            alarm_id = int(code)
            if alarm_id in NIBE_INFO_ALARM_CODES:
                continue
            desc_en, desc_pl = NIBE_ALARM_DESCRIPTIONS.get(
                alarm_id,
                (f"Active NIBE alarm #{alarm_id}", f"Aktywny alarm NIBE nr {alarm_id}"),
            )
            alerts.append({
                "id": f"alarm_{reg}_{alarm_id}",
                "severity": "critical",
                "register": reg,
                "title_en": f"{source} Alarm {alarm_id}",
                "title_pl": f"{source}: Alarm {alarm_id}",
                "detail_en": desc_en,
                "detail_pl": desc_pl,
            })

    # 2. High compressor discharge hot gas temp (BT14)
    if snap.bt14_hot_gas is not None and snap.bt14_hot_gas >= 98.0:
        critical = snap.bt14_hot_gas >= 108.0
        alerts.append({
            "id": "high_hot_gas_bt14",
            "severity": "critical" if critical else "warning",
            "register": 44059,
            "title_en": f"High compressor discharge temp BT14 ({snap.bt14_hot_gas:.1f}°C)",
            "title_pl": f"Wysoka temperatura gorącego gazu BT14 ({snap.bt14_hot_gas:.1f}°C)",
            "detail_en": "Risk of compressor overheating (>105°C). Check refrigerant charge, EEV valve, or restricted condenser flow.",
            "detail_pl": "Ryzyko przegrzania sprężarki (>105°C). Sprawdź ilość czynnika, zawór EEV lub przepływ wody w skraplaczu.",
        })

    # 3. Severe hydraulic flow restriction (clogged mud strainer / closed zone valves / airlock)
    pump_pct_chk = snap.eb101_charge_pump_speed or snap.supply_pump_speed or 0.0
    if (
        (snap.cpr_freq or 0) >= 35.0
        and pump_pct_chk >= 80.0
        and snap.bf1_flow is not None
        and snap.bf1_flow < 7.0
    ):
        alerts.append({
            "id": "severe_low_flow_bf1",
            "severity": "critical",
            "register": 40072,
            "title_en": f"Severe flow restriction ({snap.bf1_flow:.1f} L/min at {pump_pct_chk:.0f}% pump)",
            "title_pl": f"Krytycznie niski przepływ wody ({snap.bf1_flow:.1f} l/min przy pompie {pump_pct_chk:.0f}%)",
            "detail_en": "Clean magnetic/mesh strainer immediately and check air bleeders / manifold valves.",
            "detail_pl": "Wyczyść filtr magnetyczny/siatkowy, odpowietrz układ i sprawdź otwarcie zaworów na rozdzielaczach.",
        })

    # 4. Weeping 3-way diverting valve (QN10) — heating loop heats up during DHW cycle or excessive decay
    if dhw_heating_supply_rise_c is not None and dhw_heating_supply_rise_c > 3.5:
        alerts.append({
            "id": "leaky_3way_valve_qn10",
            "severity": "warning",
            "register": 40008,
            "title_en": "Suspected weeping 3-way diverting valve (QN10)",
            "title_pl": "Podejrzenie nieszczelności zaworu 3-drogowego (QN10)",
            "detail_en": (
                f"Supply temp BT2 rose +{dhw_heating_supply_rise_c:.1f}°C during DHW mode — hot tank water may be leaking into floor/radiator loop."
            ),
            "detail_pl": (
                f"Zasilanie CO (BT2) wzrosło o +{dhw_heating_supply_rise_c:.1f}°C podczas grzania CWU — zawór QN10 może przepuszczać ciepło do instalacji CO."
            ),
        })

    # 5. Evaporator icing / defrost anomaly
    if icing_duration_min >= 45.0 or cycles.defrosts_24h > 24:
        alerts.append({
            "id": "evaporator_icing_defrost",
            "severity": "warning",
            "register": 44363,
            "title_en": "Excessive evaporator icing or defrost cycling",
            "title_pl": "Nadmierne oblodzenie parownika lub zbyt częste odszranianie",
            "detail_en": (
                f"Evaporator depression {metrics.evaporator_depression or 0:.1f}°C / {cycles.defrosts_24h} defrosts in 24h. "
                "Inspect outdoor fan airflow, condensate drain ice, and BT16 sensor placement."
            ),
            "detail_pl": (
                f"Różnica BT1-BT16: {metrics.evaporator_depression or 0:.1f}°C / {cycles.defrosts_24h} cykli defrost/24h. "
                "Sprawdź drożność wentylatora, odpływ skroplin oraz czujnik BT16."
            ),
        })

    # 6. NTC sensor fault (sentinel values <-45 C or >125 C)
    for label, reg, val in (
        ("BT1 Outdoor", 40004, snap.bt1_outdoor),
        ("BT2 Supply", 40008, metrics.effective_supply),
        ("BT3 Return", 44055, metrics.effective_return),
        ("BT7 HW Top", 40013, snap.bt7_hw_top),
        ("BT12 Condenser", 44058, snap.bt12_condenser_out),
        ("BT16 Evaporator", 44363, snap.bt16_evaporator),
    ):
        if val is not None and (val < -45.0 or val > 125.0):
            alerts.append({
                "id": f"sensor_fault_{reg}",
                "severity": "critical",
                "register": reg,
                "title_en": f"NTC sensor out-of-range: {label} ({val}°C)",
                "title_pl": f"Błąd odczytu czujnika NTC {label} ({val}°C)",
                "detail_en": "Check sensor wiring/resistance (open or shorted NTC thermistor).",
                "detail_pl": "Sprawdź okablowanie lub rezystancję termistora NTC (przerwa lub zwarcie).",
            })

    # 7. Inverter heatsink overheating
    if snap.inverter_temp is not None and snap.inverter_temp >= 75.0:
        alerts.append({
            "id": "inverter_overtemp",
            "severity": "warning",
            "register": 44978,
            "title_en": f"Outdoor inverter temperature high ({snap.inverter_temp:.1f}°C)",
            "title_pl": f"Wysoka temperatura falownika jednostki zewnętrznej ({snap.inverter_temp:.1f}°C)",
            "detail_en": "Ensure outdoor unit rear/fan grille is unobstructed and clean.",
            "detail_pl": "Upewnij się, że wymiennik i chłodzenie falownika na zewnątrz nie są zasłonięte.",
        })

    # 8. Titanium anode / AA8 board fault from register 40074 (Alarm 166 already covered by loop #1)
    if (snap.alarm is None or int(snap.alarm) != 166) and classify_anode_status(
        snap.anode_status, snap.alarm
    )["status"] == "fault":
        alerts.append({
            "id": "anode_aa8_fault",
            "severity": "critical",
            "register": 40074,
            "title_en": f"Titanium anode / AA8 fault ({snap.anode_status})",
            "title_pl": f"Błąd anody tytanowej / AA8 ({snap.anode_status})",
            "detail_en": "Register 40074 reports an anode fault. Check AA8 potentiostat board LED and tank ground wiring.",
            "detail_pl": "Rejestr 40074 zgłasza błąd anody. Sprawdź diodę LED na płytce AA8 i połączenie masowe zasobnika.",
        })

    return alerts


def compute_health_score(
    alerts: list[dict[str, Any]],
    recommendations: list[dict[str, Any]],
    metrics: InstantMetrics,
    telemetry_ready: bool,
) -> tuple[int, str]:
    """Compute overall 0-100 efficiency/health score and summary state key."""
    if not telemetry_ready:
        return 100, "warming_up"

    score = 100
    has_critical_alert = any(a["severity"] == "critical" for a in alerts)
    for alert in alerts:
        score -= 25 if alert["severity"] == "critical" else 12
    for rec in recommendations:
        sev = rec["severity"]
        if sev == "critical":
            score -= 20
        elif sev == "warning":
            score -= 8
        else:
            score -= 3

    score = max(0, min(100, score))

    if has_critical_alert or len(alerts) > 0:
        return score, "hardware_alert"
    if metrics.immersion_el_kw > 0.05:
        return score, "immersion_active"
    if any(r["severity"] in ("critical", "warning") for r in recommendations):
        return score, "attention"
    return score, "optimal"


_BASELINE_METRIC_RULES: tuple[tuple[str, bool | None], ...] = (
    # (key, higher_is_better; None = neutral context metric)
    ("avg_outdoor_c", None),
    ("heating_el_kwh_per_hdd", False),
    ("el_kwh_per_hdd", False),
    ("heating_cop_24h", True),
    ("dhw_cop_24h", True),
    ("cop_24h", True),
    ("avg_carnot_efficiency_pct", True),
    ("immersion_el_kwh", False),
    ("dhw_el_kwh", None),
    ("cheap_share_pct", True),
    ("cost_per_kwh_th", False),
    ("starts_24h", False),
)


def compute_baseline_comparison(
    baseline: dict[str, Any] | None,
    current: dict[str, Any],
) -> dict[str, Any] | None:
    """Compare current 24h metrics against a frozen baseline snapshot."""
    if not baseline or not isinstance(baseline, dict):
        return None

    metrics_out: dict[str, dict[str, Any]] = {}
    for key, higher_is_better in _BASELINE_METRIC_RULES:
        b_raw = baseline.get(key)
        c_raw = current.get(key)
        b_val = float(b_raw) if isinstance(b_raw, (int, float)) else None
        c_val = float(c_raw) if isinstance(c_raw, (int, float)) else None

        delta: float | None = None
        pct_change: float | None = None
        improved: bool | None = None

        if b_val is not None and c_val is not None:
            delta = round(c_val - b_val, 3)
            if higher_is_better is not None:
                if abs(b_val) > 1e-6:
                    pct_change = round(((c_val - b_val) / abs(b_val)) * 100.0, 1)
                if abs(delta) > 1e-4:
                    improved = (delta > 0) if higher_is_better else (delta < 0)

        metrics_out[key] = {
            "key": key,
            "baseline": round(b_val, 3) if b_val is not None else None,
            "current": round(c_val, 3) if c_val is not None else None,
            "delta": delta,
            "pct_change": pct_change,
            "improved": improved,
            "higher_is_better": higher_is_better,
        }

    # Headline savings %: positive = improvement/savings vs baseline
    headline_savings_pct: float | None = None
    headline_basis: str | None = None
    heat_hdd_m = metrics_out["heating_el_kwh_per_hdd"]
    hdd_m = metrics_out["el_kwh_per_hdd"]
    cost_m = metrics_out["cost_per_kwh_th"]
    cop_m = metrics_out["cop_24h"]

    if heat_hdd_m["baseline"] and heat_hdd_m["baseline"] > 0 and heat_hdd_m["current"] is not None:
        headline_savings_pct = round(
            ((heat_hdd_m["baseline"] - heat_hdd_m["current"]) / heat_hdd_m["baseline"]) * 100.0, 1
        )
        headline_basis = "heating_el_kwh_per_hdd"
    elif hdd_m["baseline"] and hdd_m["baseline"] > 0 and hdd_m["current"] is not None:
        headline_savings_pct = round(
            ((hdd_m["baseline"] - hdd_m["current"]) / hdd_m["baseline"]) * 100.0, 1
        )
        headline_basis = "el_kwh_per_hdd"
    elif cost_m["baseline"] and cost_m["baseline"] > 0 and cost_m["current"] is not None:
        headline_savings_pct = round(
            ((cost_m["baseline"] - cost_m["current"]) / cost_m["baseline"]) * 100.0, 1
        )
        headline_basis = "cost_per_kwh_th"
    elif cop_m["baseline"] and cop_m["baseline"] > 0 and cop_m["current"] is not None:
        headline_savings_pct = round(
            ((cop_m["current"] - cop_m["baseline"]) / cop_m["baseline"]) * 100.0, 1
        )
        headline_basis = "cop_24h"

    b_out = baseline.get("avg_outdoor_c")
    c_out = current.get("avg_outdoor_c")
    outdoor_delta_c: float | None = None
    weather_match: str | None = None
    if isinstance(b_out, (int, float)) and isinstance(c_out, (int, float)):
        outdoor_delta_c = round(float(c_out) - float(b_out), 1)
        abs_diff = abs(outdoor_delta_c)
        if abs_diff <= 2.0:
            weather_match = "close"
        elif abs_diff <= 5.0:
            weather_match = "moderate"
        else:
            weather_match = "divergent"

    return {
        "baseline_id": baseline.get("id"),
        "baseline_name": baseline.get("name"),
        "captured_at": baseline.get("captured_at"),
        "trigger": baseline.get("trigger", "manual"),
        "baseline_sample_hours": baseline.get("sample_hours"),
        "current_sample_hours": current.get("sample_hours"),
        "baseline_outdoor_c": b_out,
        "current_outdoor_c": c_out,
        "baseline_min_outdoor_c": baseline.get("min_outdoor_c"),
        "baseline_max_outdoor_c": baseline.get("max_outdoor_c"),
        "current_min_outdoor_c": current.get("min_outdoor_c"),
        "current_max_outdoor_c": current.get("max_outdoor_c"),
        "outdoor_delta_c": outdoor_delta_c,
        "weather_match": weather_match,
        "headline_savings_pct": headline_savings_pct,
        "headline_basis": headline_basis,
        "metrics": metrics_out,
    }


def to_dict(obj: Any) -> dict[str, Any]:
    """Serialize dataclass safely for sensor attributes."""
    return asdict(obj)
