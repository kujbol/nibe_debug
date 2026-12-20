"""Tests for NIBE thermodynamic, G12w tariff, cycle, and hardware fault analytics."""

from dataclasses import replace
from datetime import datetime

from custom_components.nibe_debug.analytics import (
    CycleSummary,
    EnergyAccumulators,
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
    is_g12w_cheap,
)


def test_g12w_tariff_windows():
    # Wednesday 14:00 -> cheap afternoon window
    assert is_g12w_cheap(datetime(2026, 12, 9, 14, 0)) is True
    # Wednesday 05:30 -> cheap night/morning window
    assert is_g12w_cheap(datetime(2026, 12, 9, 5, 30)) is True
    # Wednesday 10:00 -> peak window
    assert is_g12w_cheap(datetime(2026, 12, 9, 10, 0)) is False
    # Saturday 11:00 -> weekend cheap all day
    assert is_g12w_cheap(datetime(2026, 12, 12, 11, 0)) is True
    # PV surplus overrides peak
    assert classify_g12w_slot(datetime(2026, 12, 9, 11, 0), pv_power_kw=3.2, battery_soc=90.0) == "pv_surplus"


def test_instant_cop_and_energy_integration():
    snap = TelemetrySnapshot(
        bt1_outdoor=2.0,
        bt2_supply=34.0,
        bt3_return=28.5,
        bt12_condenser_out=34.0,
        calc_supply_s1=33.5,
        bf1_flow=18.0,  # 18 L/min * 4.186 * 5.5 / 60 = 6.907 kW_th
        cpr_freq=45.0,
        eb101_current=7.8,  # 230 * 7.8 * 0.96 / 1000 = 1.722 kW + 0.036 pump = ~1.758 kW
        supply_pump_speed=80.0,
        int_add_power=0.0,
        prio="Heat",
        defrosting="No",
    )
    dt_now = datetime(2026, 12, 9, 14, 0)  # Cheap G12w
    metrics = compute_instant_metrics(snap, dt_now, {"grid_voltage": 230.0})

    assert metrics.mode == "space_heating"
    assert metrics.power_source == "eb101_current"
    assert metrics.delta_t == 5.5
    assert 6.8 <= metrics.thermal_kw <= 7.0
    assert 1.7 <= metrics.electrical_kw <= 1.85
    assert 3.7 <= metrics.cop <= 4.2
    assert metrics.carnot_efficiency_pct is not None and metrics.carnot_efficiency_pct > 35.0

    acc = EnergyAccumulators()
    integrate_energy_step(acc, metrics, snap, dt_seconds=900.0, config={"cheap_price_pln": 0.72})
    assert 0.42 <= acc.heating_el_kwh <= 0.47
    assert acc.dhw_el_kwh == 0.0
    assert acc.g12w_cheap_el_kwh == acc.heating_el_kwh
    assert acc.total_cost_pln > 0.30

    # Verify anti-spike gap cap (MAX_INTEGRATION_STEP_HOURS = 0.25h)
    acc2 = EnergyAccumulators()
    integrate_energy_step(acc2, metrics, snap, dt_seconds=7200.0, config={"cheap_price_pln": 0.72})
    assert abs(acc2.heating_el_kwh - acc.heating_el_kwh) < 1e-6


def test_dhw_decay_excludes_shower_spikes_and_detects_slow_bleed():
    # 3h idle segment dropping linearly from 52.0 to 46.0 (2.0 C/h bleed),
    # interrupted by a sudden shower draw (52 -> 42 in 5 min) which should be excluded.
    base_ts = 1_765_000_000
    history = [
        {"ts": base_ts + 0, "bt7": 52.0, "mode": "idle", "add_kw": 0.0},
        {"ts": base_ts + 300, "bt7": 42.0, "mode": "idle", "add_kw": 0.0},  # shower draw >2.2C
        {"ts": base_ts + 1800, "bt7": 41.2, "mode": "idle", "add_kw": 0.0},
        {"ts": base_ts + 3600, "bt7": 40.3, "mode": "idle", "add_kw": 0.0},
        {"ts": base_ts + 5400, "bt7": 39.4, "mode": "idle", "add_kw": 0.0},
        {"ts": base_ts + 7200, "bt7": 38.4, "mode": "idle", "add_kw": 0.0},
    ]
    cycles = evaluate_cycles_and_decay(
        history=history,
        start_events=[base_ts + 100, base_ts + 1000, base_ts + 2000],
        run_durations_min=[18.0, 20.0],
        defrost_events=[base_ts + 500],
        now_ts=base_ts + 7500,
    )
    assert cycles.starts_1h == 2 or cycles.starts_24h == 3
    assert cycles.defrosts_24h == 1
    # Rate from 42.0 -> 38.4 over 1.916h is ~1.88 C/h (well above 1.2 C/h warning threshold)
    assert cycles.dhw_decay_c_per_h is not None and cycles.dhw_decay_c_per_h > 1.5


