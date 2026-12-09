/**
 * Utility helpers for NIBE Smart Debugger Lovelace card.
 */

import { I18N } from "./constants.js";

export function getLang(hass) {
  const code = String(hass?.language || "en").toLowerCase();
  return code.startsWith("pl") ? "pl" : "en";
}

export function t(lang) {
  return I18N[lang] || I18N.en;
}

export function fmtNum(val, decimals = 1, unit = "") {
  if (val === null || val === undefined || Number.isNaN(Number(val))) {
    return "—";
  }
  const str = Number(val).toFixed(decimals);
  return unit ? `${str} ${unit}` : str;
}

export function escapeHtml(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

export function discoverDiagnosticEntity(hass) {
  if (!hass?.states) return null;
  for (const eid of Object.keys(hass.states)) {
    if (eid.startsWith("sensor.") && eid.endsWith("_diagnostic_summary")) {
      return eid;
    }
  }
  return null;
}

export function findCompanionEntities(hass, summaryEntityId) {
  if (!hass?.states || !summaryEntityId) return {};
  const summaryState = hass.states[summaryEntityId];
  const companionMap = summaryState?.attributes?.companion_entities || {};
  const base = summaryEntityId
    .replace(/^sensor\./, "")
    .replace(/_diagnostic_summary$/, "");

  const find = (domain, primaryKey, ...altSuffixes) => {
    const mappedId = companionMap[primaryKey];
    if (mappedId && hass.states[mappedId]) {
      return { entity_id: mappedId, ...hass.states[mappedId] };
    }
    const suffixes = [primaryKey, ...altSuffixes];
    for (const suffix of suffixes) {
      const exact = `${domain}.${base}_${suffix}`;
      if (hass.states[exact]) {
        return { entity_id: exact, ...hass.states[exact] };
      }
    }
    for (const suffix of suffixes) {
      for (const eid of Object.keys(hass.states)) {
        if (eid.startsWith(`${domain}.`) && eid.endsWith(`_${suffix}`)) {
          return { entity_id: eid, ...hass.states[eid] };
        }
      }
    }
    return null;
  };

  return {
    smartOptimizer: find("switch", "smart_optimizer"),
    immersionGuard: find("switch", "immersion_guard", "immersion_heater_guard"),
    g12wShift: find("switch", "g12w_thermal_shift", "g12w_pv_thermal_shift"),
    bivalenceTemp: find("number", "bivalence_temperature"),
    cheapOffsetBoost: find("number", "cheap_window_offset_boost"),
    baseHeatOffset: find("number", "base_heat_offset", "base_heat_offset_s1"),
    enableButton: find("button", "enable_core_nibe_entities"),
    exportButton: find("button", "export_usb_log_set"),
    saveBaselineButton: find("button", "save_baseline_snapshot"),
  };
}

export function downloadLogSetFile(content) {
  if (!content || typeof document === "undefined") return false;
  const blob = new Blob([content], { type: "text/plain;charset=ascii" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "LOG.SET";
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
  return true;
}
