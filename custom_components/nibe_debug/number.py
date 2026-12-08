"""Number platform for NIBE Smart Debugger & Optimizer."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    DOMAIN,
    MAX_BIVALENCE_TEMP,
    MAX_OFFSET,
    MIN_BIVALENCE_TEMP,
    MIN_OFFSET,
    STEP_BIVALENCE_TEMP,
)
from .coordinator import NibeDebugCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up NIBE Smart Debugger number entities."""
    coordinator: NibeDebugCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [
            NibeSettingNumber(
                coordinator,
                setting_key="bivalence_temp",
                suffix="bivalence_temperature",
                name="Bivalence Temperature",
                translation_key="bivalence_temperature",
                icon="mdi:thermometer-alert",
                min_value=MIN_BIVALENCE_TEMP,
                max_value=MAX_BIVALENCE_TEMP,
                step=STEP_BIVALENCE_TEMP,
                unit=UnitOfTemperature.CELSIUS,
                is_int=False,
            ),
            NibeSettingNumber(
                coordinator,
                setting_key="cheap_offset_boost",
                suffix="cheap_window_offset_boost",
                name="Cheap Window Offset Boost",
                translation_key="cheap_window_offset_boost",
                icon="mdi:trending-up",
                min_value=0.0,
                max_value=4.0,
                step=1.0,
                unit=None,
                is_int=True,
            ),
            NibeSettingNumber(
                coordinator,
                setting_key="base_heat_offset",
                suffix="base_heat_offset",
                name="Base Heat Offset S1",
                translation_key="base_heat_offset",
                icon="mdi:tune-vertical",
                min_value=float(MIN_OFFSET),
                max_value=float(MAX_OFFSET),
                step=1.0,
                unit=None,
                is_int=True,
            ),
        ]
    )


class NibeSettingNumber(
    CoordinatorEntity[NibeDebugCoordinator], RestoreEntity, NumberEntity
):
    """Persistent numeric tuning parameter backed by coordinator.settings."""

    _attr_has_entity_name = True
    _attr_mode = NumberMode.BOX

    def __init__(
        self,
        coordinator: NibeDebugCoordinator,
        setting_key: str,
        suffix: str,
        name: str,
        translation_key: str,
        icon: str,
        min_value: float,
        max_value: float,
        step: float,
        unit: str | None,
        is_int: bool,
    ) -> None:
        super().__init__(coordinator)
        self._setting_key = setting_key
        self._is_int = is_int
        self._attr_unique_id = f"{coordinator.entry.entry_id}_{suffix}"
        self._attr_device_info = coordinator.device_info
        self._attr_name = name
        self._attr_translation_key = translation_key
        self._attr_icon = icon
        self._attr_native_min_value = min_value
        self._attr_native_max_value = max_value
        self._attr_native_step = step
        self._attr_native_unit_of_measurement = unit

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last is not None and last.state not in ("unknown", "unavailable", "none", ""):
            try:
                val = float(last.state)
                self.coordinator.settings[self._setting_key] = int(round(val)) if self._is_int else val
            except (ValueError, TypeError):
                pass

    @property
    def native_value(self) -> float:
        return float(self.coordinator.settings.get(self._setting_key, 0.0))

    async def async_set_native_value(self, value: float) -> None:
        val: int | float = int(round(value)) if self._is_int else round(value, 1)
        await self.coordinator.async_set_setting(self._setting_key, val)