def test_recommendations_and_hardware_fault_detection():
    snap = TelemetrySnapshot(
        bt1_outdoor=3.0,
        bt2_supply=36.0,
        bt3_return=34.2,  # Delta-T 1.8 C (too low)
        calc_supply_s1=33.0,
        bt14_hot_gas=110.0,  # Critical overheating!
        bf1_flow=5.5,
        supply_pump_speed=90.0,
        cpr_freq=45.0,
        int_add_power=3.0,  # Immersion running at +3 C!
        prio="Heat",
        alarm=282,
    )
    dt_now = datetime(2026, 12, 9, 10, 0)
    metrics = compute_instant_metrics(snap, dt_now)
    cycles = CycleSummary(starts_1h=4, starts_24h=30, avg_run_min_24h=15.0, defrosts_24h=26)

    recs = generate_recommendations(
        snap,
        metrics,
        cycles,
        energy_24h={"peak_share_pct": 60.0, "dhw_el_kwh": 7.5, "dhw_share_pct": 35.0},
        telemetry_info={"total_enabled_entities": 45},
        config={"bivalence_temp": -7.0},
    )
    rec_ids = {r["id"] for r in recs}
    assert "immersion_mild_weather" in rec_ids
    assert "delta_t_too_low" in rec_ids
    assert "compressor_short_cycling" in rec_ids
    assert "g12w_high_peak_share" in rec_ids
    assert "rs485_bus_overload" in rec_ids
    assert "dhw_excessive_daily_kwh" in rec_ids

    faults = detect_hardware_faults(
        snap,
        metrics,
        cycles,
        icing_duration_min=50.0,
        dhw_heating_supply_rise_c=4.2,
    )
    fault_ids = {f["id"] for f in faults}
    assert "alarm_45001_282" in fault_ids
    assert "high_hot_gas_bt14" in fault_ids
    assert "severe_low_flow_bf1" in fault_ids
    assert "leaky_3way_valve_qn10" in fault_ids
    assert "evaporator_icing_defrost" in fault_ids

    score, status = compute_health_score(faults, recs, metrics, telemetry_ready=True)
    assert status == "hardware_alert"
    assert score < 30


def test_baseline_comparison_calculates_weather_normalized_savings():
    baseline = {
        "captured_at": "2026-12-09T08:00:00+01:00",
        "trigger": "manual",
        "sample_hours": 24.0,
        "avg_outdoor_c": 2.0,
        "el_kwh_per_hdd": 1.25,
        "cop_24h": 3.1,
        "avg_carnot_efficiency_pct": 40.0,
        "immersion_el_kwh": 3.0,
        "dhw_el_kwh": 5.5,
        "cheap_share_pct": 45.0,
        "cost_per_kwh_th": 0.32,
        "starts_24h": 20,
    }
    current = {
        "sample_hours": 24.0,
        "avg_outdoor_c": 0.5,
        "el_kwh_per_hdd": 1.0,
        "cop_24h": 3.7,
        "avg_carnot_efficiency_pct": 46.0,
        "immersion_el_kwh": 0.0,
        "dhw_el_kwh": 3.4,
        "cheap_share_pct": 72.0,
        "cost_per_kwh_th": 0.22,
        "starts_24h": 10,
    }
    comp = compute_baseline_comparison(baseline, current)
    assert comp is not None
    assert comp["headline_savings_pct"] == 20.0
    assert comp["metrics"]["el_kwh_per_hdd"]["improved"] is True
    assert comp["metrics"]["cop_24h"]["improved"] is True
    assert comp["metrics"]["immersion_el_kwh"]["delta"] == -3.0
    assert compute_baseline_comparison(None, current) is None


