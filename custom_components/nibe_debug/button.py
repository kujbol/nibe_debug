"""Button platform for NIBE Smart Debugger & Optimizer."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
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
    """Set up NIBE Smart Debugger action buttons."""
    coordinator: NibeDebugCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [
            NibeEnableEntitiesButton(coordinator),
            NibeExportLogSetButton(coordinator),
        ]
    )


class _NibeBaseButton(CoordinatorEntity[NibeDebugCoordinator], ButtonEntity):
    """Base action button."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: NibeDebugCoordinator, suffix: str) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.entry.entry_id}_{suffix}"
        self._attr_device_info = coordinator.device_info


class NibeEnableEntitiesButton(_NibeBaseButton):
    """One-click enable recommended VVM320/BA-SVM diagnostic entities in HA."""

    _attr_translation_key = "enable_core_nibe_entities"
    _attr_icon = "mdi:playlist-check"

    def __init__(self, coordinator: NibeDebugCoordinator) -> None:
        super().__init__(coordinator, "enable_core_nibe_entities")
        self._attr_name = "Enable Core NIBE Entities"

    async def async_press(self) -> None:
        res = await self.coordinator.async_enable_nibe_entities(include_tier2=True)
        await self.hass.services.async_call(
            "persistent_notification",
            "create",
            {
                "title": "NIBE Smart Debugger: Entities Updated",
                "message": (
                    f"Enabled {res['enabled_count']} NIBE entities "
                    f"({res['already_enabled_count']} already active, "
                    f"{len(res['missing_registers'])} not present in profile)."
                ),
                "notification_id": f"{DOMAIN}_entities_enabled",
            },
            blocking=False,
        )


class NibeExportLogSetButton(_NibeBaseButton):
    """Generate and export LOG.SET file for USB upload in NIBE Menu 7."""

    _attr_translation_key = "export_usb_log_set"
    _attr_icon = "mdi:usb-flash-drive-outline"

    def __init__(self, coordinator: NibeDebugCoordinator) -> None:
        super().__init__(coordinator, "export_usb_log_set")
        self._attr_name = "Export USB LOG.SET"

    async def async_press(self) -> None:
        res = await self.coordinator.async_export_log_set_file()
        path_msg = (
            f"Saved to `{res['written_path']}` (also accessible at `/local/LOG.SET`)."
            if res["written_path"]
            else "Available in the NIBE Debug dashboard card via 'Download LOG.SET'."
        )
        await self.hass.services.async_call(
            "persistent_notification",
            "create",
            {
                "title": "NIBE USB LOG.SET Ready",
                "message": (
                    f"Generated 20-slot `LOG.SET` for BA-SVM 10-200 / VVM320 + EB101.\n\n"
                    f"{path_msg}\n\n"
                    "Copy `LOG.SET` to the root of a FAT32 USB drive and load it via **Menu 7 (USB)** on the heat pump."
                ),
                "notification_id": f"{DOMAIN}_log_set_ready",
            },
            blocking=False,
        )
