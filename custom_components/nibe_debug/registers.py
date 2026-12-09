"""NIBE Entity Registry discovery, enabling, and USB LOG.SET generator."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import re
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from .const import (
    ALL_RECOMMENDED_REGISTERS,
    DEFAULT_NIBE_MODEL_ID,
    DEPRECATED_EB100_REGISTERS,
    LOG_SET_REGISTERS,
    NIBE_LOG_SET_MAX_SLOTS,
    NibeRegisterSpec,
)

REGISTER_SUFFIX_RE = re.compile(r"[_-](\d{5})$")


@dataclass(frozen=True)
class DiscoveredNibeEntity:
    """Metadata for a discovered nibe_heatpump entity."""

    address: int
    entity_id: str
    domain: str
    config_entry_id: str | None
    disabled: bool


@dataclass
class NibeDiscoveryResult:
    """Summary of discovered nibe_heatpump entities in Home Assistant."""

    by_register: dict[int, DiscoveredNibeEntity]
    total_nibe_entities: int
    total_enabled_entities: int
    nibe_entry_ids: list[str]
    log_set_enabled: int
    log_set_total: int
    missing_log_set_registers: list[int]
    disabled_recommended_entities: list[str]


def register_slot_cost(spec: NibeRegisterSpec) -> int:
    """Return number of 16-bit LOG.SET slots consumed by a register."""
    return 2 if spec.size in ("u32", "s32") else 1


def generate_log_set_content(
    registers: tuple[NibeRegisterSpec, ...] | list[NibeRegisterSpec] = LOG_SET_REGISTERS,
    model_id: int = DEFAULT_NIBE_MODEL_ID,
    date_str: str | None = None,
) -> str:
    """Generate an authentic NIBE ModbusManager LOG.SET file (CRLF, max 20 slots)."""
    if not registers:
        raise ValueError("LOG.SET requires at least one register.")

    total_slots = sum(register_slot_cost(reg) for reg in registers)
    if total_slots > NIBE_LOG_SET_MAX_SLOTS:
        raise ValueError(
            f"LOG.SET exceeds NIBE 20-slot limit: requested {total_slots} slots."
        )

    stamp = date_str or datetime.now().strftime("%Y%m%d")
    header = f"[NIBL;{stamp};{model_id}]"
    divisors = "Divisors\t\t" + "\t".join(str(reg.factor) for reg in registers)
    labels = "Date\tTime\t" + "\t".join(
        f"{reg.title} [{reg.unit}]" if reg.unit else reg.title for reg in registers
    )
    addresses = [str(reg.address) for reg in registers]

    lines = [header, divisors, labels, *addresses]
    return "\r\n".join(lines) + "\r\n"


def extract_register_address(unique_id: str | None, entity_id: str) -> int | None:
    """Extract 5-digit NIBE register address from unique_id or entity_id."""
    if unique_id:
        match = REGISTER_SUFFIX_RE.search(unique_id.strip())
        if match:
            return int(match.group(1))
        tail = unique_id.rsplit("-", 1)[-1]
        if tail.isdigit() and len(tail) >= 4:
            return int(tail)

    match = REGISTER_SUFFIX_RE.search(entity_id)
    if match:
        return int(match.group(1))
    return None


def discover_nibe_entities(
    hass: HomeAssistant,
    nibe_entry_id: str | None = None,
) -> NibeDiscoveryResult:
    """Scan Home Assistant Entity Registry for nibe_heatpump entities."""
    registry = er.async_get(hass)
    by_register: dict[int, DiscoveredNibeEntity] = {}
    nibe_entry_ids: set[str] = set()
    total_nibe = 0
    total_enabled = 0

    for entry in registry.entities.values():
        if entry.platform != "nibe_heatpump":
            continue
        if entry.config_entry_id:
            nibe_entry_ids.add(entry.config_entry_id)
        if nibe_entry_id and entry.config_entry_id != nibe_entry_id:
            continue

        total_nibe += 1
        is_disabled = entry.disabled_by is not None
        if not is_disabled:
            total_enabled += 1

        address = extract_register_address(entry.unique_id, entry.entity_id)
        if address is None:
            continue

        # Prefer active/enabled entity if duplicates exist, otherwise keep first seen
        existing = by_register.get(address)
        if existing is None or (existing.disabled and not is_disabled):
            by_register[address] = DiscoveredNibeEntity(
                address=address,
                entity_id=entry.entity_id,
                domain=entry.domain,
                config_entry_id=entry.config_entry_id,
                disabled=is_disabled,
            )

    log_set_enabled = 0
    missing_log_set: list[int] = []
    for reg in LOG_SET_REGISTERS:
        found = by_register.get(reg.address)
        if found is None:
            missing_log_set.append(reg.address)
        elif not found.disabled:
            log_set_enabled += 1

    disabled_recommended = [
        by_register[reg.address].entity_id
        for reg in ALL_RECOMMENDED_REGISTERS
        if reg.address in by_register and by_register[reg.address].disabled
    ]

    return NibeDiscoveryResult(
        by_register=by_register,
        total_nibe_entities=total_nibe,
        total_enabled_entities=total_enabled,
        nibe_entry_ids=sorted(nibe_entry_ids),
        log_set_enabled=log_set_enabled,
        log_set_total=len(LOG_SET_REGISTERS),
        missing_log_set_registers=missing_log_set,
        disabled_recommended_entities=disabled_recommended,
    )


async def async_enable_recommended_entities(
    hass: HomeAssistant,
    nibe_entry_id: str | None = None,
    include_tier2: bool = True,
) -> dict[str, Any]:
    """Enable curated NIBE diagnostic/control entities in Home Assistant Entity Registry."""
    registry = er.async_get(hass)
    discovery = discover_nibe_entities(hass, nibe_entry_id=nibe_entry_id)
    targets = ALL_RECOMMENDED_REGISTERS if include_tier2 else LOG_SET_REGISTERS

    enabled_ids: list[str] = []
    already_enabled = 0
    missing_registers: list[int] = []
    disabled_dead_ids: list[str] = []

    for reg in targets:
        found = discovery.by_register.get(reg.address)
        if found is None:
            missing_registers.append(reg.address)
            continue
        if not found.disabled:
            already_enabled += 1
            continue
        registry.async_update_entity(found.entity_id, disabled_by=None)
        enabled_ids.append(found.entity_id)

    # Clean up dead EB100 registers that report unknown/0 on BA-SVM + EB101 hydroboxes
    for addr in DEPRECATED_EB100_REGISTERS:
        found = discovery.by_register.get(addr)
        if found is None or found.disabled:
            continue
        st = hass.states.get(found.entity_id)
        if st is None or str(st.state).strip().lower() in ("unknown", "unavailable", "0", "0.0", "none", ""):
            registry.async_update_entity(
                found.entity_id, disabled_by=er.RegistryEntryDisabler.INTEGRATION
            )
            disabled_dead_ids.append(found.entity_id)

    return {
        "enabled_count": len(enabled_ids),
        "enabled_entities": enabled_ids,
        "already_enabled_count": already_enabled,
        "missing_registers": missing_registers,
        "disabled_dead_count": len(disabled_dead_ids),
        "disabled_dead_entities": disabled_dead_ids,
    }