def test_baseline_headline_isolates_space_heating_from_dhw_drift():
    baseline = {
        "id": "curve_4",
        "name": "Curve 4",
        "captured_at": "2026-12-09T08:00:00+01:00",
        "sample_hours": 24.0,
        "avg_outdoor_c": 1.0,
        "heating_el_kwh_per_hdd": 1.0,
        "el_kwh_per_hdd": 1.2,
        "heating_cop_24h": 3.6,
        "dhw_cop_24h": 2.6,
        "cop_24h": 3.4,
        "dhw_el_kwh": 2.5,
    }
    current = {
        "sample_hours": 24.0,
        "avg_outdoor_c": 1.1,
        "heating_el_kwh_per_hdd": 0.85,
        "el_kwh_per_hdd": 1.35,
        "heating_cop_24h": 3.9,
        "dhw_cop_24h": 2.8,
        "cop_24h": 3.4,
        "dhw_el_kwh": 6.0,
    }
    comp = compute_baseline_comparison(baseline, current)
    assert comp is not None
    assert comp["headline_savings_pct"] == 15.0
    assert comp["headline_basis"] == "heating_el_kwh_per_hdd"
    assert comp["metrics"]["dhw_el_kwh"]["improved"] is None
    assert comp["metrics"]["heating_cop_24h"]["improved"] is True
    assert comp["metrics"]["dhw_cop_24h"]["improved"] is True


def test_eb101_cop_fallbacks_and_pv_cost_offset():
    # Case 1: No BF1 flow, EB101 BT12 condenser supply + BT3 return + EB101 charge pump %
    snap_pump = TelemetrySnapshot(
        bt1_outdoor=3.0,
        bt12_condenser_out=32.5,
        bt3_return=27.5,
        calc_supply_s1=32.0,
        eb101_charge_pump_speed=65.0,
        cpr_freq=42.0,
        eb101_current=6.8,
        prio="Heat",
    )
    m_pump = compute_instant_metrics(snap_pump, datetime(2026, 12, 9, 12, 0), {"nominal_flow_l_min": 20.0})
    assert m_pump.thermal_source == "pump_delta_t_estimate"
    assert m_pump.delta_t == 5.0
    assert m_pump.effective_supply == 32.5
    assert m_pump.cop is not None and 2.5 <= m_pump.cop <= 5.5

    # Case 2: No flow and no pump speed -> AMS10 compressor efficiency map
    snap_map = TelemetrySnapshot(
        bt1_outdoor=4.0,
        calc_supply_s1=33.0,
        bt12_condenser_out=33.5,
        cpr_freq=35.0,
        eb101_current=5.5,
        prio="Heat",
    )
    m_map = compute_instant_metrics(snap_map, datetime(2026, 12, 9, 12, 0))
    assert m_map.thermal_source == "ams10_compressor_map"
    assert m_map.cop is not None and m_map.cop >= 3.0

    # PV surplus waives grid net cost while tracking gross cost
    acc = EnergyAccumulators()
    snap_pv = TelemetrySnapshot(
        bt1_outdoor=6.0,
        bt12_condenser_out=31.0,
        bt3_return=26.5,
        cpr_freq=30.0,
        eb101_current=5.0,
        eb101_charge_pump_speed=60.0,
        pv_power_kw=3.5,
        battery_soc=85.0,
        prio="Heat",
    )
    m_pv = compute_instant_metrics(snap_pv, datetime(2026, 12, 9, 11, 0))
    integrate_energy_step(acc, m_pv, snap_pv, dt_seconds=900.0, config={"peak_price_pln": 1.25})
    assert acc.total_cost_pln == 0.0
    assert acc.gross_cost_pln > 0.25


