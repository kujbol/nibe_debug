"""Tests for NIBE Entity Registry discovery, enabling, and USB LOG.SET generation."""

import pytest
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.nibe_debug.const import LOG_SET_REGISTERS, TIER2_REGISTERS
from custom_components.nibe_debug.registers import (
    async_enable_recommended_entities,
    discover_nibe_entities,
    generate_log_set_content,
    register_slot_cost,
)


def test_log_set_format_and_20_slot_limit():
    content = generate_log_set_content(model_id=9350, date_str="20261208")
    assert "\r\n" in content
    lines = content.strip().split("\r\n")
    assert lines[0] == "[NIBL;20261208;9350]"
    assert lines[1].startswith("Divisors\t\t")
    assert lines[2].startswith("Date\tTime\t")
    # 3 header lines + 20 registers
    assert len(lines) == 3 + len(LOG_SET_REGISTERS)
    assert lines[3] == "40004"
    assert sum(register_slot_cost(r) for r in LOG_SET_REGISTERS) == 20


def test_log_set_rejects_over_20_slots():
    # Mixing 32-bit registers (>20 slots total) must raise ValueError
    with pytest.raises(ValueError, match="20-slot limit"):
        generate_log_set_content(registers=LOG_SET_REGISTERS + TIER2_REGISTERS[:1])


async def test_discover_and_enable_recommended_nibe_entities(hass):
    nibe_entry = MockConfigEntry(domain="nibe_heatpump", title="VVM320", data={})
    nibe_entry.add_to_hass(hass)

    reg = er.async_get(hass)
    # Register 40004 disabled by integration, 44058 enabled (EB101 BT12), 47212 disabled number,
    # and dead EB100 40008 enabled with "unknown" state (should be auto-disabled).
    e1 = reg.async_get_or_create(
        "sensor",
        "nibe_heatpump",
        f"{nibe_entry.entry_id}-40004",
        config_entry=nibe_entry,
        disabled_by=er.RegistryEntryDisabler.INTEGRATION,
    )
    e2 = reg.async_get_or_create(
        "sensor",
        "nibe_heatpump",
        f"{nibe_entry.entry_id}-44058",
        config_entry=nibe_entry,
    )
    e3 = reg.async_get_or_create(
        "number",
        "nibe_heatpump",
        f"{nibe_entry.entry_id}-47212",
        config_entry=nibe_entry,
        disabled_by=er.RegistryEntryDisabler.INTEGRATION,
    )
    e_dead = reg.async_get_or_create(
        "sensor",
        "nibe_heatpump",
        f"{nibe_entry.entry_id}-40008",
        config_entry=nibe_entry,
    )
    hass.states.async_set(e_dead.entity_id, "unknown")

    disc = discover_nibe_entities(hass, nibe_entry_id=nibe_entry.entry_id)
    assert disc.total_nibe_entities == 4
    assert disc.total_enabled_entities == 2
    assert disc.log_set_enabled == 1
    assert disc.by_register[40004].disabled is True
    assert disc.by_register[44058].disabled is False
    assert disc.by_register[47212].domain == "number"

    res = await async_enable_recommended_entities(hass, nibe_entry_id=nibe_entry.entry_id)
    assert res["enabled_count"] == 2
    assert res["already_enabled_count"] == 1
    assert e_dead.entity_id in res["disabled_dead_entities"]
    assert e1.entity_id in res["enabled_entities"]
    assert e3.entity_id in res["enabled_entities"]

    disc_after = discover_nibe_entities(hass, nibe_entry_id=nibe_entry.entry_id)
    assert disc_after.total_enabled_entities == 3
    assert disc_after.log_set_enabled == 2
    assert disc_after.by_register[40004].disabled is False
    assert disc_after.by_register[47212].disabled is False
    assert disc_after.by_register[40008].disabled is True
    assert e2.entity_id == disc_after.by_register[44058].entity_id
