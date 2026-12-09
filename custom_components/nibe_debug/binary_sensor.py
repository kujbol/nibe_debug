"""Binary sensor platform for NIBE Smart Debugger & Optimizer."""

from __future__ import annotations

from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import NibeDebugCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up NIBE Smart Debugger binary sensors."""
    coordinator: NibeDebugCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [
            NibeHardwareProblemBinarySensor(coordinator),
            NibeImmersionActiveBinarySensor(coordinator),
        ]
    )


class _NibeDebugBaseBinarySensor(
    CoordinatorEntity[NibeDebugCoordinator], BinarySensorEntity
):
    """Base binary sensor for NIBE Smart Debugger."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: NibeDebugCoordinator, suffix: str) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.entry.entry_id}_{suffix}"
        self._attr_device_info = coordinator.device_info


class NibeHardwareProblemBinarySensor(_NibeDebugBaseBinarySensor):
    """Indicates active NIBE hardware alarms, refrigerant anomalies, or hydraulic restrictions."""

    _attr_translation_key = "hardware_problem"
    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _attr_icon = "mdi:alert-octagon-outline"

    def __init__(self, coordinator: NibeDebugCoordinator) -> None:
        super().__init__(coordinator, "hardware_problem")
        self._attr_name = "Hardware Problem"

    @property
    def is_on(self) -> bool:
        return bool((self.coordinator.data or {}).get("hardware_problem", False))

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        data = self.coordinator.data or {}
        alerts = data.get("hardware_alerts", [])
        hw_history = [
            item
            for item in data.get("problem_history", [])
            if item.get("kind") == "hardware"
        ]
        recent_hw = list(reversed(hw_history[-10:]))
        return {
            "alert_count": len(alerts),
            "alerts": alerts,
            "last_alert": recent_hw[0] if recent_hw else None,
            "recent_hardware_history": recent_hw,
        }


class NibeImmersionActiveBinarySensor(_NibeDebugBaseBinarySensor):
    """Indicates when resistive internal immersion heater is actively drawing power."""

    _attr_translation_key = "immersion_active"
    _attr_device_class = BinarySensorDeviceClass.HEAT
    _attr_icon = "mdi:heating-coil"

    def __init__(self, coordinator: NibeDebugCoordinator) -> None:
        super().__init__(coordinator, "immersion_active")
        self._attr_name = "Immersion Heater Active"

    @property
    def is_on(self) -> bool:
        return bool((self.coordinator.data or {}).get("immersion_active", False))

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        live = (self.coordinator.data or {}).get("live", {})
        return {
            "power_kw": live.get("int_add_power", 0.0),
            "outdoor_temp": live.get("bt1_outdoor"),
        }
