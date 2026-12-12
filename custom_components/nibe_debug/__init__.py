"""The NIBE Smart Debugger & Optimizer integration for Home Assistant."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_HOMEASSISTANT_STARTED, Platform
from homeassistant.core import Event, HomeAssistant, ServiceCall

from .const import DOMAIN, FRONTEND_DIR, FRONTEND_FILE, FRONTEND_URL
from .coordinator import NibeDebugCoordinator

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.SWITCH,
    Platform.NUMBER,
    Platform.BUTTON,
]

SERVICE_ENABLE_ENTITIES = "enable_recommended_entities"
SERVICE_GENERATE_LOG_SET = "generate_log_set"
SERVICE_SAVE_BASELINE = "save_baseline"
SERVICE_CLEAR_BASELINE = "clear_baseline"
SERVICE_SELECT_BASELINE = "select_baseline"
SERVICE_DELETE_BASELINE = "delete_baseline"

try:
    from homeassistant.components.http import StaticPathConfig
except ImportError:
    StaticPathConfig = None


async def _async_get_version(hass: HomeAssistant) -> str:
    """Resolve integration version asynchronously for cache-busting."""
    try:
        from homeassistant.loader import async_get_integration

        integration = await async_get_integration(hass, DOMAIN)
        if integration and integration.version:
            return str(integration.version)
    except Exception:  # pylint: disable=broad-except
        pass
    return "0.1.0"


async def async_register_frontend(hass: HomeAssistant) -> None:
    """Register frontend static path and auto-register the Lovelace card."""
    state = hass.data.get(f"{DOMAIN}_frontend_registered")
    if not isinstance(state, dict):
        state = {
            "static": False,
            "extra_js": False,
            "lovelace": False,
            "startup_listener": False,
        }
        hass.data[f"{DOMAIN}_frontend_registered"] = state

    version = await _async_get_version(hass)
    versioned_url = f"{FRONTEND_URL}?v={version}"

    if not state["static"]:
        card_path = Path(__file__).parent / FRONTEND_DIR / FRONTEND_FILE
        if hasattr(hass, "http") and hass.http and card_path.exists():
            if hasattr(hass.http, "async_register_static_paths") and StaticPathConfig:
                await hass.http.async_register_static_paths(
                    [
                        StaticPathConfig(
                            url_path=FRONTEND_URL,
                            path=str(card_path),
                            cache_headers=True,
                        )
                    ]
                )
                state["static"] = True
            elif hasattr(hass.http, "register_static_path"):
                hass.http.register_static_path(
                    FRONTEND_URL,
                    str(card_path),
                    cache_headers=True,
                )
                state["static"] = True

    if not state["extra_js"] and "frontend" in hass.config.components:
        from homeassistant.components.frontend import add_extra_js_url

        add_extra_js_url(hass, versioned_url)
        state["extra_js"] = True

    if not state["lovelace"]:
        try:
            lovelace_data = hass.data.get("lovelace")
            res_col = None
            if lovelace_data is not None:
                if hasattr(lovelace_data, "resources"):
                    res_col = lovelace_data.resources
                elif isinstance(lovelace_data, dict):
                    res_col = lovelace_data.get("resources")

            if (
                res_col is not None
                and hasattr(res_col, "async_items")
                and hasattr(res_col, "async_create_item")
            ):
                if not getattr(res_col, "loaded", True):
                    await res_col.async_load()

                matching_items = [
                    item
                    for item in res_col.async_items()
                    if isinstance(item.get("url"), str)
                    and item["url"].startswith(FRONTEND_URL)
                ]

                if not matching_items:
                    await res_col.async_create_item(
                        {"res_type": "module", "url": versioned_url}
                    )
                else:
                    primary = matching_items[0]
                    if (
                        primary.get("url") != versioned_url
                        and primary.get("id")
                        and hasattr(res_col, "async_update_item")
                    ):
                        await res_col.async_update_item(
                            primary["id"],
                            {"res_type": "module", "url": versioned_url},
                        )

                    for dup in matching_items[1:]:
                        if dup.get("id") and hasattr(res_col, "async_delete_item"):
                            await res_col.async_delete_item(dup["id"])

                state["lovelace"] = True
        except Exception as err:  # pylint: disable=broad-except
            _LOGGER.debug("Could not auto-add to Lovelace resources: %s", err)

    if (
        not (state["static"] and state["extra_js"] and state["lovelace"])
        and not state["startup_listener"]
        and not hass.is_running
    ):
        state["startup_listener"] = True

        async def _on_ha_started(_event: Event) -> None:
            await async_register_frontend(hass)

        hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STARTED, _on_ha_started)


def _register_services(hass: HomeAssistant) -> None:
    """Register domain services once."""
    if not hass.services.has_service(DOMAIN, SERVICE_ENABLE_ENTITIES):

        async def _handle_enable_entities(call: ServiceCall) -> None:
            include_tier2 = bool(call.data.get("include_tier2", True))
            for coord in hass.data.get(DOMAIN, {}).values():
                if isinstance(coord, NibeDebugCoordinator):
                    await coord.async_enable_nibe_entities(include_tier2=include_tier2)

        hass.services.async_register(DOMAIN, SERVICE_ENABLE_ENTITIES, _handle_enable_entities)

    if not hass.services.has_service(DOMAIN, SERVICE_GENERATE_LOG_SET):

        async def _handle_generate_log_set(_call: ServiceCall) -> None:
            for coord in hass.data.get(DOMAIN, {}).values():
                if isinstance(coord, NibeDebugCoordinator):
                    await coord.async_export_log_set_file()

        hass.services.async_register(DOMAIN, SERVICE_GENERATE_LOG_SET, _handle_generate_log_set)

    if not hass.services.has_service(DOMAIN, SERVICE_SAVE_BASELINE):

        async def _handle_save_baseline(call: ServiceCall) -> None:
            name = call.data.get("name")
            for coord in hass.data.get(DOMAIN, {}).values():
                if isinstance(coord, NibeDebugCoordinator):
                    await coord.async_save_baseline(
                        trigger="service",
                        name=str(name) if name is not None else None,
                    )

        hass.services.async_register(DOMAIN, SERVICE_SAVE_BASELINE, _handle_save_baseline)

    if not hass.services.has_service(DOMAIN, SERVICE_SELECT_BASELINE):

        async def _handle_select_baseline(call: ServiceCall) -> None:
            baseline_id = str(call.data.get("baseline_id", ""))
            for coord in hass.data.get(DOMAIN, {}).values():
                if isinstance(coord, NibeDebugCoordinator):
                    await coord.async_select_baseline(baseline_id)

        hass.services.async_register(DOMAIN, SERVICE_SELECT_BASELINE, _handle_select_baseline)

    if not hass.services.has_service(DOMAIN, SERVICE_DELETE_BASELINE):

        async def _handle_delete_baseline(call: ServiceCall) -> None:
            baseline_id = call.data.get("baseline_id")
            for coord in hass.data.get(DOMAIN, {}).values():
                if isinstance(coord, NibeDebugCoordinator):
                    await coord.async_delete_baseline(
                        str(baseline_id) if baseline_id is not None else None
                    )

        hass.services.async_register(DOMAIN, SERVICE_DELETE_BASELINE, _handle_delete_baseline)

    if not hass.services.has_service(DOMAIN, SERVICE_CLEAR_BASELINE):

        async def _handle_clear_baseline(_call: ServiceCall) -> None:
            for coord in hass.data.get(DOMAIN, {}).values():
                if isinstance(coord, NibeDebugCoordinator):
                    await coord.async_clear_baseline()

        hass.services.async_register(DOMAIN, SERVICE_CLEAR_BASELINE, _handle_clear_baseline)


async def async_setup(hass: HomeAssistant, config: dict[str, Any]) -> bool:
    """Set up integration services and Lovelace frontend resource."""
    await async_register_frontend(hass)
    _register_services(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up NIBE Smart Debugger & Optimizer from a config entry."""
    await async_register_frontend(hass)
    _register_services(hass)
    hass.data.setdefault(DOMAIN, {})

    sw_version = await _async_get_version(hass)
    config_data = {**entry.data, **entry.options}

    coordinator = NibeDebugCoordinator(
        hass, entry, config_data, sw_version=sw_version
    )
    await coordinator.async_setup()

    hass.data[DOMAIN][entry.entry_id] = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(async_reload_entry))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a NIBE Debug config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        coordinator: NibeDebugCoordinator = hass.data[DOMAIN].pop(entry.entry_id)
        await coordinator.async_unload()
    return unload_ok


async def async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload config entry after options change."""
    await hass.config_entries.async_reload(entry.entry_id)
