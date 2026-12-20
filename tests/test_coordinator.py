"""Integration tests for NibeDebugCoordinator, platforms, services, and optimizer."""

from unittest.mock import AsyncMock

from homeassistant.components.logbook import LOGBOOK_ENTRY_MESSAGE, LOGBOOK_ENTRY_NAME
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.nibe_debug.const import (
    CONF_AUTO_ENABLE_ENTITIES,
    CONF_BIVALENCE_TEMP,
    CONF_NAME,
    DOMAIN,
    EVENT_PROBLEM,
)
from custom_components.nibe_debug.logbook import async_describe_events


async def test_full_setup_entities_and_opt_in_optimizer(hass):
    # Create mock NIBE Heat Pump entry & entities
    nibe_entry = MockConfigEntry(domain="nibe_heatpump", title="VVM320", data={})
    nibe_entry.add_to_hass(hass)

    reg = er.async_get(hass)
    s_bt1 = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-40004", config_entry=nibe_entry)
    s_bt2 = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-40008", config_entry=nibe_entry)
    s_bt3 = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-40012", config_entry=nibe_entry)
    s_bf1 = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-40072", config_entry=nibe_entry)
    s_hz = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-44701", config_entry=nibe_entry)
    s_cur = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-44866", config_entry=nibe_entry)
    s_prio = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-43086", config_entry=nibe_entry)
    n_max_add = reg.async_get_or_create(
        "number",
        "nibe_heatpump",
        f"{nibe_entry.entry_id}-47212",
        config_entry=nibe_entry,
        disabled_by=er.RegistryEntryDisabler.INTEGRATION,
    )
    n_offset = reg.async_get_or_create("number", "nibe_heatpump", f"{nibe_entry.entry_id}-47011", config_entry=nibe_entry)
    sel_hw = reg.async_get_or_create("select", "nibe_heatpump", f"{nibe_entry.entry_id}-47041", config_entry=nibe_entry)

    hass.states.async_set(s_bt1.entity_id, "2.5")
    hass.states.async_set(s_bt2.entity_id, "33.5")
    hass.states.async_set(s_bt3.entity_id, "28.0")
    hass.states.async_set(s_bf1.entity_id, "17.5")
    hass.states.async_set(s_hz.entity_id, "40.0")
    hass.states.async_set(s_cur.entity_id, "7.0")
    hass.states.async_set(s_prio.entity_id, "Heat")
    hass.states.async_set(n_max_add.entity_id, "6.0")
    hass.states.async_set(n_offset.entity_id, "2.0")
    hass.states.async_set(sel_hw.entity_id, "Luxury", {"options": ["Economy", "Normal", "Luxury"]})

    entry = MockConfigEntry(
        domain=DOMAIN,
        title="NIBE Debug",
        data={
            CONF_NAME: "NIBE Debug",
            CONF_BIVALENCE_TEMP: -7.0,
            CONF_AUTO_ENABLE_ENTITIES: True,
        },
    )
    entry.add_to_hass(hass)

    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    # Verify auto-enable activated disabled register 47212
    assert er.async_get(hass).async_get(n_max_add.entity_id).disabled_by is None

    # Verify diagnostic summary & COP sensors exist and computed live COP
    summary = hass.states.get("sensor.nibe_debug_diagnostic_summary")
    assert summary is not None
    assert summary.state in ("optimal", "attention")
    assert summary.attributes["live"]["delta_t"] == 5.5
    assert summary.attributes["live"]["cop"] > 3.5

    cop_sensor = hass.states.get("sensor.nibe_debug_instant_cop")
    assert cop_sensor is not None and float(cop_sensor.state) > 3.5

    # Verify Smart Optimizer defaults OFF (read-only safety)
    opt_switch = hass.states.get("switch.nibe_debug_smart_optimizer")
    assert opt_switch.state == "off"

    # Seed some 24h energy so auto-baseline trigger captures Day-1 snapshot when optimizer turns ON
    coordinator = hass.data[DOMAIN][entry.entry_id]
    coordinator.accumulators.heating_el_kwh = 4.0
    coordinator.accumulators.dhw_el_kwh = 1.0
    coordinator.accumulators.heating_th_kwh = 15.0
    coordinator.accumulators.dhw_th_kwh = 3.0
    coordinator.accumulators.cop_heating_el_kwh = 4.0
    coordinator.accumulators.cop_dhw_el_kwh = 1.0
    coordinator.accumulators.cop_heating_th_kwh = 15.0
    coordinator.accumulators.cop_dhw_th_kwh = 3.0
    coordinator.accumulators.hdd_accumulated = 5.0
    await coordinator._async_evaluate_and_publish(run_optimizer=False)

    summary = hass.states.get("sensor.nibe_debug_diagnostic_summary")
    assert summary.attributes["extra_metrics"]["heating_share_pct"] == 80.0
    assert summary.attributes["extra_metrics"]["dhw_share_pct"] == 20.0
    assert summary.attributes["energy_24h"]["cop_24h"] == 3.6
    assert summary.attributes["calibration"]["power_source"] == "eb101_current"
    assert summary.attributes["dhw_boost"]["entity_id"] == sel_hw.entity_id
    assert summary.attributes["dhw_boost"]["kind"] == "select"
    assert summary.attributes["dhw_boost"]["active"] is True

    # Register mock number/select service handlers and toggle smart_optimizer ON
    number_calls = []
    select_calls = []

    async def _mock_number(call):
        number_calls.append(dict(call.data))

    async def _mock_select(call):
        select_calls.append(dict(call.data))

    hass.services.async_register("number", "set_value", _mock_number)
    hass.services.async_register("select", "select_option", _mock_select)

    await hass.services.async_call(
        "switch",
        "turn_on",
        {"entity_id": "switch.nibe_debug_smart_optimizer"},
        blocking=True,
    )
    await hass.async_block_till_done()

    # Auto-baseline captured when Smart Optimizer turned ON
    assert coordinator.baseline_snapshot is not None
    assert coordinator.baseline_snapshot["trigger"] == "auto_optimizer_on"
    savings_sensor = hass.states.get("sensor.nibe_debug_baseline_energy_change")
    assert savings_sensor is not None
    assert float(savings_sensor.state) == 0.0

    # Manual baseline button & clear_baseline service
    await hass.services.async_call(
        "button",
        "press",
        {"entity_id": "button.nibe_debug_save_baseline_snapshot"},
        blocking=True,
    )
    await hass.async_block_till_done()
    assert coordinator.baseline_snapshot["trigger"] == "manual"

    await hass.services.async_call(DOMAIN, "clear_baseline", {}, blocking=True)
    await hass.async_block_till_done()
    assert coordinator.baseline_snapshot is None

    # At +2.5 C (> -7.0 C bivalence), immersion guard writes 0.0 to 47212!
    assert any(c["entity_id"] == n_max_add.entity_id and c["value"] == 0.0 for c in number_calls)
    assert len(select_calls) >= 1

    # Clean unload
    assert await hass.config_entries.async_unload(entry.entry_id)