def test_night_setback_recommendation():
    tz = datetime.now().astimezone().tzinfo
    history = []
    # 5 overnight points in cheap G12w window with night setback active (calc_s1 <= 17.5, idle)
    for hour in (1, 2, 3, 4, 5):
        ts = datetime(2026, 12, 9, hour, 30, tzinfo=tz).timestamp()
        history.append({"ts": ts, "mode": "idle", "calc_s1": 15.0, "dm": -20})
    # 4 morning peak points struggling to recover (dm <= -180, space_heating)
    for idx, hour in enumerate((7, 8, 9, 10)):
        ts = datetime(2026, 12, 9, hour, 15 + idx, tzinfo=tz).timestamp()
        history.append({"ts": ts, "mode": "space_heating", "calc_s1": 34.0, "dm": -260})

    snap = TelemetrySnapshot(bt1_outdoor=2.0, bt2_supply=34.0, bt3_return=29.0, cpr_freq=50.0, prio="Heat")
    metrics = compute_instant_metrics(snap, datetime(2026, 12, 9, 10, 0, tzinfo=tz))
    cycles = CycleSummary(starts_1h=1, starts_24h=8, avg_run_min_24h=45.0, defrosts_24h=1)
    recs = generate_recommendations(
        snap,
        metrics,
        cycles,
        energy_24h={"peak_share_pct": 30.0, "sample_hours": 24.0},
        telemetry_info={"total_enabled_entities": 20},
        config={"bivalence_temp": -7.0},
        history=history,
        tz=tz,
    )
    assert "night_setback_in_cheap_tariff" in {r["id"] for r in recs}


def test_cop_window_excludes_steps_without_thermal_data():
    snap = TelemetrySnapshot(
        bt1_outdoor=2.0,
        bt2_supply=34.0,
        bt3_return=28.5,
        bt12_condenser_out=34.0,
        calc_supply_s1=33.5,
        bf1_flow=18.0,
        cpr_freq=45.0,
        eb101_current=7.8,
        supply_pump_speed=80.0,
        int_add_power=0.0,
        prio="Heat",
        defrosting="No",
    )
    dt_now = datetime(2026, 12, 9, 14, 0)
    metrics = compute_instant_metrics(snap, dt_now, {"grid_voltage": 230.0})
    invalid_metrics = replace(metrics, thermal_kw=0.0)

    acc = EnergyAccumulators()
    integrate_energy_step(acc, metrics, snap, dt_seconds=900.0)
    integrate_energy_step(acc, invalid_metrics, snap, dt_seconds=900.0)

    assert acc.heating_el_kwh > acc.cop_heating_el_kwh
    assert abs(acc.heating_el_kwh - 2.0 * acc.cop_heating_el_kwh) < 1e-6
    assert acc.cop_valid_hours == 0.25
    assert abs((acc.cop_heating_th_kwh / acc.cop_heating_el_kwh) - metrics.cop) < 0.1


def test_battery_aware_g12w_cost_model():
    # 1. Peak hour running off winter grid-charged battery (grid_import_kw = 0, pv = 0)
    snap_bat = TelemetrySnapshot(
        bt1_outdoor=0.0,
        bt12_condenser_out=33.0,
        bt3_return=28.0,
        cpr_freq=40.0,
        eb101_current=7.0,
        eb101_charge_pump_speed=65.0,
        pv_power_kw=0.0,
        grid_import_kw=0.0,
        battery_soc=65.0,
        prio="Heat",
    )
    peak_dt = datetime(2026, 12, 10, 10, 0)  # Peak G12w
    cfg = {"cheap_price_pln": 0.72, "peak_price_pln": 1.25}
    metrics = compute_instant_metrics(snap_bat, peak_dt, cfg)
    acc = EnergyAccumulators()
    integrate_energy_step(acc, metrics, snap_bat, dt_seconds=900.0, config=cfg, prev_battery_soc=66.0)

    el_kwh = metrics.electrical_kw * 0.25
    assert abs(acc.battery_covered_el_kwh - el_kwh) < 1e-6
    assert acc.pv_covered_el_kwh == 0.0
    assert abs(acc.total_cost_pln - el_kwh * (0.72 / 0.90)) < 1e-3
    assert abs(acc.gross_cost_pln - el_kwh * 1.25) < 1e-3
    assert 0.0 < acc.total_cost_pln < acc.gross_cost_pln

    # 2. Sunny PV charging pulls blended battery price below cheap_price / 0.90
    snap_pv_charge = TelemetrySnapshot(
        bt1_outdoor=4.0,
        bt12_condenser_out=31.0,
        bt3_return=27.0,
        cpr_freq=30.0,
        eb101_current=5.0,
        eb101_charge_pump_speed=60.0,
        pv_power_kw=4.0,
        grid_import_kw=0.0,
        battery_soc=60.0,
        prio="Heat",
    )
    m_pv = compute_instant_metrics(snap_pv_charge, datetime(2026, 12, 10, 11, 0), cfg)
    integrate_energy_step(acc, m_pv, snap_pv_charge, dt_seconds=900.0, config=cfg, prev_battery_soc=40.0)
    assert acc.battery_avg_price_pln is not None
    assert acc.battery_avg_price_pln < (0.72 / 0.90)

    # 3. Night grid charging pulls blended battery price back up toward cheap_price / 0.90
    pv_blended_price = acc.battery_avg_price_pln
    snap_night_charge = TelemetrySnapshot(
        bt1_outdoor=-1.0,
        bt12_condenser_out=33.0,
        bt3_return=28.0,
        cpr_freq=40.0,
        eb101_current=7.0,
        eb101_charge_pump_speed=65.0,
        pv_power_kw=0.0,
        grid_import_kw=3.0,
        battery_soc=60.0,
        prio="Heat",
    )
    m_night = compute_instant_metrics(snap_night_charge, datetime(2026, 12, 10, 2, 0), cfg)
    integrate_energy_step(acc, m_night, snap_night_charge, dt_seconds=900.0, config=cfg, prev_battery_soc=40.0)
    assert acc.battery_avg_price_pln > pv_blended_price


