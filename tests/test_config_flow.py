"""Tests for NIBE Smart Debugger config flow, reconfigure flow, and options flow."""

from unittest.mock import patch

from homeassistant import config_entries
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.nibe_debug.const import (
    CONF_BIVALENCE_TEMP,
    CONF_CLIMATE_ENTITY,
    CONF_EMITTER_TYPE,
    CONF_NAME,
    CONF_TARIFF_MODE,
    DOMAIN,
)


async def test_config_flow_user_and_parameters(hass):
    hass.states.async_set("climate.vvm320_climate_system_s1", "heat", {"current_temperature": 21.0})
    hass.states.async_set("water_heater.vvm320_hot_water", "heat_pump", {})

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "user"

    result2 = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        user_input={
            CONF_NAME: "My BA-SVM 10-200",
            CONF_CLIMATE_ENTITY: "climate.vvm320_climate_system_s1",
            CONF_EMITTER_TYPE: "underfloor",
        },
    )
    assert result2["type"] is FlowResultType.FORM
    assert result2["step_id"] == "parameters"

    with patch("custom_components.nibe_debug.async_setup_entry", return_value=True):
        result3 = await hass.config_entries.flow.async_configure(
            result2["flow_id"],
            user_input={
                CONF_TARIFF_MODE: "g12w",
                CONF_BIVALENCE_TEMP: -7.0,
            },
        )

    assert result3["type"] is FlowResultType.CREATE_ENTRY
    assert result3["title"] == "My BA-SVM 10-200"
    assert result3["data"][CONF_EMITTER_TYPE] == "underfloor"
    assert result3["data"][CONF_BIVALENCE_TEMP] == -7.0


async def test_options_and_reconfigure_flow(hass):
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="NIBE BA-SVM 10-200",
        data={CONF_NAME: "NIBE BA-SVM 10-200", CONF_EMITTER_TYPE: "underfloor"},
    )
    entry.add_to_hass(hass)

    options_res = await hass.config_entries.options.async_init(entry.entry_id)
    assert options_res["type"] is FlowResultType.FORM

    options_res2 = await hass.config_entries.options.async_configure(
        options_res["flow_id"],
        user_input={CONF_BIVALENCE_TEMP: -9.0},
    )
    assert options_res2["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options[CONF_BIVALENCE_TEMP] == -9.0