async def test_problem_events_logbook_and_active_problems_sensor(hass):
    nibe_entry = MockConfigEntry(domain="nibe_heatpump", title="VVM320", data={})
    nibe_entry.add_to_hass(hass)

    reg = er.async_get(hass)
    s_bt1 = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-40004", config_entry=nibe_entry)
    s_bt12 = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-44058", config_entry=nibe_entry)
    s_bt3 = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-44055", config_entry=nibe_entry)
    s_bt14 = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-44059", config_entry=nibe_entry)
    s_hz = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-44701", config_entry=nibe_entry)
    s_prio = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-43086", config_entry=nibe_entry)

    hass.states.async_set(s_bt1.entity_id, "2.0")
    hass.states.async_set(s_bt12.entity_id, "33.0")
    hass.states.async_set(s_bt3.entity_id, "28.0")
    hass.states.async_set(s_bt14.entity_id, "70.0")
    hass.states.async_set(s_hz.entity_id, "40.0")
    hass.states.async_set(s_prio.entity_id, "Heat")

    captured_events = []
    unsub = hass.bus.async_listen(EVENT_PROBLEM, lambda ev: captured_events.append(ev))

    entry = MockConfigEntry(
        domain=DOMAIN,
        title="NIBE BA-SVM 10-200",
        data={CONF_NAME: "NIBE Debug", CONF_AUTO_ENABLE_ENTITIES: False},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    coordinator = hass.data[DOMAIN][entry.entry_id]
    active_prob = hass.states.get("sensor.nibe_debug_active_problems")
    assert active_prob is not None
    assert active_prob.state == "None"

    # Trigger transient BT14 hot-gas hardware alert, then resolve it
    hass.states.async_set(s_bt14.entity_id, "109.0")
    await coordinator._async_evaluate_and_publish(run_optimizer=False)
    await hass.async_block_till_done()

    active_prob = hass.states.get("sensor.nibe_debug_active_problems")
    assert active_prob is not None
    assert "BT14" in active_prob.state
    assert len(active_prob.state) <= 250
    assert active_prob.attributes["hardware_alert_count"] == 1

    hass.states.async_set(s_bt14.entity_id, "70.0")
    await coordinator._async_evaluate_and_publish(run_optimizer=False)
    await hass.async_block_till_done()
    unsub()

    actions = [ev.data.get("action") for ev in captured_events if ev.data.get("id") == "high_hot_gas_bt14"]
    assert actions == ["detected", "resolved"]

    hw_bin = hass.states.get("binary_sensor.nibe_debug_hardware_problem")
    assert hw_bin is not None
    assert hw_bin.state == "off"
    assert hw_bin.attributes["last_alert"] is not None
    assert hw_bin.attributes["last_alert"]["id"] == "high_hot_gas_bt14"
    assert hw_bin.attributes["last_alert"]["resolved_at"] is not None
    assert len(hw_bin.attributes["recent_hardware_history"]) == 1

    # Verify HA Logbook formatter describes detected & resolved events cleanly
    handlers = {}
    async_describe_events(hass, lambda domain, event_type, fn: handlers.__setitem__((domain, event_type), fn))
    fmt = handlers[(DOMAIN, EVENT_PROBLEM)]
    detected_msg = fmt(captured_events[0])
    resolved_msg = fmt(captured_events[-1])
    assert detected_msg[LOGBOOK_ENTRY_NAME] == "NIBE Debug"
    assert "BT14" in detected_msg[LOGBOOK_ENTRY_MESSAGE]
    assert "105" in detected_msg[LOGBOOK_ENTRY_MESSAGE]
    assert "Resolved:" in resolved_msg[LOGBOOK_ENTRY_MESSAGE]

    assert await hass.config_entries.async_unload(entry.entry_id)


async def test_defrost_does_not_inflate_starts_and_thermal_sensors(hass):
    nibe_entry = MockConfigEntry(domain="nibe_heatpump", title="VVM320", data={})
    nibe_entry.add_to_hass(hass)

    reg = er.async_get(hass)
    s_bt1 = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-40004", config_entry=nibe_entry)
    s_bt12 = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-44058", config_entry=nibe_entry)
    s_bt3 = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-44055", config_entry=nibe_entry)
    s_pump = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-44396", config_entry=nibe_entry)
    s_hz = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-44701", config_entry=nibe_entry)
    s_cur = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-44866", config_entry=nibe_entry)
    s_prio = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-43086", config_entry=nibe_entry)
    s_def = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-44703", config_entry=nibe_entry)

    hass.states.async_set(s_bt1.entity_id, "1.0")
    hass.states.async_set(s_bt12.entity_id, "33.0")
    hass.states.async_set(s_bt3.entity_id, "28.0")
    hass.states.async_set(s_pump.entity_id, "70.0")
    hass.states.async_set(s_hz.entity_id, "45.0")
    hass.states.async_set(s_cur.entity_id, "7.5")
    hass.states.async_set(s_prio.entity_id, "Heat")
    hass.states.async_set(s_def.entity_id, "No")

    entry = MockConfigEntry(
        domain=DOMAIN,
        title="NIBE BA-SVM 10-200",
        data={CONF_NAME: "NIBE Debug", CONF_AUTO_ENABLE_ENTITIES: False},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    coordinator = hass.data[DOMAIN][entry.entry_id]

    # Verify new thermal output sensors exist immediately after setup
    heat_th_state = hass.states.get("sensor.nibe_debug_heating_thermal_heat_produced")
    dhw_th_state = hass.states.get("sensor.nibe_debug_hot_water_thermal_heat_produced")
    assert heat_th_state is not None
    assert dhw_th_state is not None

    # First steady space-heating refresh (dt > 0) records 1 compressor start
    coordinator._last_tick_ts = (coordinator._last_tick_ts or 0.0) - 30.0
    await coordinator._async_evaluate_and_publish(run_optimizer=False)
    starts_before = len(coordinator.start_events)
    assert starts_before == 1

    # Enter defrost then return to heating -> continuous run, zero new compressor start events!
    hass.states.async_set(s_def.entity_id, "Yes")
    hass.states.async_set(s_hz.entity_id, "60.0")
    coordinator._last_tick_ts = (coordinator._last_tick_ts or 0.0) - 30.0
    await coordinator._async_evaluate_and_publish(run_optimizer=False)
    hass.states.async_set(s_def.entity_id, "No")
    hass.states.async_set(s_hz.entity_id, "42.0")
    coordinator._last_tick_ts = (coordinator._last_tick_ts or 0.0) - 30.0
    await coordinator._async_evaluate_and_publish(run_optimizer=False)

    summary_state = hass.states.get("sensor.nibe_debug_diagnostic_summary")
    assert summary_state is not None
    assert "smart_optimizer" in summary_state.attributes["companion_entities"]
    tile_entities = summary_state.attributes["tile_entities"]
    assert tile_entities["heating"] == s_bt12.entity_id
    assert tile_entities["cop_24h"] == "sensor.nibe_debug_24h_cop"
    assert tile_entities["cost_24h"] == "sensor.nibe_debug_24h_estimated_cost"
    cost_state = hass.states.get("sensor.nibe_debug_24h_estimated_cost")
    assert cost_state is not None

    assert len(coordinator.start_events) == starts_before
    assert len(coordinator.defrost_events) == 1

    # Verify premature <2h null baseline auto-heals on restore
    coordinator._restore_state(
        {
            "baseline_snapshot": {
                "captured_at": "2026-12-09T09:00:00+01:00",
                "trigger": "manual",
                "sample_hours": 0.5,
                "cop_24h": None,
                "el_kwh_per_hdd": None,
            }
        }
    )
    assert coordinator.baseline_snapshot is None

    assert await hass.config_entries.async_unload(entry.entry_id)


async def test_problem_events_logbook_and_active_problems_sensor(hass):
    nibe_entry = MockConfigEntry(domain="nibe_heatpump", title="VVM320", data={})
    nibe_entry.add_to_hass(hass)

    reg = er.async_get(hass)
    s_bt1 = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-40004", config_entry=nibe_entry)
    s_bt12 = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-44058", config_entry=nibe_entry)
    s_bt3 = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-44055", config_entry=nibe_entry)
    s_bt14 = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-44059", config_entry=nibe_entry)
    s_hz = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-44701", config_entry=nibe_entry)
    s_prio = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-43086", config_entry=nibe_entry)

    hass.states.async_set(s_bt1.entity_id, "2.0")
    hass.states.async_set(s_bt12.entity_id, "33.0")
    hass.states.async_set(s_bt3.entity_id, "28.0")
    hass.states.async_set(s_bt14.entity_id, "70.0")
    hass.states.async_set(s_hz.entity_id, "40.0")
    hass.states.async_set(s_prio.entity_id, "Heat")

    captured_events = []
    unsub = hass.bus.async_listen(EVENT_PROBLEM, lambda ev: captured_events.append(ev))

    entry = MockConfigEntry(
        domain=DOMAIN,
        title="NIBE BA-SVM 10-200",
        data={CONF_NAME: "NIBE Debug", CONF_AUTO_ENABLE_ENTITIES: False},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    coordinator = hass.data[DOMAIN][entry.entry_id]
    active_prob = hass.states.get("sensor.nibe_debug_active_problems")
    assert active_prob is not None
    assert active_prob.state == "None"

    # Trigger transient BT14 hot-gas hardware alert, then resolve it
    hass.states.async_set(s_bt14.entity_id, "109.0")
    await coordinator._async_evaluate_and_publish(run_optimizer=False)
    await hass.async_block_till_done()

    active_prob = hass.states.get("sensor.nibe_debug_active_problems")
    assert active_prob is not None
    assert "BT14" in active_prob.state
    assert len(active_prob.state) <= 250
    assert active_prob.attributes["hardware_alert_count"] == 1

    hass.states.async_set(s_bt14.entity_id, "70.0")
    await coordinator._async_evaluate_and_publish(run_optimizer=False)
    await hass.async_block_till_done()
    unsub()

    actions = [ev.data.get("action") for ev in captured_events if ev.data.get("id") == "high_hot_gas_bt14"]
    assert actions == ["detected", "resolved"]

    hw_bin = hass.states.get("binary_sensor.nibe_debug_hardware_problem")
    assert hw_bin is not None
    assert hw_bin.state == "off"
    assert hw_bin.attributes["last_alert"] is not None
    assert hw_bin.attributes["last_alert"]["id"] == "high_hot_gas_bt14"
    assert hw_bin.attributes["last_alert"]["resolved_at"] is not None
    assert len(hw_bin.attributes["recent_hardware_history"]) == 1

    # Verify HA Logbook formatter describes detected & resolved events cleanly
    handlers = {}
    async_describe_events(hass, lambda domain, event_type, fn: handlers.__setitem__((domain, event_type), fn))
    fmt = handlers[(DOMAIN, EVENT_PROBLEM)]
    detected_msg = fmt(captured_events[0])
    resolved_msg = fmt(captured_events[-1])
    assert detected_msg[LOGBOOK_ENTRY_NAME] == "NIBE Debug"
    assert "BT14" in detected_msg[LOGBOOK_ENTRY_MESSAGE]
    assert "105" in detected_msg[LOGBOOK_ENTRY_MESSAGE]
    assert "Resolved:" in resolved_msg[LOGBOOK_ENTRY_MESSAGE]

    assert await hass.config_entries.async_unload(entry.entry_id)


async def test_named_baselines_and_starts_24h_consistency(hass):
    nibe_entry = MockConfigEntry(domain="nibe_heatpump", title="VVM320", data={})
    nibe_entry.add_to_hass(hass)

    reg = er.async_get(hass)
    s_bt1 = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-40004", config_entry=nibe_entry)
    s_bt12 = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-44058", config_entry=nibe_entry)
    s_bt3 = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-44055", config_entry=nibe_entry)
    s_starts = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-44069", config_entry=nibe_entry)
    s_hz = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-44701", config_entry=nibe_entry)
    s_prio = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-43086", config_entry=nibe_entry)

    hass.states.async_set(s_bt1.entity_id, "-1.0")
    hass.states.async_set(s_bt12.entity_id, "33.0")
    hass.states.async_set(s_bt3.entity_id, "28.0")
    hass.states.async_set(s_starts.entity_id, "29100")
    hass.states.async_set(s_hz.entity_id, "40.0")
    hass.states.async_set(s_prio.entity_id, "Heat")

    entry = MockConfigEntry(
        domain=DOMAIN,
        title="NIBE BA-SVM 10-200",
        data={CONF_NAME: "NIBE Debug", CONF_AUTO_ENABLE_ENTITIES: False},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    coordinator = hass.data[DOMAIN][entry.entry_id]
    # Simulate 24h hardware counter delta (+12 starts) while software start_events is empty
    coordinator.energy_snapshots_24h[0]["cpr_starts"] = 29088
    coordinator.start_events = []
    await coordinator._async_evaluate_and_publish(run_optimizer=False)

    # Save named Baseline 1 -> starts_24h MUST match hardware starts (12) so delta == 0
    await hass.services.async_call(DOMAIN, "save_baseline", {"name": "Day 1 Stock"}, blocking=True)
    await hass.async_block_till_done()

    summary = hass.states.get("sensor.nibe_debug_diagnostic_summary")
    comp = summary.attributes["baseline_comparison"]
    assert comp["baseline_name"] == "Day 1 Stock"
    assert comp["metrics"]["starts_24h"]["baseline"] == 12.0
    assert comp["metrics"]["starts_24h"]["current"] == 12.0
    assert comp["metrics"]["starts_24h"]["delta"] == 0.0

    # Save a second named snapshot, switch back to first, then delete second
    await hass.services.async_call(DOMAIN, "save_baseline", {"name": "Curve 3"}, blocking=True)
    await hass.async_block_till_done()
    assert len(coordinator.saved_baselines) == 2
    first_id = coordinator.saved_baselines[0]["id"]
    second_id = coordinator.saved_baselines[1]["id"]

    await hass.services.async_call(DOMAIN, "select_baseline", {"baseline_id": first_id}, blocking=True)
    await hass.async_block_till_done()
    assert coordinator.selected_baseline_id == first_id

    await hass.services.async_call(DOMAIN, "delete_baseline", {"baseline_id": second_id}, blocking=True)
    await hass.async_block_till_done()
    assert len(coordinator.saved_baselines) == 1
    assert coordinator.saved_baselines[0]["id"] == first_id

    assert await hass.config_entries.async_unload(entry.entry_id)


async def test_dhw_boost_and_blocker_diagnostics(hass):
    nibe_entry = MockConfigEntry(domain="nibe_heatpump", title="VVM320", data={})
    nibe_entry.add_to_hass(hass)

    reg = er.async_get(hass)
    s_bt7 = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-40013", config_entry=nibe_entry)
    s_bt6 = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-40014", config_entry=nibe_entry)
    s_anode = reg.async_get_or_create("sensor", "nibe_heatpump", f"{nibe_entry.entry_id}-40074", config_entry=nibe_entry)
    n_add = reg.async_get_or_create("number", "nibe_heatpump", f"{nibe_entry.entry_id}-47212", config_entry=nibe_entry)
    sel_comf = reg.async_get_or_create("select", "nibe_heatpump", f"{nibe_entry.entry_id}-47041", config_entry=nibe_entry)
    wh = reg.async_get_or_create("water_heater", "nibe_heatpump", f"{nibe_entry.entry_id}-hot_water", config_entry=nibe_entry)

    hass.states.async_set(s_bt7.entity_id, "43.7")
    hass.states.async_set(s_bt6.entity_id, "43.5")
    hass.states.async_set(s_anode.entity_id, "OK")
    hass.states.async_set(n_add.entity_id, "0.0")
    hass.states.async_set(
        sel_comf.entity_id,
        "NORMAL",
        {"options": ["ECONOMY", "NORMAL", "LUXURY", "SMART CONTROL"]},
    )
    hass.states.async_set(
        wh.entity_id,
        "heat_pump",
        {
            "operation_list": ["high_demand", "heat_pump"],
            "target_temp_low": 39.0,
            "target_temp_high": 43.0,
            "current_temperature": 43.7,
        },
    )

    entry = MockConfigEntry(
        domain=DOMAIN,
        title="NIBE BA-SVM 10-200",
        data={CONF_NAME: "NIBE Debug", CONF_AUTO_ENABLE_ENTITIES: False},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    summary = hass.states.get("sensor.nibe_debug_diagnostic_summary")
    assert summary is not None
    dhw = summary.attributes["dhw_boost"]
    assert dhw["entity_id"] == wh.entity_id
    assert dhw["target_temp_low"] == 39.0
    assert dhw["target_temp_high"] == 43.0
    assert dhw["comfort_select_entity_id"] == sel_comf.entity_id
    assert dhw["bt7_entity_id"] == s_bt7.entity_id
    assert dhw["bt6_entity_id"] == s_bt6.entity_id

    by_id = {b["id"]: b for b in dhw["blockers"]}
    assert by_id["temp_window"]["status"] == "warning"
    assert by_id["immersion_limit"]["status"] == "warning"
    assert by_id["optimizer_rule"]["status"] == "ok"
    assert by_id["alarms"]["status"] == "ok"

    anode_state = hass.states.get("sensor.nibe_debug_titanium_anode_aa8")
    assert anode_state is not None
    assert anode_state.state == "ok"
    assert anode_state.attributes["raw_value"] == "OK"
    assert anode_state.attributes["source_entity_id"] == s_anode.entity_id

    assert await hass.config_entries.async_unload(entry.entry_id)