def test_alarm_183_treated_as_defrost_not_hardware_fault():
    snap = TelemetrySnapshot(
        bt1_outdoor=-1.5,
        bt12_condenser_out=29.0,
        bt3_return=26.0,
        cpr_freq=55.0,
        alarm=183,
        prio="Heat",
    )
    metrics = compute_instant_metrics(snap, datetime(2026, 12, 10, 12, 45))
    assert metrics.mode == "defrost"
    alerts = detect_hardware_faults(snap, metrics, CycleSummary())
    assert alerts == []


def test_baseline_outdoor_temp_row_and_weather_match():
    base = {"id": "s1", "name": "Day 1", "avg_outdoor_c": -0.5, "min_outdoor_c": -3.0, "max_outdoor_c": 2.0, "cop_24h": 3.5}
    close_cur = {"avg_outdoor_c": 0.5, "min_outdoor_c": -2.0, "max_outdoor_c": 3.0, "cop_24h": 3.8}
    mod_cur = {"avg_outdoor_c": -4.0, "cop_24h": 3.2}
    div_cur = {"avg_outdoor_c": -8.0, "cop_24h": 2.9}

    comp_close = compute_baseline_comparison(base, close_cur)
    assert comp_close["weather_match"] == "close"
    assert comp_close["outdoor_delta_c"] == 1.0
    out_m = comp_close["metrics"]["avg_outdoor_c"]
    assert out_m["delta"] == 1.0
    assert out_m["improved"] is None
    assert out_m["pct_change"] is None
    assert list(comp_close["metrics"].keys())[0] == "avg_outdoor_c"

    assert compute_baseline_comparison(base, mod_cur)["weather_match"] == "moderate"
    assert compute_baseline_comparison(base, div_cur)["weather_match"] == "divergent"


def test_anode_status_classification_and_fault_alert():
    # No reg 40074 and no Alarm 166 -> transparent no_telemetry
    info_none = classify_anode_status(None, 0)
    assert info_none["status"] == "no_telemetry"
    assert info_none["alarm_166_active"] is False

    # Text OK
    assert classify_anode_status("OK", 0)["status"] == "ok"

    # Numeric raw value -> reported transparently without guessing 0/1 polarity
    info_num = classify_anode_status("1", 0)
    assert info_num["status"] == "reported"
    assert info_num["raw_value"] == "1"

    # Explicit fault text on 40074 triggers hardware fault alert
    snap_fault = TelemetrySnapshot(anode_status="ALARM", alarm=0)
    m = compute_instant_metrics(snap_fault, datetime(2026, 12, 20, 12, 0))
    alerts_fault = detect_hardware_faults(snap_fault, m, CycleSummary())
    assert any(a["id"] == "anode_aa8_fault" and a["register"] == 40074 for a in alerts_fault)

    # Alarm 166 triggers fault classification and uses alarm_45001_166 (no duplicate alert)
    snap_166 = TelemetrySnapshot(anode_status=None, alarm=166)
    assert classify_anode_status(None, 166)["alarm_166_active"] is True
    alerts_166 = detect_hardware_faults(snap_166, m, CycleSummary())
    ids_166 = [a["id"] for a in alerts_166]
    assert "alarm_45001_166" in ids_166
    assert "anode_aa8_fault" not in ids_166
