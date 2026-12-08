"""Config flow, reconfigure flow, and options flow for NIBE Smart Debugger & Optimizer."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import selector

from .const import (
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
    DEFAULT_PEAK_OFFSET_CUT,
    DEFAULT_PEAK_PRICE_PLN,
    DEFAULT_TARIFF_MODE,
    DOMAIN,
    EMITTER_TYPES,
    MAX_BIVALENCE_TEMP,
    MAX_OFFSET,
    MIN_BIVALENCE_TEMP,
    MIN_OFFSET,
    STEP_BIVALENCE_TEMP,
    TARIFF_MODES,
)


def _auto_detect_defaults(hass: HomeAssistant) -> dict[str, Any]:
    """Detect existing NIBE Heat Pump and FoxESS entities for zero-friction setup."""
    defaults: dict[str, Any] = {}

    nibe_entries = hass.config_entries.async_entries("nibe_heatpump")
    if nibe_entries:
        defaults[CONF_NIBE_ENTRY_ID] = nibe_entries[0].entry_id

    for state in hass.states.async_all():
        eid = state.entity_id
        lower = eid.lower()
        if eid.startswith("climate.") and CONF_CLIMATE_ENTITY not in defaults:
            if any(tok in lower for tok in ("vvm", "nibe", "ba_svm", "climate_system")):
                defaults[CONF_CLIMATE_ENTITY] = eid
        elif eid.startswith("water_heater.") and CONF_WATER_HEATER_ENTITY not in defaults:
            if any(tok in lower for tok in ("vvm", "nibe", "hot_water")):
                defaults[CONF_WATER_HEATER_ENTITY] = eid
        elif eid.startswith("sensor."):
            if CONF_PV_POWER_ENTITY not in defaults and "pv_power" in lower:
                defaults[CONF_PV_POWER_ENTITY] = eid
            elif CONF_BATTERY_SOC_ENTITY not in defaults and any(
                tok in lower for tok in ("bat_soc", "battery_soc")
            ):
                defaults[CONF_BATTERY_SOC_ENTITY] = eid

    return defaults


def _opt_entity(
    key: str,
    domain_filter: str | list[str],
    defaults: dict[str, Any],
) -> tuple[vol.Optional, Any]:
    """Build an optional entity selector, attaching default only when a non-empty string exists."""
    val = defaults.get(key)
    sel = selector.EntitySelector(selector.EntitySelectorConfig(domain=domain_filter))
    if isinstance(val, str) and val.strip():
        return vol.Optional(key, default=val), sel
    return vol.Optional(key), sel


def get_entities_schema(defaults: dict[str, Any]) -> vol.Schema:
    """Build Step 1 schema for NIBE and optional FoxESS/power entities."""
    schema_dict: dict[Any, Any] = {
        vol.Required(CONF_NAME, default=defaults.get(CONF_NAME, DEFAULT_NAME)): selector.TextSelector(),
    }

    for key, dom in (
        (CONF_CLIMATE_ENTITY, "climate"),
        (CONF_WATER_HEATER_ENTITY, "water_heater"),
        (CONF_EXTERNAL_POWER_ENTITY, "sensor"),
        (CONF_PV_POWER_ENTITY, "sensor"),
        (CONF_BATTERY_SOC_ENTITY, "sensor"),
    ):
        opt_key, sel = _opt_entity(key, dom, defaults)
        schema_dict[opt_key] = sel

    schema_dict[
        vol.Required(
            CONF_EMITTER_TYPE,
            default=defaults.get(CONF_EMITTER_TYPE, DEFAULT_EMITTER_TYPE),
        )
    ] = selector.SelectSelector(
        selector.SelectSelectorConfig(
            options=EMITTER_TYPES,
            mode=selector.SelectSelectorMode.DROPDOWN,
            translation_key="emitter_type",
        )
    )
    return vol.Schema(schema_dict)


def get_parameters_schema(defaults: dict[str, Any]) -> vol.Schema:
    """Build Step 2 / Options schema for tariff, bivalence, and tuning parameters."""
    return vol.Schema(
        {
            vol.Required(
                CONF_TARIFF_MODE,
                default=defaults.get(CONF_TARIFF_MODE, DEFAULT_TARIFF_MODE),
            ): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=TARIFF_MODES,
                    mode=selector.SelectSelectorMode.DROPDOWN,
                    translation_key="tariff_mode",
                )
            ),
            vol.Required(
                CONF_CHEAP_PRICE_PLN,
                default=float(defaults.get(CONF_CHEAP_PRICE_PLN, DEFAULT_CHEAP_PRICE_PLN)),
            ): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=0.0, max=10.0, step=0.01, unit_of_measurement="PLN/kWh", mode=selector.NumberSelectorMode.BOX
                )
            ),
            vol.Required(
                CONF_PEAK_PRICE_PLN,
                default=float(defaults.get(CONF_PEAK_PRICE_PLN, DEFAULT_PEAK_PRICE_PLN)),
            ): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=0.0, max=10.0, step=0.01, unit_of_measurement="PLN/kWh", mode=selector.NumberSelectorMode.BOX
                )
            ),
            vol.Required(
                CONF_GRID_VOLTAGE,
                default=float(defaults.get(CONF_GRID_VOLTAGE, DEFAULT_GRID_VOLTAGE)),
            ): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=200.0, max=420.0, step=1.0, unit_of_measurement="V", mode=selector.NumberSelectorMode.BOX
                )
            ),
            vol.Required(
                CONF_BIVALENCE_TEMP,
                default=float(defaults.get(CONF_BIVALENCE_TEMP, DEFAULT_BIVALENCE_TEMP)),
            ): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=MIN_BIVALENCE_TEMP,
                    max=MAX_BIVALENCE_TEMP,
                    step=STEP_BIVALENCE_TEMP,
                    unit_of_measurement="°C",
                    mode=selector.NumberSelectorMode.BOX,
                )
            ),
            vol.Required(
                CONF_MAX_BACKUP_KW,
                default=float(defaults.get(CONF_MAX_BACKUP_KW, DEFAULT_MAX_BACKUP_KW)),
            ): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=0.0, max=15.0, step=0.5, unit_of_measurement="kW", mode=selector.NumberSelectorMode.BOX
                )
            ),
            vol.Required(
                CONF_BASE_HEAT_OFFSET,
                default=int(defaults.get(CONF_BASE_HEAT_OFFSET, DEFAULT_BASE_HEAT_OFFSET)),
            ): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=MIN_OFFSET, max=MAX_OFFSET, step=1, mode=selector.NumberSelectorMode.BOX
                )
            ),
            vol.Required(
                CONF_CHEAP_OFFSET_BOOST,
                default=int(defaults.get(CONF_CHEAP_OFFSET_BOOST, DEFAULT_CHEAP_OFFSET_BOOST)),
            ): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=0, max=4, step=1, mode=selector.NumberSelectorMode.BOX
                )
            ),
            vol.Required(
                CONF_PEAK_OFFSET_CUT,
                default=int(defaults.get(CONF_PEAK_OFFSET_CUT, DEFAULT_PEAK_OFFSET_CUT)),
            ): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=-4, max=0, step=1, mode=selector.NumberSelectorMode.BOX
                )
            ),
            vol.Required(
                CONF_AUTO_ENABLE_ENTITIES,
                default=bool(defaults.get(CONF_AUTO_ENABLE_ENTITIES, DEFAULT_AUTO_ENABLE_ENTITIES)),
            ): selector.BooleanSelector(),
        }
    )


class NibeDebugConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle config flow for NIBE Smart Debugger & Optimizer."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialize flow state."""
        self._config_data: dict[str, Any] = {}

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Step 1: Select NIBE and optional FoxESS/power entities."""
        detected = _auto_detect_defaults(self.hass)
        if user_input is not None:
            if CONF_NIBE_ENTRY_ID in detected:
                self._config_data[CONF_NIBE_ENTRY_ID] = detected[CONF_NIBE_ENTRY_ID]
            self._config_data.update(user_input)
            return await self.async_step_parameters()

        return self.async_show_form(
            step_id="user",
            data_schema=get_entities_schema(detected),
        )

    async def async_step_parameters(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Step 2: Configure tariff, bivalence temperature, and optimizer defaults."""
        if user_input is not None:
            self._config_data.update(user_input)
            title = (self._config_data.get(CONF_NAME) or DEFAULT_NAME).strip()
            self._config_data[CONF_NAME] = title
            return self.async_create_entry(title=title, data=self._config_data)

        return self.async_show_form(
            step_id="parameters",
            data_schema=get_parameters_schema(self._config_data),
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Allow reconfiguring linked entities without deleting history."""
        reconfigure_entry = (
            self._get_reconfigure_entry()
            if hasattr(self, "_get_reconfigure_entry")
            else self.hass.config_entries.async_get_entry(self.context["entry_id"])
        )
        if reconfigure_entry is None:
            return self.async_abort(reason="reconfigure_failed")

        current_data = {**reconfigure_entry.data, **reconfigure_entry.options}
        if user_input is not None:
            updated = {**current_data, **user_input}
            title = (updated.get(CONF_NAME) or reconfigure_entry.title).strip()
            updated[CONF_NAME] = title
            if hasattr(self, "async_update_reload_and_abort"):
                return self.async_update_reload_and_abort(
                    reconfigure_entry,
                    title=title,
                    data=updated,
                    options={},
                    reason="reconfigure_successful",
                )
            self.hass.config_entries.async_update_entry(
                reconfigure_entry, title=title, data=updated, options={}
            )
            await self.hass.config_entries.async_reload(reconfigure_entry.entry_id)
            return self.async_abort(reason="reconfigure_successful")

        return self.async_show_form(
            step_id="reconfigure",
            data_schema=get_entities_schema(current_data),
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> config_entries.OptionsFlow:
        """Return options flow handler."""
        return NibeDebugOptionsFlowHandler()


class NibeDebugOptionsFlowHandler(config_entries.OptionsFlow):
    """Handle options flow for NIBE Smart Debugger & Optimizer."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Edit tariff, bivalence, and optimization parameters."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        current_data = {**self.config_entry.data, **self.config_entry.options}
        return self.async_show_form(
            step_id="init",
            data_schema=get_parameters_schema(current_data),
        )
