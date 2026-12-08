"""Switch platform for NIBE Smart Debugger & Optimizer."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import NibeDebugCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up NIBE Smart Debugger switches."""
    coordinator: NibeDebugCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [
            NibeSettingSwitch(
                coordinator,
                setting_key="smart_optimizer",
                suffix="smart_optimizer",
                name="Smart Optimizer",
                translation_key="smart_optimizer",
                icon="mdi:robot-outline",
            ),
            NibeSettingSwitch(
                coordinator,
                setting_key="immersion_guard",
                suffix="immersion_guard",
                name="Immersion Heater Guard",
                translation_key="immersion_guard",
                icon="mdi:shield-lock-outline",
            ),
            NibeSettingSwitch(
                coordinator,
                setting_key="g12w_thermal_shift",
                suffix="g12w_thermal_shift",
                name="G12w & PV Thermal Shift",
                translation_key="g12w_thermal_shift",
                icon="mdi:solar-power-variant",
            ),
        ]
    )


class NibeSettingSwitch(
    CoordinatorEntity[NibeDebugCoordinator], RestoreEntity, SwitchEntity
):
    """Persistent switch backed by coordinator.settings."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: NibeDebugCoordinator,
        setting_key: str,
        suffix: str,
        name: str,
        translation_key: str,
        icon: str,
    ) -> None:
        super().__init__(coordinator)
        self._setting_key = setting_key
        self._attr_unique_id = f"{coordinator.entry.entry_id}_{suffix}"
        self._attr_device_info = coordinator.device_info
        self._attr_name = name
        self._attr_translation_key = translation_key
        self._attr_icon = icon

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last is not None and last.state in ("on", "off"):
            self.coordinator.settings[self._setting_key] = last.state == "on"

    @property
    def is_on(self) -> bool:
        return bool(self.coordinator.settings.get(self._setting_key, False))

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        if self._setting_key == "smart_optimizer":
            return {
                "last_action": (self.coordinator.data or {})
                .get("optimizer", {})
                .get("last_action", "idle"),
            }
        return {}

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_setting(self._setting_key, True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_setting(self._setting_key, False)
