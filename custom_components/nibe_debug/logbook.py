"""Describe NIBE Debug problem events for Home Assistant Logbook / Activity."""

from __future__ import annotations

from collections.abc import Callable

from homeassistant.components.logbook import LOGBOOK_ENTRY_MESSAGE, LOGBOOK_ENTRY_NAME
from homeassistant.const import ATTR_DEVICE_ID
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers import device_registry as dr

from .const import DOMAIN, EVENT_PROBLEM


@callback
def async_describe_events(
    hass: HomeAssistant,
    async_describe_event: Callable[[str, str, Callable[[Event], dict[str, str]]], None],
) -> None:
    """Describe NIBE Debug logbook events."""
    device_registry = dr.async_get(hass)

    @callback
    def async_describe_problem_event(event: Event) -> dict[str, str]:
        """Format a detected or resolved problem event for HA Activity feed."""
        data = event.data or {}
        device_name = "NIBE Debug"
        if dev_id := data.get(ATTR_DEVICE_ID):
            if device := device_registry.async_get(dev_id):
                device_name = device.name_by_user or device.name or device_name

        is_pl = (hass.config.language or "").lower().startswith("pl")
        title = (
            (data.get("title_pl") or data.get("title_en"))
            if is_pl
            else (data.get("title_en") or data.get("title_pl"))
        ) or str(data.get("id") or "Problem")
        detail = (
            (data.get("detail_pl") or data.get("detail_en"))
            if is_pl
            else (data.get("detail_en") or data.get("detail_pl"))
        ) or ""

        action = data.get("action", "detected")
        kind = data.get("kind", "hardware")
        reg = data.get("register")
        menu_ref = data.get("menu_ref")

        if action == "resolved":
            message = f"Zakończono: {title}" if is_pl else f"Resolved: {title}"
        else:
            if kind == "hardware":
                prefix = "Alarm sprzętowy" if is_pl else "Hardware alert"
            else:
                prefix = "Optymalizacja" if is_pl else "Configuration"

            meta_parts: list[str] = []
            if menu_ref:
                meta_parts.append(str(menu_ref))
            if reg:
                meta_parts.append(f"Reg {reg}")
            meta = f" ({', '.join(meta_parts)})" if meta_parts else ""

            detail_suffix = f" — {detail}" if detail else ""
            message = f"{prefix}: {title}{meta}{detail_suffix}"

        return {
            LOGBOOK_ENTRY_NAME: device_name,
            LOGBOOK_ENTRY_MESSAGE: message,
        }

    async_describe_event(DOMAIN, EVENT_PROBLEM, async_describe_problem_event)
