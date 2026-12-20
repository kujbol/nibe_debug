// frontend/src/constants.js
var CARD_VERSION = "0.5.4";
var PUMP_ICON = `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="2" width="18" height="20" rx="3"/><circle cx="12" cy="14" r="5"/><path d="M12 9v5l3 2"/><path d="M8 5h8"/></svg>`;
var MODE_COLORS = {
  space_heating: "#3b82f6",
  dhw: "#f59e0b",
  defrost: "#06b6d4",
  immersion_only: "#ef4444",
  cooling: "#6366f1",
  idle: "#64748b"
};
var I18N = {
  en: {
    title_default: "NIBE BA-SVM 10-200 Diagnostics",
    status: {
      optimal: "Optimal",
      attention: "Tuning Suggested",
      immersion_active: "Immersion Active!",
      hardware_alert: "Hardware Alert",
      warming_up: "Waiting for Telemetry"
    },
    modes: {
      space_heating: "Space Heating",
      dhw: "Hot Water (DHW)",
      defrost: "Defrost",
      immersion_only: "Immersion Only",
      cooling: "Cooling",
      idle: "Standby"
    },
    tabs: {
      temps: "Temps & Cycles",
      home_dhw: "Home & DHW",
      cop_energy: "COP & Energy",
      brain: "DM & Compressor Hz"
    },
    kpi: {
      cop_now: "Instant COP",
      cop_24h: "24h COP",
      heating_24h: "Heating El. 24h",
      dhw_24h: "Hot Water El. 24h",
      immersion_24h: "Immersion 24h",
      delta_t: "Delta-T (Supply-Ret)",
      cost_24h: "24h Est. Cost",
      score: "Health Score"
    },
    temps: {
      home: "Home",
      dhw: "Hot Water",
      heating: "Heating Water",
      target: "Target"
    },
    telemetry: {
      title: "Telemetry & USB LOG.SET",
      ready: "LOG.SET registers enabled",
      bus_ok: "RS485 bus healthy",
      bus_high: "RS485 bus overloaded",
      enable_btn: "Enable NIBE Entities",
      download_btn: "Download LOG.SET",
      usb_hint: "Copy LOG.SET to FAT32 USB -> NIBE Menu 7"
    },
    sections: {
      recommendations: "Configuration Optimization",
      no_recs: "No configuration bottlenecks detected right now.",
      hardware: "Hardware Diagnostics & Extra Metrics",
      no_alerts: "No hardware faults or alarms detected.",
      recent_history: "Recent Problem History",
      resolved: "Resolved",
      active: "Active",
      optimizer: "Local G12w & PV Smart Optimizer"
    },
    metrics: {
      carnot: "Carnot Efficiency",
      flow: "Flow / Charge Pump",
      hot_gas: "Hot Gas BT14",
      evap_dep: "Evap. Depression",
      starts_24h: "Starts 24h (Lifetime)",
      defrosts_24h: "Defrosts 24h",
      dhw_decay: "DHW Decay Rate",
      g12w_cheap: "G12w Off-Peak Share",
      cost_th: "Thermal Cost",
      hdd_sig: "Thermal / HDD",
      anode: "Titanium Anode (AA8)"
    },
    anode_states: {
      ok: "OK",
      fault: "FAULT!",
      reported: "Raw",
      no_telemetry: "No 40074",
      no_alarm_166: "No Alarm 166"
    },
    controls: {
      master: "Smart Optimizer (Writes to NIBE)",
      immersion_guard: "Block Immersion Above Bivalence",
      g12w_shift: "G12w & FoxESS PV Thermal Shift",
      bivalence: "Bivalence Temp (\xB0C)",
      boost: "Cheap Window Offset (+)",
      base_off: "Base Offset S1",
      expand: "Open Diagnostics Console",
      close: "Close",
      dhw_boost: "Hot Water Boost (Lux)",
      dhw_boost_active: "Lux Boost Active (Stop)"
    },
    dhw_panel: {
      title: "Hot Water (DHW)",
      current_top: "Current Temperature",
      expected_range: "Target range",
      comfort_mode: "Comfort Mode (Reg 47041)",
      comfort_short: "Profile",
      bt6_load: "Bottom (BT6)",
      normal_range: "Normal",
      mode_label: "Mode",
      mode_heat_pump: "Heat pump",
      mode_high_demand: "High demand (Lux)",
      history_tooltip: "Open temperature history",
      history_hint: "Tap to view temperature graph",
      ready_ok: "Ready \u2014 not blocked by heat pump",
      ready_compressor_only: "Ready \u2014 compressor only (immersion 0 kW)",
      blocked_prefix: "Blocked",
      sending: "Sending to NIBE...",
      debug_section_title: "Hot Water (DHW) Tank Diagnostics",
      blockers_title: "Heating Readiness & Blocking Rules",
      no_blockers_data: "Waiting for telemetry to check DHW rules.",
      chart_title: "Tank Temperature History (24h)",
      target_band: "Target Range",
      ha_history: "Full HA History Graphs",
      status_lux: "LUX Active",
      status_heating: "Heating DHW",
      status_standby: "Standby"
    },
    validation: {
      title: "Measurement Validation & Before/After",
      power_src: "Power source",
      thermal_src: "Thermal est.",
      flow_ok: "Flow / Pump OK",
      flow_wait: "Flow / Pump waiting",
      hm_check: "NIBE Heat Meter match",
      collecting: "Collecting 24h delta...",
      name_placeholder: "Snapshot name (e.g. Curve 3)",
      save_btn: "Save Snapshot",
      clear_btn: "Reset All",
      delete_btn: "Delete",
      select_label: "Compare with",
      progress_hint: "Run 24h read-only first, then click Save Snapshot (or turn on Smart Optimizer to auto-save).",
      before: "Baseline",
      after: "Current",
      delta: "Change",
      headline: "Weather-normalized change",
      headline_heating: "Heating / HDD (excl. DHW)",
      weather_ctx: "Avg BT1",
      weather_close: "Similar weather",
      weather_moderate: "Weather differs",
      weather_divergent: "Large temp gap",
      metrics: {
        avg_outdoor_c: "Avg Outdoor BT1 (\xB0C)",
        heating_el_kwh_per_hdd: "Heating kWh / HDD (excl. DHW)",
        el_kwh_per_hdd: "Total kWh / HDD (incl. DHW)",
        heating_cop_24h: "Heating COP 24h",
        dhw_cop_24h: "DHW COP 24h",
        cop_24h: "24h COP",
        avg_carnot_efficiency_pct: "Carnot Eff. %",
        immersion_el_kwh: "Immersion 24h kWh",
        dhw_el_kwh: "DHW Usage 24h (kWh)",
        cheap_share_pct: "G12w Off-Peak %",
        cost_per_kwh_th: "PLN / kWh th",
        starts_24h: "Starts 24h"
      }
    }
  },
  pl: {
    title_default: "Diagnostyka NIBE BA-SVM 10-200",
    status: {
      optimal: "Optymalnie",
      attention: "Sugerowana optymalizacja",
      immersion_active: "Grza\u0142ka aktywna!",
      hardware_alert: "Alert sprz\u0119towy",
      warming_up: "Oczekiwanie na dane"
    },
    modes: {
      space_heating: "Ogrzewanie CO",
      dhw: "Ciep\u0142a Woda (CWU)",
      defrost: "Odszranianie",
      immersion_only: "Tylko Grza\u0142ka",
      cooling: "Ch\u0142odzenie",
      idle: "Post\xF3j"
    },
    tabs: {
      temps: "Temperatury i Cykle",
      home_dhw: "Dom i CWU",
      cop_energy: "COP i Energia kWh",
      brain: "Stopniominuty i Hz"
    },
    kpi: {
      cop_now: "Chwilowe COP",
      cop_24h: "COP 24h",
      heating_24h: "CO 24h (pr\u0105d)",
      dhw_24h: "CWU 24h (pr\u0105d)",
      immersion_24h: "Grza\u0142ka 24h",
      delta_t: "Delta-T (Zasil.-Powr.)",
      cost_24h: "Koszt 24h",
      score: "Ocena"
    },
    temps: {
      home: "Dom",
      dhw: "Ciep\u0142a woda",
      heating: "Woda CO",
      target: "Cel"
    },
    telemetry: {
      title: "Telemetria i plik USB LOG.SET",
      ready: "Aktywne rejestry LOG.SET",
      bus_ok: "Magistrala RS485 OK",
      bus_high: "Magistrala RS485 przeci\u0105\u017Cona",
      enable_btn: "W\u0142\u0105cz encje NIBE",
      download_btn: "Pobierz LOG.SET",
      usb_hint: "Skopiuj LOG.SET na pendrive FAT32 -> Menu 7"
    },
    sections: {
      recommendations: "Optymalizacja konfiguracji NIBE",
      no_recs: "Brak wykrytych problem\xF3w konfiguracyjnych.",
      hardware: "Diagnostyka sprz\u0119towa i metryki dodatkowe",
      no_alerts: "Brak alarm\xF3w ani anomalii sprz\u0119towych.",
      recent_history: "Historia wykrytych problem\xF3w",
      resolved: "Zako\u0144czono",
      active: "Aktywny",
      optimizer: "Lokalny optymalizator G12w i PV"
    },
    metrics: {
      carnot: "Sprawno\u015B\u0107 Carnota",
      flow: "Przep\u0142yw / Pompa \u0142ad.",
      hot_gas: "Gor\u0105cy gaz BT14",
      evap_dep: "Spadek parownika",
      starts_24h: "Starty 24h (Suma)",
      defrosts_24h: "Defrosty 24h",
      dhw_decay: "Stygni\u0119cie CWU",
      g12w_cheap: "Udzia\u0142 taryfy taniej",
      cost_th: "Koszt 1 kWh ciep\u0142a",
      hdd_sig: "Ciep\u0142o / HDD",
      anode: "Anoda tytanowa (AA8)"
    },
    anode_states: {
      ok: "OK",
      fault: "B\u0141\u0104D!",
      reported: "Surowa",
      no_telemetry: "Brak 40074",
      no_alarm_166: "Brak alarmu 166"
    },
    controls: {
      master: "Inteligentny optymalizator (zapis NIBE)",
      immersion_guard: "Blokuj grza\u0142k\u0119 powy\u017Cej biwalencji",
      g12w_shift: "Przesuni\u0119cie G12w i nadwy\u017Cek PV",
      bivalence: "Temp. biwalentna (\xB0C)",
      boost: "Podbicie krzywej w tanim oknie (+)",
      base_off: "Bazowe przesuni\u0119cie S1",
      expand: "Otw\xF3rz konsol\u0119 diagnostyczn\u0105",
      close: "Zamknij",
      dhw_boost: "Szybkie grzanie CWU (Lux)",
      dhw_boost_active: "Grzanie CWU Lux (Wy\u0142\u0105cz)"
    },
    dhw_panel: {
      title: "Ciep\u0142a woda (CWU)",
      current_top: "Aktualna temperatura",
      expected_range: "Zakres trybu",
      comfort_mode: "Tryb komfortu (Reg 47041)",
      comfort_short: "Profil",
      bt6_load: "D\xF3\u0142 zasobnika (BT6)",
      normal_range: "Normalny",
      mode_label: "Tryb",
      mode_heat_pump: "Pompa ciep\u0142a",
      mode_high_demand: "Wysokie zapotrzebowanie (Lux)",
      history_tooltip: "Otw\xF3rz wykres historii temperatury",
      history_hint: "Kliknij, aby otworzy\u0107 wykres",
      ready_ok: "Gotowe \u2014 brak blokad pompy",
      ready_compressor_only: "Gotowe \u2014 tylko spr\u0119\u017Carka (grza\u0142ka 0 kW)",
      blocked_prefix: "Zablokowane",
      sending: "Wysy\u0142anie do NIBE...",
      debug_section_title: "Diagnostyka zasobnika CWU i blokad",
      blockers_title: "Gotowo\u015B\u0107 grzania i sprawdzenie blokad",
      no_blockers_data: "Oczekiwanie na telemetri\u0119 do sprawdzenia regu\u0142 CWU.",
      chart_title: "Wykres temperatury zasobnika (24h)",
      target_band: "Zakres docelowy",
      ha_history: "Pe\u0142na historia w Home Assistant",
      status_lux: "LUX Aktywny",
      status_heating: "Grzanie CWU",
      status_standby: "Czuwanie"
    },
    validation: {
      title: "Walidacja pomiaru i por\xF3wnanie Przed / Po",
      power_src: "\u0179r\xF3d\u0142o mocy",
      thermal_src: "Estymacja ciep\u0142a",
      flow_ok: "Przep\u0142yw / Pompa OK",
      flow_wait: "Oczekiwanie na przep\u0142yw",
      hm_check: "Zgodno\u015B\u0107 z licznikiem NIBE",
      collecting: "Zbieranie delty 24h...",
      name_placeholder: "Nazwa punktu (np. Krzywa 3)",
      save_btn: "Zapisz punkt",
      clear_btn: "Wyczy\u015B\u0107 wszystko",
      delete_btn: "Usu\u0144",
      select_label: "Por\xF3wnaj z",
      progress_hint: "Zbierz najpierw 24h bez zmian, potem kliknij Zapisz punkt (lub w\u0142\u0105cz Optymalizator, aby zapisa\u0142 si\u0119 automatycznie).",
      before: "Baseline",
      after: "Obecnie",
      delta: "Zmiana",
      headline: "Zmiana skorygowana o pogod\u0119",
      headline_heating: "CO / HDD (bez CWU)",
      weather_ctx: "\u015Ar. BT1",
      weather_close: "Zbli\u017Cona pogoda",
      weather_moderate: "R\xF3\u017Cnica pogody",
      weather_divergent: "Du\u017Ca r\xF3\u017Cnica temp.",
      metrics: {
        avg_outdoor_c: "\u015Ar. temp. zewn. BT1 (\xB0C)",
        heating_el_kwh_per_hdd: "CO kWh el. / HDD (bez CWU)",
        el_kwh_per_hdd: "\u0141\u0105cznie kWh / HDD (z CWU)",
        heating_cop_24h: "COP CO 24h",
        dhw_cop_24h: "COP CWU 24h",
        cop_24h: "COP 24h",
        avg_carnot_efficiency_pct: "Sprawno\u015B\u0107 Carnota %",
        immersion_el_kwh: "Grza\u0142ka 24h kWh",
        dhw_el_kwh: "Zu\u017Cycie CWU 24h (kWh)",
        cheap_share_pct: "Tania taryfa G12w %",
        cost_per_kwh_th: "PLN / kWh ciep\u0142a",
        starts_24h: "Starty 24h"
      }
    }
  }
};

// frontend/src/utils.js
function getLang(hass) {
  const code = String(hass?.language || "en").toLowerCase();
  return code.startsWith("pl") ? "pl" : "en";
}
function t(lang) {
  return I18N[lang] || I18N.en;
}
function fmtNum(val, decimals = 1, unit = "") {
  if (val === null || val === void 0 || Number.isNaN(Number(val))) {
    return "\u2014";
  }
  const str = Number(val).toFixed(decimals);
  return unit ? `${str} ${unit}` : str;
}
function escapeHtml(str) {
  return String(str ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}
function discoverDiagnosticEntity(hass) {
  if (!hass?.states) return null;
  for (const eid of Object.keys(hass.states)) {
    if (eid.startsWith("sensor.") && eid.endsWith("_diagnostic_summary")) {
      return eid;
    }
  }
  return null;
}
function findCompanionEntities(hass, summaryEntityId) {
  if (!hass?.states || !summaryEntityId) return {};
  const summaryState = hass.states[summaryEntityId];
  const companionMap = summaryState?.attributes?.companion_entities || {};
  const base = summaryEntityId.replace(/^sensor\./, "").replace(/_diagnostic_summary$/, "");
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
    saveBaselineButton: find("button", "save_baseline_snapshot")
  };
}
function downloadLogSetFile(content) {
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

// frontend/src/dhw-panel.js
var HISTORY_ICON = `<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M3 3v18h18"/><path d="M7 14l4-4 3 3 5-6"/></svg>`;
function polar(cx, cy, r, deg) {
  const rad = deg * Math.PI / 180;
  return {
    x: cx + r * Math.cos(rad),
    y: cy + r * Math.sin(rad)
  };
}
function arcPath(cx, cy, r, startDeg, endDeg) {
  const sweep = Math.max(0.5, endDeg - startDeg);
  const s = polar(cx, cy, r, startDeg);
  const e = polar(cx, cy, r, startDeg + sweep);
  const large = sweep > 180 ? 1 : 0;
  return `M ${s.x.toFixed(1)} ${s.y.toFixed(1)} A ${r} ${r} 0 ${large} 1 ${e.x.toFixed(1)} ${e.y.toFixed(1)}`;
}
function renderDhwMicroDashboard({ attrs, hass, lang, tr, dhwPending = false }) {
  const dp = tr.dhw_panel;
  const live = attrs.live || {};
  const dhw = attrs.dhw_boost || {};
  const tiles = attrs.tile_entities || {};
  const whEid = dhw.water_heater_entity_id || (dhw.kind === "water_heater" ? dhw.entity_id : null);
  const whState = whEid ? hass?.states?.[whEid] : null;
  const whAttrs = whState?.attributes || {};
  const comfortEid = dhw.comfort_select_entity_id || (dhw.kind === "select" ? dhw.entity_id : null);
  const comfortState = comfortEid ? hass?.states?.[comfortEid] : null;
  const comfortMode = comfortState?.state ?? dhw.comfort_mode ?? "";
  const targetLow = whAttrs.target_temp_low ?? dhw.target_temp_low ?? null;
  const targetHigh = whAttrs.target_temp_high ?? dhw.target_temp_high ?? null;
  const bt7Temp = live.bt7_hw_top ?? whAttrs.current_temperature ?? dhw.current_temperature ?? null;
  const bt6Temp = live.bt6_hw_load ?? null;
  const dialTemp = bt7Temp ?? bt6Temp;
  const showBt6Sub = bt7Temp != null && bt6Temp != null && Math.abs(bt7Temp - bt6Temp) >= 1.5;
  const isLuxActive = dhw.kind === "water_heater" ? String(whState?.state || dhw.mode || "").toLowerCase() === "high_demand" : dhw.kind === "select" ? String(comfortMode).toUpperCase() === "LUXURY" : Boolean(dhw.active);
  const blockers = Array.isArray(dhw.blockers) ? dhw.blockers : [];
  const blockedItems = blockers.filter((b) => b.status === "blocked");
  const immersionWarn = blockers.find((b) => b.id === "immersion_limit" && b.status === "warning");
  const historyEntity = dhw.bt7_entity_id || tiles.dhw || whEid || "";
  const isHeatingDhw = live.mode === "dhw";
  const scaleMin = 25;
  const scaleSpan = 40;
  const startAngle = 135;
  const totalSweep = 270;
  const toAngle = (val) => {
    const clamped = Math.max(0, Math.min(1, (Number(val) - scaleMin) / scaleSpan));
    return startAngle + clamped * totalSweep;
  };
  const cx = 120;
  const cy = 114;
  const radius = 86;
  const trackD = arcPath(cx, cy, radius, startAngle, startAngle + totalSweep);
  const luxTarget = immersionWarn ? 55 : 60;
  let activeArcD = "";
  if (isLuxActive) {
    const arcStartVal = targetLow != null ? targetLow : targetHigh != null ? targetHigh : scaleMin;
    const a1 = toAngle(arcStartVal);
    const a2 = Math.max(a1 + 4, toAngle(luxTarget));
    activeArcD = arcPath(cx, cy, radius, a1, a2);
  } else if (targetLow != null && targetHigh != null) {
    const a1 = toAngle(Math.min(targetLow, targetHigh));
    const a2 = Math.max(a1 + 4, toAngle(Math.max(targetLow, targetHigh)));
    activeArcD = arcPath(cx, cy, radius, a1, a2);
  } else if (dialTemp != null) {
    activeArcD = arcPath(cx, cy, radius, startAngle, Math.max(startAngle + 4, toAngle(dialTemp)));
  }
  const knobPos = dialTemp != null ? polar(cx, cy, radius, toAngle(dialTemp)) : null;
  const centerStatus = isLuxActive ? dp.status_lux : isHeatingDhw ? dp.status_heating : dp.status_standby;
  const normalRangeStr = targetLow != null && targetHigh != null ? `${fmtNum(targetLow, 0)}\u2013${fmtNum(targetHigh, 0)}` : null;
  const rangeStr = isLuxActive ? `~${luxTarget}` : normalRangeStr || fmtNum(bt7Temp, 1);
  const subProfileText = isLuxActive && normalRangeStr ? `${dp.normal_range}: ${normalRangeStr} \xB0C` : comfortMode ? `${dp.comfort_short}: ${comfortMode}` : "";
  let pillClass = "ok";
  let pillText = dp.ready_ok;
  if (blockedItems.length) {
    pillClass = "blocked";
    const first = blockedItems[0];
    const reason = lang === "pl" ? first.detail_pl || first.label_pl : first.detail_en || first.label_en;
    pillText = `${dp.blocked_prefix}: ${reason}`;
  } else if (immersionWarn) {
    pillClass = "warning";
    pillText = dp.ready_compressor_only;
  }
  const boostLabel = dhwPending ? dp.sending : isLuxActive ? tr.controls.dhw_boost_active : tr.controls.dhw_boost;
  const boostBtnHtml = dhw.entity_id ? `<button class="nd-btn lux full-width ${isLuxActive ? "active" : ""}" data-action="dhw-boost" data-entity="${escapeHtml(dhw.entity_id)}" data-kind="${escapeHtml(dhw.kind || "water_heater")}" data-active="${isLuxActive ? "true" : "false"}" ${dhwPending ? "disabled" : ""}>${escapeHtml(boostLabel)}</button>` : "";
  const historyAttrs = historyEntity ? `clickable" data-more-info="${escapeHtml(historyEntity)}" title="${escapeHtml(dp.history_tooltip)}"` : `"`;
  return `
    <div class="modal-backdrop" data-action="close-dhw-modal">
      <div class="modal-card dhw-modal" onclick="event.stopPropagation()">
        <div class="header" style="margin-bottom:4px;">
          <div class="title-wrap">
            <div class="title">${escapeHtml(dp.title)}</div>
          </div>
          <div class="btn-row" style="align-items:center;gap:6px;">
            ${historyEntity ? `<button class="icon-btn" data-more-info="${escapeHtml(historyEntity)}" title="${escapeHtml(dp.history_tooltip)}" aria-label="${escapeHtml(dp.history_tooltip)}">${HISTORY_ICON}</button>` : ""}
            <button class="icon-btn" data-action="close-dhw-modal" aria-label="${escapeHtml(tr.controls.close)}">\u2715</button>
          </div>
        </div>

        <div class="dhw-top-temp ${historyAttrs}>
          <div class="kpi-label">${escapeHtml(dp.current_top)}</div>
          <div class="dhw-top-temp-val">${fmtNum(bt7Temp, 1, "\xB0C")}</div>
          ${showBt6Sub ? `<div class="kpi-sub">${escapeHtml(dp.bt6_load)}: ${fmtNum(bt6Temp, 1, "\xB0C")}</div>` : ""}
        </div>

        <div class="dhw-dial-wrap">
          <svg class="dhw-dial-svg" viewBox="0 0 240 212" aria-label="${escapeHtml(dp.title)}">
            <path d="${trackD}" fill="none" stroke="rgba(148, 163, 184, 0.22)" stroke-width="15" stroke-linecap="round" />
            ${activeArcD ? `<path d="${activeArcD}" fill="none" stroke="${isLuxActive ? "#f59e0b" : "#b45309"}" stroke-width="15" stroke-linecap="round" />` : ""}
            ${knobPos ? `<circle cx="${knobPos.x.toFixed(1)}" cy="${knobPos.y.toFixed(1)}" r="7.5" fill="#ffffff" stroke="${isLuxActive ? "#f59e0b" : "#d97706"}" stroke-width="3" />` : ""}
          </svg>
          <div class="dhw-dial-center ${historyAttrs}>
            <div class="dhw-dial-status">${escapeHtml(centerStatus)}</div>
            <div class="dhw-dial-range">${escapeHtml(rangeStr)}<span class="kpi-unit">\xB0C</span></div>
            ${subProfileText ? `<div class="dhw-dial-profile">${escapeHtml(subProfileText)}</div>` : ""}
          </div>
        </div>

        ${boostBtnHtml ? `<div style="margin-bottom:8px;">${boostBtnHtml}</div>` : ""}
        <div class="dhw-status-pill ${pillClass}">
          <span class="blocker-dot ${pillClass}" style="margin-top:0;"></span>
          <span>${escapeHtml(pillText)}</span>
        </div>
      </div>
    </div>
  `;
}

// frontend/src/charts.js
function buildPolyline(points, width, height, pad, minVal, maxVal, accessor) {
  const span = Math.max(1e-3, maxVal - minVal);
  const usableW = width - pad * 2;
  const usableH = height - pad * 2;
  const coords = [];
  points.forEach((pt, idx) => {
    const val = accessor(pt);
    if (val === null || val === void 0 || Number.isNaN(Number(val))) return;
    const x = pad + (points.length > 1 ? idx / (points.length - 1) * usableW : usableW / 2);
    const y = pad + usableH - (Number(val) - minVal) / span * usableH;
    coords.push(`${x.toFixed(1)},${y.toFixed(1)}`);
  });
  return coords.join(" ");
}
function renderTimeTicks(points, width, height, pad) {
  if (!points.length) return "";
  const idxs = [0, Math.floor(points.length / 2), points.length - 1];
  const unique = [...new Set(idxs)];
  const usableW = width - pad * 2;
  return unique.map((i) => {
    const ts = points[i]?.ts;
    if (!ts) return "";
    const d = new Date(ts * 1e3);
    const lbl = `${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}`;
    const x = pad + (points.length > 1 ? i / (points.length - 1) * usableW : usableW / 2);
    return `<text x="${x.toFixed(1)}" y="${height - 2}" font-size="9" fill="#94a3b8" text-anchor="middle">${lbl}</text>`;
  }).join("");
}
function renderCheapShading(points, width, height, pad) {
  if (points.length < 2) return "";
  const usableW = width - pad * 2;
  const stepW = usableW / Math.max(1, points.length - 1);
  return points.map((pt, idx) => {
    if (!pt.cheap) return "";
    const x = pad + idx * stepW;
    return `<rect x="${x.toFixed(1)}" y="${pad}" width="${(stepW + 0.6).toFixed(1)}" height="${height - pad * 2}" fill="rgba(16, 185, 129, 0.08)"/>`;
  }).join("");
}
function renderDiagnosticChart(history, tab, tr) {
  const width = 640;
  const height = 185;
  const pad = 18;
  const pts = Array.isArray(history) ? history : [];
  if (!pts.length) {
    return `<div class="chart-box"><div style="padding:24px;text-align:center;font-size:12px;color:var(--nd-muted)">${escapeHtml(tr.status.warming_up)}</div></div>`;
  }
  const cheapBg = renderCheapShading(pts, width, height, pad);
  const timeTicks = renderTimeTicks(pts, width, height, pad);
  if (tab === "cop_energy") {
    const cops = pts.map((p) => p.cop).filter((v) => v !== null && v !== void 0);
    const minC = 0;
    const maxC = Math.max(6, ...cops.length ? cops : [5]);
    const copLine = buildPolyline(pts, width, height, pad, minC, maxC, (p) => p.cop);
    const elVals = pts.map((p) => p.el_kw).filter((v) => v !== null && v !== void 0);
    const maxEl = Math.max(4, ...elVals.length ? elVals : [3]);
    const elLine = buildPolyline(pts, width, height, pad, 0, maxEl, (p) => p.el_kw);
    const addLine = buildPolyline(pts, width, height, pad, 0, maxEl, (p) => p.add_kw);
    return `
      <div class="chart-box">
        <svg viewBox="0 0 ${width} ${height}" width="100%" preserveAspectRatio="none">
          ${cheapBg}
          <line x1="${pad}" y1="${height - pad}" x2="${width - pad}" y2="${height - pad}" stroke="rgba(148,163,184,0.25)"/>
          ${copLine ? `<polyline fill="none" stroke="#10b981" stroke-width="2.2" points="${copLine}"/>` : ""}
          ${elLine ? `<polyline fill="none" stroke="#f59e0b" stroke-width="1.6" stroke-dasharray="4 3" points="${elLine}"/>` : ""}
          ${addLine ? `<polyline fill="none" stroke="#ef4444" stroke-width="1.8" points="${addLine}"/>` : ""}
          ${timeTicks}
        </svg>
        <div class="chart-legend">
          <span><span class="dot" style="background:#10b981"></span>COP (0\u2013${fmtNum(maxC, 0)})</span>
          <span><span class="dot" style="background:#f59e0b"></span>El. kW</span>
          <span><span class="dot" style="background:#ef4444"></span>Immersion kW</span>
          <span><span class="dot" style="background:rgba(16,185,129,0.45)"></span>G12w Off-Peak</span>
        </div>
      </div>
    `;
  }
  if (tab === "brain") {
    const dms = pts.map((p) => p.dm).filter((v) => v !== null && v !== void 0);
    const minDm = Math.min(-500, ...dms.length ? dms : [-200]);
    const maxDm = Math.max(100, ...dms.length ? dms : [50]);
    const dmLine = buildPolyline(pts, width, height, pad, minDm, maxDm, (p) => p.dm);
    const hzLine = buildPolyline(pts, width, height, pad, 0, 110, (p) => p.freq);
    return `
      <div class="chart-box">
        <svg viewBox="0 0 ${width} ${height}" width="100%" preserveAspectRatio="none">
          ${cheapBg}
          <line x1="${pad}" y1="${height - pad}" x2="${width - pad}" y2="${height - pad}" stroke="rgba(148,163,184,0.25)"/>
          ${dmLine ? `<polyline fill="none" stroke="#8b5cf6" stroke-width="2.0" points="${dmLine}"/>` : ""}
          ${hzLine ? `<polyline fill="none" stroke="#06b6d4" stroke-width="1.8" points="${hzLine}"/>` : ""}
          ${timeTicks}
        </svg>
        <div class="chart-legend">
          <span><span class="dot" style="background:#8b5cf6"></span>Degree Minutes (DM)</span>
          <span><span class="dot" style="background:#06b6d4"></span>Compressor Hz (0\u2013110)</span>
        </div>
      </div>
    `;
  }
  if (tab === "home_dhw") {
    const allT2 = [];
    pts.forEach((p) => {
      [p.room, p.bt7, p.bt6, p.bt1].forEach((v) => {
        if (v !== null && v !== void 0) allT2.push(Number(v));
      });
    });
    const minT2 = Math.min(-5, ...allT2.length ? allT2 : [0]) - 2;
    const maxT2 = Math.max(55, ...allT2.length ? allT2 : [50]) + 2;
    const roomLine = buildPolyline(pts, width, height, pad, minT2, maxT2, (p) => p.room);
    const bt7Line2 = buildPolyline(pts, width, height, pad, minT2, maxT2, (p) => p.bt7);
    const bt6Line = buildPolyline(pts, width, height, pad, minT2, maxT2, (p) => p.bt6);
    const bt1Line2 = buildPolyline(pts, width, height, pad, minT2, maxT2, (p) => p.bt1);
    return `
      <div class="chart-box">
        <svg viewBox="0 0 ${width} ${height}" width="100%" preserveAspectRatio="none">
          ${cheapBg}
          ${bt1Line2 ? `<polyline fill="none" stroke="#94a3b8" stroke-width="1.4" stroke-dasharray="3 3" points="${bt1Line2}"/>` : ""}
          ${roomLine ? `<polyline fill="none" stroke="#10b981" stroke-width="2.2" points="${roomLine}"/>` : ""}
          ${bt7Line2 ? `<polyline fill="none" stroke="#f59e0b" stroke-width="2.0" points="${bt7Line2}"/>` : ""}
          ${bt6Line ? `<polyline fill="none" stroke="#f97316" stroke-width="1.6" stroke-dasharray="4 2" points="${bt6Line}"/>` : ""}
          ${timeTicks}
        </svg>
        <div class="chart-legend">
          <span><span class="dot" style="background:#10b981"></span>Home Room</span>
          <span><span class="dot" style="background:#f59e0b"></span>BT7 HW Top</span>
          <span><span class="dot" style="background:#f97316"></span>BT6 HW Load</span>
          <span><span class="dot" style="background:#94a3b8"></span>BT1 Outdoor</span>
        </div>
      </div>
    `;
  }
  const allT = [];
  pts.forEach((p) => {
    [p.bt1, p.bt2, p.bt3, p.calc_s1, p.bt7].forEach((v) => {
      if (v !== null && v !== void 0) allT.push(Number(v));
    });
  });
  const minT = Math.min(-10, ...allT.length ? allT : [0]) - 2;
  const maxT = Math.max(55, ...allT.length ? allT : [50]) + 2;
  const bt1Line = buildPolyline(pts, width, height, pad, minT, maxT, (p) => p.bt1);
  const calcLine = buildPolyline(pts, width, height, pad, minT, maxT, (p) => p.calc_s1);
  const bt2Line = buildPolyline(pts, width, height, pad, minT, maxT, (p) => p.bt2);
  const bt3Line = buildPolyline(pts, width, height, pad, minT, maxT, (p) => p.bt3);
  const bt7Line = buildPolyline(pts, width, height, pad, minT, maxT, (p) => p.bt7);
  const usableW = width - pad * 2;
  const barW = usableW / Math.max(1, pts.length);
  const modeStrip = pts.map((p, i) => {
    const col = MODE_COLORS[p.mode] || MODE_COLORS.idle;
    return `<rect x="${(pad + i * barW).toFixed(1)}" y="4" width="${(barW + 0.5).toFixed(1)}" height="5" fill="${col}" opacity="0.85"/>`;
  }).join("");
  return `
    <div class="chart-box">
      <svg viewBox="0 0 ${width} ${height}" width="100%" preserveAspectRatio="none">
        ${modeStrip}
        ${cheapBg}
        ${bt1Line ? `<polyline fill="none" stroke="#94a3b8" stroke-width="1.4" stroke-dasharray="3 3" points="${bt1Line}"/>` : ""}
        ${calcLine ? `<polyline fill="none" stroke="#06b6d4" stroke-width="1.5" stroke-dasharray="4 2" points="${calcLine}"/>` : ""}
        ${bt2Line ? `<polyline fill="none" stroke="#ef4444" stroke-width="2.0" points="${bt2Line}"/>` : ""}
        ${bt3Line ? `<polyline fill="none" stroke="#3b82f6" stroke-width="1.8" points="${bt3Line}"/>` : ""}
        ${bt7Line ? `<polyline fill="none" stroke="#f59e0b" stroke-width="1.8" points="${bt7Line}"/>` : ""}
        ${timeTicks}
      </svg>
      <div class="chart-legend">
        <span><span class="dot" style="background:#ef4444"></span>Supply (BT2/BT12)</span>
        <span><span class="dot" style="background:#3b82f6"></span>Return (BT3)</span>
        <span><span class="dot" style="background:#06b6d4"></span>Calc S1</span>
        <span><span class="dot" style="background:#f59e0b"></span>BT7 HW Top</span>
        <span><span class="dot" style="background:#94a3b8"></span>BT1 Outdoor</span>
      </div>
    </div>
  `;
}
function renderDhwTankChart(history, targetLow, targetHigh, tr) {
  const width = 640;
  const height = 175;
  const pad = 18;
  const pts = Array.isArray(history) ? history : [];
  if (!pts.length) {
    return `<div class="chart-box"><div style="padding:20px;text-align:center;font-size:12px;color:var(--nd-muted)">${escapeHtml(tr.status.warming_up)}</div></div>`;
  }
  const allT = [];
  pts.forEach((p) => {
    [p.bt7, p.bt6].forEach((v) => {
      if (v !== null && v !== void 0) allT.push(Number(v));
    });
  });
  if (targetLow != null) allT.push(Number(targetLow));
  if (targetHigh != null) allT.push(Number(targetHigh));
  const minT = Math.min(30, ...allT.length ? allT : [35]) - 2;
  const maxT = Math.max(60, ...allT.length ? allT : [55]) + 2;
  const span = Math.max(1e-3, maxT - minT);
  const usableH = height - pad * 2;
  const usableW = width - pad * 2;
  const toY = (val) => pad + usableH - (Number(val) - minT) / span * usableH;
  const cheapBg = renderCheapShading(pts, width, height, pad);
  const timeTicks = renderTimeTicks(pts, width, height, pad);
  const bt7Line = buildPolyline(pts, width, height, pad, minT, maxT, (p) => p.bt7);
  const bt6Line = buildPolyline(pts, width, height, pad, minT, maxT, (p) => p.bt6);
  let targetBand = "";
  if (targetLow != null && targetHigh != null) {
    const yHigh = toY(targetHigh);
    const yLow = toY(targetLow);
    const bandTop = Math.min(yHigh, yLow);
    const bandH = Math.max(2, Math.abs(yLow - yHigh));
    targetBand = `
      <rect x="${pad}" y="${bandTop.toFixed(1)}" width="${usableW}" height="${bandH.toFixed(1)}" fill="rgba(16, 185, 129, 0.14)" />
      <line x1="${pad}" y1="${yHigh.toFixed(1)}" x2="${width - pad}" y2="${yHigh.toFixed(1)}" stroke="rgba(16, 185, 129, 0.55)" stroke-dasharray="4 3" stroke-width="1" />
      <line x1="${pad}" y1="${yLow.toFixed(1)}" x2="${width - pad}" y2="${yLow.toFixed(1)}" stroke="rgba(16, 185, 129, 0.55)" stroke-dasharray="4 3" stroke-width="1" />
      <text x="${width - pad - 4}" y="${(yHigh - 3).toFixed(1)}" font-size="9" fill="#10b981" text-anchor="end">${fmtNum(targetHigh, 1)} \xB0C</text>
      <text x="${width - pad - 4}" y="${(yLow + 10).toFixed(1)}" font-size="9" fill="#10b981" text-anchor="end">${fmtNum(targetLow, 1)} \xB0C</text>
    `;
  }
  return `
    <div class="chart-box" style="margin-bottom:10px;">
      <svg viewBox="0 0 ${width} ${height}" width="100%" preserveAspectRatio="none">
        ${cheapBg}
        ${targetBand}
        <line x1="${pad}" y1="${height - pad}" x2="${width - pad}" y2="${height - pad}" stroke="rgba(148,163,184,0.25)"/>
        ${bt7Line ? `<polyline fill="none" stroke="#f59e0b" stroke-width="2.2" points="${bt7Line}"/>` : ""}
        ${bt6Line ? `<polyline fill="none" stroke="#f97316" stroke-width="1.6" stroke-dasharray="4 2" points="${bt6Line}"/>` : ""}
        ${timeTicks}
      </svg>
      <div class="chart-legend">
        <span><span class="dot" style="background:#f59e0b"></span>BT7 HW Top</span>
        <span><span class="dot" style="background:#f97316"></span>BT6 HW Load</span>
        ${targetLow != null && targetHigh != null ? `<span><span class="dot" style="background:rgba(16,185,129,0.55)"></span>${escapeHtml(tr.dhw_panel?.target_band || "Target Band")}</span>` : ""}
        <span><span class="dot" style="background:rgba(16,185,129,0.25)"></span>G12w Off-Peak</span>
      </div>
    </div>
  `;
}

// frontend/src/diagnostics-panel.js
function renderDiagnosticsPanel({
  attrs,
  companions,
  hass,
  lang,
  tr,
  activeTab
}) {
  const live = attrs.live || {};
  const e24 = attrs.energy_24h || {};
  const cycles = attrs.cycles_24h || {};
  const extra = attrs.extra_metrics || {};
  const ready = attrs.telemetry_readiness || {};
  const recs = Array.isArray(attrs.recommendations) ? attrs.recommendations : [];
  const alerts = Array.isArray(attrs.hardware_alerts) ? attrs.hardware_alerts : [];
  const problemHistory = Array.isArray(attrs.problem_history) ? attrs.problem_history.slice(-10).reverse() : [];
  const opt = attrs.optimizer || {};
  const cal = attrs.calibration || {};
  const comp = attrs.baseline_comparison || null;
  const savedBaselines = Array.isArray(attrs.saved_baselines) ? attrs.saved_baselines : [];
  const selectedBaselineId = attrs.selected_baseline_id || comp?.baseline_id || (savedBaselines[0]?.id ?? "");
  const dhw = attrs.dhw_boost || {};
  const dhwBlockers = Array.isArray(dhw.blockers) ? dhw.blockers : [];
  const dp = tr.dhw_panel || {};
  const busHealthy = !ready.bus_saturated;
  const logSetCount = ready.log_set_enabled ?? 0;
  const logSetTotal = ready.log_set_total ?? 20;
  const renderValidationSection = () => {
    const val = tr.validation;
    const hmText = cal.agreement_pct != null ? `${fmtNum(cal.agreement_pct, 0, "%")} (${fmtNum(cal.calculated_th_kwh, 1)} / ${fmtNum(cal.nibe_hm_th_kwh, 1)} kWh)` : val.collecting;
    const compRows = comp?.metrics ? Object.values(comp.metrics).filter((m) => m.baseline != null || m.current != null).map((m) => {
      const label = val.metrics[m.key] || m.key;
      const dec = m.key === "starts_24h" ? 0 : m.key.includes("pct") || m.key === "avg_outdoor_c" ? 1 : 2;
      const unit = m.key === "avg_outdoor_c" ? " \xB0C" : "";
      const dStr = m.delta == null ? "\u2014" : `${m.delta > 0 ? "+" : ""}${Number(m.delta).toFixed(dec)}${unit}${m.pct_change != null ? ` (${m.pct_change > 0 ? "+" : ""}${m.pct_change}%)` : ""}`;
      const cls = m.improved === true ? "delta-good" : m.improved === false ? "delta-bad" : "";
      return `<tr><td>${escapeHtml(label)}</td><td>${fmtNum(m.baseline, dec, unit.trim())}</td><td>${fmtNum(m.current, dec, unit.trim())}</td><td class="${cls}">${escapeHtml(dStr)}</td></tr>`;
    }).join("") : "";
    const rangeTxt = (lo, hi) => lo != null && hi != null ? ` [${fmtNum(lo, 1)}..${fmtNum(hi, 1)}\xB0C]` : "";
    const matchBadge = comp?.weather_match === "close" ? `<span class="delta-good">${escapeHtml(val.weather_close)}</span>` : comp?.weather_match === "moderate" ? `<span style="color:var(--nd-amber);font-weight:700;">${escapeHtml(val.weather_moderate)}</span>` : comp?.weather_match === "divergent" ? `<span class="delta-bad">${escapeHtml(val.weather_divergent)}</span>` : "";
    const baselineSelectHtml = savedBaselines.length ? `
        <div class="baseline-bar">
          <span style="font-size:12px;color:var(--nd-muted);">${escapeHtml(val.select_label)}:</span>
          <select class="nd-select" id="nd-baseline-select">
            ${savedBaselines.map((b) => {
      const label = `${b.name || b.id} (${fmtNum(b.avg_outdoor_c, 1, "\xB0C")}, COP ${fmtNum(b.cop_24h, 2)})`;
      return `<option value="${escapeHtml(b.id)}" ${b.id === selectedBaselineId ? "selected" : ""}>${escapeHtml(label)}</option>`;
    }).join("")}
          </select>
          <button class="nd-btn" data-action="delete-baseline" data-baseline-id="${escapeHtml(selectedBaselineId)}">${escapeHtml(val.delete_btn)}</button>
          ${savedBaselines.length > 1 ? `<button class="nd-btn" data-action="clear-baseline">${escapeHtml(val.clear_btn)}</button>` : ""}
        </div>
      ` : "";
    return `
      <div class="section-title">${escapeHtml(val.title)}</div>
      <div class="chart-box">
        <div class="banner" style="margin-bottom:8px;">
          <div class="banner-info">
            <span>${escapeHtml(val.power_src)}: <strong>${escapeHtml(cal.power_source || live.power_source || "\u2014")}</strong></span>
            \xB7 <span>${escapeHtml(val.thermal_src)}: <strong>${escapeHtml(cal.thermal_source || live.thermal_source || "\u2014")}</strong></span>
            \xB7 <span style="color:${cal.flow_sensor_ok ? "var(--nd-accent)" : "var(--nd-muted)"}">${escapeHtml(cal.flow_sensor_ok ? val.flow_ok : val.flow_wait)}</span>
            <div>${escapeHtml(val.hm_check)}: <strong>${escapeHtml(hmText)}</strong></div>
          </div>
        </div>
        <div class="baseline-bar">
          <input type="text" id="nd-baseline-name" class="nd-text-input" placeholder="${escapeHtml(val.name_placeholder)}" maxlength="48" />
          <button class="nd-btn primary" data-action="save-baseline" data-entity="${escapeHtml(companions.saveBaselineButton?.entity_id || "")}">${escapeHtml(val.save_btn)}</button>
        </div>
        ${baselineSelectHtml}
        ${comp ? `
          <div style="font-size:12px;display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px;margin-bottom:4px;">
            <span>${escapeHtml(val.weather_ctx)}: ${fmtNum(comp.baseline_outdoor_c, 1, "\xB0C")}${escapeHtml(rangeTxt(comp.baseline_min_outdoor_c, comp.baseline_max_outdoor_c))} (${fmtNum(comp.baseline_sample_hours, 1, "h")}) \u2192 ${fmtNum(comp.current_outdoor_c, 1, "\xB0C")}${escapeHtml(rangeTxt(comp.current_min_outdoor_c, comp.current_max_outdoor_c))} (${fmtNum(comp.current_sample_hours, 1, "h")})${matchBadge ? ` \xB7 ${matchBadge}` : ""}</span>
            ${comp.headline_savings_pct != null ? `<span>${escapeHtml(comp.headline_basis === "heating_el_kwh_per_hdd" ? val.headline_heating : val.headline)}: <strong class="${comp.headline_savings_pct >= 0 ? "delta-good" : "delta-bad"}">${comp.headline_savings_pct > 0 ? "-" : "+"}${Math.abs(comp.headline_savings_pct).toFixed(1)}%</strong></span>` : ""}
          </div>
          <table class="cmp-table">
            <thead><tr><th></th><th>${escapeHtml(comp.baseline_name || val.before)}</th><th>${escapeHtml(val.after)}</th><th>${escapeHtml(val.delta)}</th></tr></thead>
            <tbody>${compRows}</tbody>
          </table>
        ` : `<div style="font-size:12px;color:var(--nd-muted);">${escapeHtml(val.progress_hint)} (${fmtNum(e24.sample_hours ?? 0, 1, "h")} / 24h)</div>`}
      </div>
    `;
  };
  const renderSwitch = (entity, label, actionId, isOn) => {
    if (!entity) return "";
    return `
      <div class="control-row">
        <span>${escapeHtml(label)}</span>
        <button class="toggle ${isOn ? "on" : ""}" data-action="toggle" data-entity="${escapeHtml(entity.entity_id)}" aria-label="${escapeHtml(label)}"></button>
      </div>
    `;
  };
  const renderNumber = (entity, label, val, min, max, step) => {
    if (!entity) return "";
    return `
      <div class="control-row">
        <span>${escapeHtml(label)}</span>
        <input type="number" class="nd-num" data-entity="${escapeHtml(entity.entity_id)}" value="${escapeHtml(val)}" min="${min}" max="${max}" step="${step}" style="width:76px;background:var(--nd-surface);color:var(--nd-text);border:1px solid var(--nd-border);border-radius:6px;padding:4px 6px;font-size:12px;" />
      </div>
    `;
  };
  return `
    <div class="banner">
      <div class="banner-info">
        <strong>${escapeHtml(tr.telemetry.title)}</strong>: ${logSetCount}/${logSetTotal} ${escapeHtml(tr.telemetry.ready)}
        \xB7 <span style="color:${busHealthy ? "var(--nd-accent)" : "var(--nd-amber)"}">${escapeHtml(busHealthy ? tr.telemetry.bus_ok : tr.telemetry.bus_high)} (${ready.total_enabled_entities ?? 0})</span>
        <div style="color:var(--nd-muted);font-size:11px;">${escapeHtml(tr.telemetry.usb_hint)}</div>
      </div>
      <div class="btn-row">
        ${companions.enableButton ? `<button class="nd-btn" data-action="press" data-entity="${escapeHtml(companions.enableButton.entity_id)}">${escapeHtml(tr.telemetry.enable_btn)}</button>` : ""}
        <button class="nd-btn primary" data-action="download-logset">${escapeHtml(tr.telemetry.download_btn)}</button>
      </div>
    </div>

    <div class="tabs">
      <button class="tab ${activeTab === "temps" ? "active" : ""}" data-action="tab" data-tab="temps">${escapeHtml(tr.tabs.temps)}</button>
      <button class="tab ${activeTab === "home_dhw" ? "active" : ""}" data-action="tab" data-tab="home_dhw">${escapeHtml(tr.tabs.home_dhw)}</button>
      <button class="tab ${activeTab === "cop_energy" ? "active" : ""}" data-action="tab" data-tab="cop_energy">${escapeHtml(tr.tabs.cop_energy)}</button>
      <button class="tab ${activeTab === "brain" ? "active" : ""}" data-action="tab" data-tab="brain">${escapeHtml(tr.tabs.brain)}</button>
    </div>

    ${renderDiagnosticChart(attrs.history_24h, activeTab, tr)}

    ${renderValidationSection()}

    <div class="section-title">${escapeHtml(tr.sections.recommendations)} (${recs.length})</div>
    ${recs.length ? recs.map((r) => {
    const title = lang === "pl" ? r.title_pl || r.title_en : r.title_en;
    const detail = lang === "pl" ? r.detail_pl || r.detail_en : r.detail_en;
    return `
                <div class="finding ${escapeHtml(r.severity || "info")}">
                  <div class="finding-head">
                    <span>${escapeHtml(title)}</span>
                    <span class="finding-meta">${escapeHtml(r.menu_ref || "")} \xB7 Reg ${escapeHtml(r.register || "")}</span>
                  </div>
                  <div class="finding-body">${escapeHtml(detail)}</div>
                </div>
              `;
  }).join("") : `<div class="finding info"><div class="finding-body">${escapeHtml(tr.sections.no_recs)}</div></div>`}

    <div class="section-title">${escapeHtml(tr.sections.hardware)}</div>
    ${alerts.length ? alerts.map((a) => {
    const title = lang === "pl" ? a.title_pl || a.title_en : a.title_en;
    const detail = lang === "pl" ? a.detail_pl || a.detail_en : a.detail_en;
    return `
                <div class="finding critical">
                  <div class="finding-head">
                    <span>${escapeHtml(title)}</span>
                    <span class="finding-meta">Reg ${escapeHtml(a.register || "")}</span>
                  </div>
                  <div class="finding-body">${escapeHtml(detail)}</div>
                </div>
              `;
  }).join("") : `<div class="finding info"><div class="finding-body">${escapeHtml(tr.sections.no_alerts)}</div></div>`}

    ${problemHistory.length ? `
          <div class="section-title">${escapeHtml(tr.sections.recent_history)} (${problemHistory.length})</div>
          ${problemHistory.map((item) => {
    const title = lang === "pl" ? item.title_pl || item.title_en : item.title_en || item.title_pl;
    const detail = lang === "pl" ? item.detail_pl || item.detail_en : item.detail_en || item.detail_pl;
    const dt = item.ts ? new Date(item.ts * 1e3) : null;
    const timeStr = dt ? `${String(dt.getHours()).padStart(2, "0")}:${String(dt.getMinutes()).padStart(2, "0")}` : "\u2014";
    const isResolved = Boolean(item.resolved_at);
    const badge = isResolved ? tr.sections.resolved : tr.sections.active;
    const metaParts = [timeStr, badge];
    if (item.menu_ref) metaParts.push(item.menu_ref);
    if (item.register) metaParts.push(`Reg ${item.register}`);
    const cls = isResolved ? "info" : item.severity === "critical" ? "critical" : "warning";
    return `
                <div class="finding ${cls}">
                  <div class="finding-head">
                    <span>${escapeHtml(title || item.id || "")}</span>
                    <span class="finding-meta">${escapeHtml(metaParts.join(" \xB7 "))}</span>
                  </div>
                  ${detail ? `<div class="finding-body">${escapeHtml(detail)}</div>` : ""}
                </div>
              `;
  }).join("")}
        ` : ""}

    <div class="metrics-grid">
      <div class="kpi"><div class="kpi-label">${escapeHtml(tr.metrics.carnot)}</div><div class="kpi-val">${fmtNum(extra.carnot_efficiency_pct, 1, "%")}</div></div>
      <div class="kpi"><div class="kpi-label">${escapeHtml(tr.metrics.flow)}</div><div class="kpi-val">${live.bf1_flow != null ? fmtNum(live.bf1_flow, 1, "l/m") : live.eb101_charge_pump_speed != null ? fmtNum(live.eb101_charge_pump_speed, 0, "%") : "\u2014"}</div></div>
      <div class="kpi"><div class="kpi-label">${escapeHtml(tr.metrics.hot_gas)}</div><div class="kpi-val">${fmtNum(live.bt14_hot_gas, 1, "\xB0C")}</div></div>
      <div class="kpi"><div class="kpi-label">${escapeHtml(tr.metrics.evap_dep)}</div><div class="kpi-val">${fmtNum(extra.evaporator_depression, 1, "\xB0C")}</div></div>
      <div class="kpi"><div class="kpi-label">${escapeHtml(tr.metrics.starts_24h)}</div><div class="kpi-val">${cycles.starts_24h ?? 0} (${fmtNum(cycles.avg_run_min_24h, 0, "m")})${extra.lifetime_cpr_starts != null ? ` / \u03A3 ${extra.lifetime_cpr_starts}` : ""}</div></div>
      <div class="kpi"><div class="kpi-label">${escapeHtml(tr.metrics.defrosts_24h)}</div><div class="kpi-val">${cycles.defrosts_24h ?? 0} (${fmtNum(cycles.defrost_time_pct_24h, 1, "%")})</div></div>
      <div class="kpi"><div class="kpi-label">${escapeHtml(tr.metrics.dhw_decay)}</div><div class="kpi-val">${fmtNum(extra.dhw_decay_c_per_h, 2, "\xB0C/h")}</div></div>
      <div class="kpi"><div class="kpi-label">${escapeHtml(tr.metrics.g12w_cheap)}</div><div class="kpi-val">${fmtNum(extra.cheap_share_pct, 1, "%")}</div></div>
      <div class="kpi"><div class="kpi-label">${escapeHtml(tr.metrics.cost_th)}</div><div class="kpi-val">${fmtNum(extra.cost_per_kwh_th, 2, "PLN")}</div></div>
      ${(() => {
    const anode = attrs.anode || {};
    const aStatus = anode.status || "no_telemetry";
    const aEid = (attrs.tile_entities || {}).anode || anode.source_entity_id || "";
    const aCls = aStatus === "ok" ? "good" : aStatus === "fault" ? "bad" : "";
    const aStates = tr.anode_states || {};
    const aVal = aStatus === "reported" && anode.raw_value != null ? String(anode.raw_value) : aStates[aStatus] || aStatus;
    const aSub = anode.raw_value != null ? `Reg 40074: ${anode.raw_value}` : anode.alarm_166_active ? "Alarm 166!" : aStates.no_alarm_166 || "No Alarm 166";
    return `<div class="kpi${aEid ? " clickable" : ""}"${aEid ? ` data-more-info="${escapeHtml(aEid)}"` : ""}><div class="kpi-label">${escapeHtml(tr.metrics.anode || "Titanium Anode (AA8)")}</div><div class="kpi-val ${aCls}">${escapeHtml(aVal)}</div><div class="kpi-sub">${escapeHtml(aSub)}</div></div>`;
  })()}
    </div>

    ${dhwBlockers.length || dhw.target_temp_low != null ? (() => {
    const historyButtons = [
      dhw.bt7_entity_id ? { eid: dhw.bt7_entity_id, label: "BT7 HW Top" } : null,
      dhw.bt6_entity_id ? { eid: dhw.bt6_entity_id, label: "BT6 HW Load" } : null,
      dhw.water_heater_entity_id ? { eid: dhw.water_heater_entity_id, label: "Water Heater" } : null
    ].filter((b, i, arr) => b && b.eid && arr.findIndex((x) => x.eid === b.eid) === i).map((b) => `<button class="nd-btn" data-more-info="${escapeHtml(b.eid)}">${escapeHtml(b.label)}</button>`).join("");
    const blockersHtml = dhwBlockers.map((b) => {
      const label = lang === "pl" ? b.label_pl || b.label_en : b.label_en;
      const detail = lang === "pl" ? b.detail_pl || b.detail_en : b.detail_en;
      const st = b.status === "blocked" ? "blocked" : b.status === "warning" ? "warning" : "ok";
      return `
                  <div class="blocker-row">
                    <span class="blocker-dot ${st}"></span>
                    <div class="blocker-text">
                      <div class="blocker-title">${escapeHtml(label)}</div>
                      <div class="blocker-detail">${escapeHtml(detail)}</div>
                    </div>
                  </div>
                `;
    }).join("");
    const comfortEid = dhw.comfort_select_entity_id || (dhw.kind === "select" ? dhw.entity_id : null);
    const comfortState = comfortEid ? hass?.states?.[comfortEid] : null;
    const comfortMode = comfortState?.state ?? dhw.comfort_mode ?? "";
    const comfortOptions = Array.isArray(comfortState?.attributes?.options) ? comfortState.attributes.options : Array.isArray(dhw.comfort_options) ? dhw.comfort_options : [];
    const comfortPillsHtml = comfortEid && comfortOptions.length ? `
                  <div class="chart-box" style="margin-bottom:10px;">
                    <div class="kpi-label" style="margin-bottom:6px;">${escapeHtml(dp.comfort_mode || "Comfort Mode (Reg 47041)")}</div>
                    <div class="dhw-pills">
                      ${comfortOptions.map((opt2) => {
      const isCur = String(opt2).toUpperCase() === String(comfortMode).toUpperCase();
      return `<button class="dhw-pill ${isCur ? "active" : ""}" data-action="dhw-comfort" data-entity="${escapeHtml(comfortEid)}" data-option="${escapeHtml(opt2)}">${escapeHtml(opt2)}</button>`;
    }).join("")}
                    </div>
                  </div>
                ` : "";
    const anode = attrs.anode || {};
    const anodeDot = anode.status === "ok" ? "ok" : anode.status === "fault" ? "blocked" : "warning";
    const anodeDetail = lang === "pl" ? anode.detail_pl || anode.detail_en : anode.detail_en;
    const anodeRowHtml = anode.status ? `
                <div class="blocker-row">
                  <span class="blocker-dot ${anodeDot}"></span>
                  <div class="blocker-text">
                    <div class="blocker-title">${escapeHtml(tr.metrics.anode || "Titanium Anode (AA8)")} (Reg 40074)</div>
                    <div class="blocker-detail">${escapeHtml(anodeDetail || "")}</div>
                  </div>
                </div>
              ` : "";
    const allDhwRowsHtml = `${anodeRowHtml}${blockersHtml}`;
    return `
              <div class="section-title">${escapeHtml(dp.debug_section_title || "Hot Water (DHW) Tank Diagnostics")}</div>
              ${renderDhwTankChart(attrs.history_24h, dhw.target_temp_low, dhw.target_temp_high, tr)}
              ${comfortPillsHtml}
              ${allDhwRowsHtml ? `<div class="chart-box blocker-list">${allDhwRowsHtml}</div>` : ""}
              ${historyButtons ? `<div class="btn-row" style="margin-bottom:14px;">${historyButtons}</div>` : ""}
            `;
  })() : ""}

    <div class="section-title">${escapeHtml(tr.sections.optimizer)}</div>
    <div class="chart-box">
      ${renderSwitch(companions.smartOptimizer, tr.controls.master, "smart_optimizer", opt.smart_optimizer)}
      ${renderSwitch(companions.immersionGuard, tr.controls.immersion_guard, "immersion_guard", opt.immersion_guard)}
      ${renderSwitch(companions.g12wShift, tr.controls.g12w_shift, "g12w_thermal_shift", opt.g12w_thermal_shift)}
      ${renderNumber(companions.bivalenceTemp, tr.controls.bivalence, opt.bivalence_temp ?? -7, -20, 5, 0.5)}
      ${renderNumber(companions.cheapOffsetBoost, tr.controls.boost, opt.cheap_offset_boost ?? 1, 0, 4, 1)}
      ${renderNumber(companions.baseHeatOffset, tr.controls.base_off, opt.base_heat_offset ?? 0, -5, 5, 1)}
    </div>
  `;
}

// frontend/src/styles.js
var CARD_STYLES = `
  :host {
    display: block;
    font-family: var(--paper-font-body1_-_font-family, system-ui, -apple-system, sans-serif);
    --nd-bg: var(--ha-card-background, var(--card-background-color, #111827));
    --nd-surface: rgba(148, 163, 184, 0.08);
    --nd-border: rgba(148, 163, 184, 0.18);
    --nd-text: var(--primary-text-color, #f1f5f9);
    --nd-muted: var(--secondary-text-color, #94a3b8);
    --nd-accent: #10b981;
    --nd-blue: #3b82f6;
    --nd-amber: #f59e0b;
    --nd-red: #ef4444;
    --nd-cyan: #06b6d4;
  }

  ha-card {
    background: var(--nd-bg);
    color: var(--nd-text);
    border-radius: var(--ha-card-border-radius, 16px);
    border: 1px solid var(--nd-border);
    padding: 16px;
    overflow: hidden;
    container-type: inline-size;
  }

  .header {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 8px 12px;
    margin-bottom: 14px;
  }

  .title-wrap {
    display: flex;
    align-items: center;
    gap: 10px;
    min-width: 0;
    flex: 1 1 200px;
  }

  .title-meta {
    min-width: 0;
    flex: 1;
  }

  .icon-box {
    width: 38px;
    height: 38px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: rgba(59, 130, 246, 0.14);
    color: var(--nd-blue);
    flex-shrink: 0;
  }

  .title {
    font-size: 16px;
    font-weight: 700;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .subtitle {
    font-size: 12px;
    color: var(--nd-muted);
    margin-top: 2px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .badge {
    font-size: 11px;
    font-weight: 700;
    padding: 4px 10px;
    border-radius: 999px;
    letter-spacing: 0.02em;
    white-space: nowrap;
    flex-shrink: 0;
  }
  .badge.optimal { background: rgba(16, 185, 129, 0.18); color: #10b981; }
  .badge.attention { background: rgba(245, 158, 11, 0.18); color: #f59e0b; }
  .badge.immersion_active,
  .badge.hardware_alert { background: rgba(239, 68, 68, 0.2); color: #ef4444; }
  .badge.warming_up { background: rgba(148, 163, 184, 0.18); color: var(--nd-muted); }

  .temp-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 8px;
    margin-bottom: 10px;
  }

  .temp-tile {
    background: var(--nd-surface);
    border: 1px solid var(--nd-border);
    border-radius: 10px;
    padding: 10px 12px;
    min-width: 0;
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 3px;
  }
  .temp-tile.home { border-top: 2px solid var(--nd-accent); }
  .temp-tile.dhw { border-top: 2px solid var(--nd-amber); }
  .temp-tile.heating { border-top: 2px solid var(--nd-red); }

  .kpi-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 8px;
    margin-bottom: 14px;
  }
  .kpi-grid.compact {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
  @container (min-width: 560px) {
    .kpi-grid { grid-template-columns: repeat(4, minmax(0, 1fr)); }
    .kpi-grid.compact { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  }

  .kpi {
    background: var(--nd-surface);
    border: 1px solid var(--nd-border);
    border-radius: 10px;
    padding: 10px 12px;
    min-width: 0;
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 3px;
  }
  .kpi-label {
    font-size: 11px;
    font-weight: 500;
    color: var(--nd-muted);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .kpi-val {
    font-size: 18px;
    font-weight: 700;
    line-height: 1.2;
    white-space: nowrap;
    font-variant-numeric: tabular-nums;
    display: flex;
    align-items: baseline;
    gap: 4px;
  }
  .kpi-unit {
    font-size: 12px;
    font-weight: 500;
    opacity: 0.78;
  }
  .kpi-sub {
    font-size: 11px;
    color: var(--nd-muted);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    font-variant-numeric: tabular-nums;
  }
  .kpi-val.good { color: var(--nd-accent); }
  .kpi-val.warn { color: var(--nd-amber); }
  .kpi-val.bad { color: var(--nd-red); }

  .clickable {
    cursor: pointer;
    transition: border-color 0.15s ease, background 0.15s ease, transform 0.1s ease;
  }
  .clickable:hover {
    border-color: rgba(59, 130, 246, 0.55);
    background: rgba(148, 163, 184, 0.14);
  }
  .clickable:active {
    transform: scale(0.985);
  }

  table.cmp-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 12px;
    margin-top: 8px;
  }
  table.cmp-table th, table.cmp-table td {
    padding: 5px 6px;
    border-bottom: 1px solid var(--nd-border);
    text-align: right;
  }
  table.cmp-table th:first-child, table.cmp-table td:first-child {
    text-align: left;
    color: var(--nd-muted);
  }
  table.cmp-table tr:last-child td { border-bottom: none; }
  .delta-good { color: var(--nd-accent); font-weight: 700; }
  .delta-bad { color: var(--nd-red); font-weight: 700; }

  .banner {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    background: var(--nd-surface);
    border: 1px solid var(--nd-border);
    border-radius: 12px;
    padding: 10px 12px;
    margin-bottom: 14px;
  }

  .banner-info {
    font-size: 12px;
    line-height: 1.4;
  }

  .btn-row {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }

  button.nd-btn {
    border: 1px solid var(--nd-border);
    background: rgba(59, 130, 246, 0.14);
    color: var(--nd-text);
    font-size: 12px;
    font-weight: 600;
    padding: 6px 12px;
    border-radius: 8px;
    cursor: pointer;
    transition: background 0.15s ease;
  }
  button.nd-btn:hover { background: rgba(59, 130, 246, 0.26); }
  button.nd-btn.primary { background: rgba(16, 185, 129, 0.18); border-color: rgba(16, 185, 129, 0.4); }
  button.nd-btn.primary:hover { background: rgba(16, 185, 129, 0.3); }
  button.nd-btn.full-width {
    display: flex;
    width: 100%;
    justify-content: center;
    align-items: center;
    padding: 10px 14px;
    font-size: 13px;
    border-radius: 10px;
  }
  button.nd-btn.lux {
    background: rgba(245, 158, 11, 0.16);
    border-color: rgba(245, 158, 11, 0.45);
    color: #fbbf24;
  }
  button.nd-btn.lux:hover { background: rgba(245, 158, 11, 0.28); }
  button.nd-btn.lux.active {
    background: rgba(245, 158, 11, 0.34);
    border-color: #f59e0b;
    color: #fef3c7;
  }
  .compact-actions {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 4px;
  }
  .compact-actions .nd-btn {
    flex: 1 1 150px;
    display: flex;
    justify-content: center;
    align-items: center;
    padding: 10px 12px;
    font-size: 13px;
    border-radius: 10px;
  }

  .tabs {
    display: flex;
    gap: 6px;
    margin-bottom: 10px;
    flex-wrap: wrap;
  }
  .tab {
    padding: 5px 11px;
    font-size: 12px;
    font-weight: 600;
    border-radius: 8px;
    border: 1px solid var(--nd-border);
    background: transparent;
    color: var(--nd-muted);
    cursor: pointer;
  }
  .tab.active {
    background: rgba(59, 130, 246, 0.2);
    color: var(--nd-text);
    border-color: rgba(59, 130, 246, 0.5);
  }

  .chart-box {
    background: var(--nd-surface);
    border: 1px solid var(--nd-border);
    border-radius: 12px;
    padding: 10px;
    margin-bottom: 14px;
  }
  .chart-legend {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    font-size: 11px;
    color: var(--nd-muted);
    margin-top: 6px;
  }
  .dot {
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    margin-right: 4px;
  }

  .section-title {
    font-size: 13px;
    font-weight: 700;
    margin: 12px 0 8px;
    color: var(--nd-text);
  }

  .finding {
    border-left: 3px solid var(--nd-amber);
    background: var(--nd-surface);
    border-radius: 8px;
    padding: 8px 10px;
    margin-bottom: 8px;
    font-size: 12px;
  }
  .finding.critical { border-left-color: var(--nd-red); }
  .finding.info { border-left-color: var(--nd-cyan); }
  .finding-head {
    display: flex;
    flex-wrap: wrap;
    align-items: baseline;
    justify-content: space-between;
    gap: 4px 8px;
    font-weight: 700;
  }
  .finding-meta {
    font-size: 11px;
    color: var(--nd-accent);
    white-space: nowrap;
  }
  .finding-body {
    margin-top: 3px;
    color: var(--nd-muted);
    line-height: 1.35;
  }

  .metrics-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 8px;
    margin-bottom: 12px;
  }
  @container (min-width: 520px) {
    .metrics-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  }
  @media (max-width: 600px) {
    .metrics-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  }

  .control-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 6px 0;
    border-bottom: 1px solid var(--nd-border);
    font-size: 12px;
  }
  .control-row:last-child { border-bottom: none; }

  .baseline-bar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
    margin-bottom: 10px;
  }
  .nd-text-input,
  .nd-select {
    background: var(--nd-surface);
    color: var(--nd-text);
    border: 1px solid var(--nd-border);
    border-radius: 8px;
    padding: 6px 8px;
    font-size: 12px;
    font-family: inherit;
  }
  .nd-text-input {
    flex: 1 1 160px;
    min-width: 120px;
  }
  .nd-select {
    flex: 1 1 200px;
    min-width: 150px;
  }

  .toggle {
    width: 38px;
    height: 20px;
    border-radius: 999px;
    background: rgba(148, 163, 184, 0.35);
    position: relative;
    cursor: pointer;
    border: none;
    transition: background 0.15s;
  }
  .toggle.on { background: var(--nd-accent); }
  .toggle::after {
    content: "";
    position: absolute;
    top: 2px;
    left: 2px;
    width: 16px;
    height: 16px;
    border-radius: 50%;
    background: #fff;
    transition: transform 0.15s;
  }
  .toggle.on::after { transform: translateX(18px); }

  .modal-backdrop {
    position: fixed;
    inset: 0;
    z-index: 9999;
    background: rgba(2, 6, 23, 0.78);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 16px;
  }
  .modal-card {
    background: var(--nd-bg);
    color: var(--nd-text);
    border: 1px solid var(--nd-border);
    border-radius: 16px;
    max-width: 820px;
    width: 100%;
    max-height: 90vh;
    overflow-y: auto;
    padding: 18px;
  }
  .dhw-modal {
    max-width: 380px;
  }
  .dhw-top-temp {
    text-align: center;
    padding: 4px 10px;
    border-radius: 10px;
    border: 1px solid transparent;
    width: fit-content;
    margin: 0 auto 2px;
  }
  .dhw-top-temp-val {
    font-size: 20px;
    font-weight: 700;
    margin-top: 2px;
    font-variant-numeric: tabular-nums;
  }
  .dhw-dial-wrap {
    position: relative;
    width: 240px;
    height: 212px;
    margin: 0 auto 10px;
  }
  .dhw-dial-svg {
    width: 100%;
    height: 100%;
    display: block;
  }
  .dhw-dial-center {
    position: absolute;
    inset: 38px 36px 26px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    border-radius: 50%;
    border: 1px solid transparent;
  }
  .dhw-dial-status {
    font-size: 12px;
    font-weight: 600;
    color: var(--nd-muted);
    margin-bottom: 2px;
  }
  .dhw-dial-range {
    font-size: 32px;
    font-weight: 700;
    line-height: 1.1;
    font-variant-numeric: tabular-nums;
    display: inline-flex;
    align-items: baseline;
    gap: 3px;
  }
  .dhw-dial-profile {
    font-size: 11px;
    color: var(--nd-muted);
    margin-top: 6px;
  }
  .icon-btn {
    width: 32px;
    height: 32px;
    border-radius: 8px;
    border: 1px solid var(--nd-border);
    background: var(--nd-surface);
    color: var(--nd-text);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    font-size: 14px;
    font-weight: 600;
    transition: background 0.15s ease, border-color 0.15s ease;
  }
  .icon-btn:hover {
    background: rgba(59, 130, 246, 0.22);
    border-color: rgba(59, 130, 246, 0.5);
  }
  .dhw-config-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    font-size: 12px;
    color: var(--nd-muted);
  }
  .dhw-config-row strong {
    color: var(--nd-text);
  }
  .dhw-status-pill {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 8px 10px;
    border-radius: 10px;
    font-size: 12px;
    border: 1px solid var(--nd-border);
    background: var(--nd-surface);
  }
  .dhw-status-pill.ok { border-color: rgba(16, 185, 129, 0.4); color: var(--nd-accent); }
  .dhw-status-pill.warning { border-color: rgba(245, 158, 11, 0.45); color: var(--nd-amber); }
  .dhw-status-pill.blocked { border-color: rgba(239, 68, 68, 0.5); color: var(--nd-red); }
  .dhw-range-wrap {
    margin-top: 10px;
  }
  .dhw-range-bar {
    position: relative;
    height: 8px;
    border-radius: 999px;
    background: rgba(148, 163, 184, 0.2);
    overflow: visible;
  }
  .dhw-range-band {
    position: absolute;
    top: 0;
    height: 100%;
    border-radius: 999px;
    background: rgba(16, 185, 129, 0.45);
  }
  .dhw-range-marker {
    position: absolute;
    top: -4px;
    width: 14px;
    height: 14px;
    margin-left: -7px;
    border-radius: 50%;
    background: #fbbf24;
    border: 2px solid #0f172a;
    box-shadow: 0 0 0 2px rgba(245, 158, 11, 0.45);
  }
  .dhw-range-labels {
    display: flex;
    justify-content: space-between;
    font-size: 11px;
    color: var(--nd-muted);
    margin-top: 5px;
  }
  .dhw-pills {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }
  .dhw-pill {
    padding: 5px 10px;
    font-size: 11px;
    font-weight: 600;
    border-radius: 8px;
    border: 1px solid var(--nd-border);
    background: transparent;
    color: var(--nd-muted);
    cursor: pointer;
  }
  .dhw-pill.active {
    background: rgba(245, 158, 11, 0.22);
    border-color: rgba(245, 158, 11, 0.65);
    color: #fbbf24;
  }
  .blocker-list {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  .blocker-row {
    display: flex;
    align-items: flex-start;
    gap: 8px;
  }
  .blocker-dot {
    width: 9px;
    height: 9px;
    border-radius: 50%;
    margin-top: 4px;
    flex-shrink: 0;
  }
  .blocker-dot.ok { background: var(--nd-accent); }
  .blocker-dot.warning { background: var(--nd-amber); }
  .blocker-dot.blocked { background: var(--nd-red); }
  .blocker-title {
    font-size: 12px;
    font-weight: 600;
    line-height: 1.3;
  }
  .blocker-detail {
    font-size: 11px;
    color: var(--nd-muted);
    line-height: 1.35;
  }
  .lux-chip {
    display: inline-block;
    margin-left: 5px;
    padding: 1px 5px;
    border-radius: 4px;
    font-size: 10px;
    font-weight: 700;
    background: rgba(245, 158, 11, 0.22);
    color: #fbbf24;
    vertical-align: middle;
  }
`;

// frontend/src/card.js
var NibeDebugCard = class extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._config = { layout: "expanded" };
    this._activeTab = "temps";
    this._modalOpen = false;
    this._dhwModalOpen = false;
    this._dhwBoostPending = false;
    this._dhwPendingTimer = null;
    this._lastDhwModeKey = null;
    this._lastRenderSig = null;
  }
  static getConfigElement() {
    return document.createElement("nibe-debug-card-editor");
  }
  static getStubConfig() {
    return { layout: "expanded" };
  }
  setConfig(config) {
    this._config = {
      ...config || {},
      entity: config?.entity || void 0,
      layout: config?.layout || "expanded"
    };
    this._lastRenderSig = null;
    if (this._hass) {
      this.render();
    }
  }
  _computeRenderSignature(hass) {
    if (!hass) return "no-hass";
    const entityId = this._resolveEntityId();
    const stateObj = entityId ? hass.states?.[entityId] : null;
    const dhwBoost = stateObj?.attributes?.dhw_boost || {};
    const dhwBoostEid = dhwBoost.entity_id;
    const dhwBoostState = dhwBoostEid ? hass.states?.[dhwBoostEid] : null;
    const comfortEid = dhwBoost.comfort_select_entity_id;
    const comfortState = comfortEid ? hass.states?.[comfortEid] : null;
    const companions = findCompanionEntities(hass, entityId);
    const compParts = Object.keys(companions).sort().map((k) => {
      const c = companions[k];
      return c ? `${k}:${c.state}:${c.last_updated || ""}` : `${k}:null`;
    }).join("|");
    return [
      getLang(hass),
      this._config?.layout || "expanded",
      this._activeTab,
      this._modalOpen ? "1" : "0",
      this._dhwModalOpen ? "1" : "0",
      this._dhwBoostPending ? "1" : "0",
      entityId || "",
      stateObj?.state || "",
      stateObj?.last_updated || "",
      stateObj?.attributes?.updated_at || "",
      stateObj?.attributes?.selected_baseline_id || "",
      Array.isArray(stateObj?.attributes?.saved_baselines) ? stateObj.attributes.saved_baselines.length : 0,
      dhwBoostEid ? `${dhwBoostEid}:${dhwBoostState?.state || ""}:${dhwBoostState?.last_updated || ""}` : "",
      comfortEid ? `${comfortEid}:${comfortState?.state || ""}:${comfortState?.last_updated || ""}` : "",
      compParts
    ].join("::");
  }
  set hass(hass) {
    this._hass = hass;
    if (this.shadowRoot?.activeElement?.tagName === "INPUT") {
      return;
    }
    const entityId = this._resolveEntityId();
    const dhwBoost = entityId ? hass?.states?.[entityId]?.attributes?.dhw_boost : null;
    const dhwEid = dhwBoost?.entity_id;
    const modeKey = dhwEid ? String(hass?.states?.[dhwEid]?.state ?? "") : "";
    if (this._dhwBoostPending && this._lastDhwModeKey !== null && modeKey && modeKey !== this._lastDhwModeKey) {
      this._dhwBoostPending = false;
      if (this._dhwPendingTimer) {
        clearTimeout(this._dhwPendingTimer);
        this._dhwPendingTimer = null;
      }
    }
    if (modeKey) this._lastDhwModeKey = modeKey;
    const sig = this._computeRenderSignature(hass);
    if (sig === this._lastRenderSig) {
      return;
    }
    this.render();
  }
  getCardSize() {
    return this._config?.layout === "compact" ? 3 : 8;
  }
  getGridOptions() {
    return {
      columns: 12,
      min_columns: 6
    };
  }
  _resolveEntityId() {
    if (this._config?.entity && this._hass?.states?.[this._config.entity]) {
      return this._config.entity;
    }
    return discoverDiagnosticEntity(this._hass);
  }
  _bindEvents(attrs) {
    const root = this.shadowRoot;
    if (!root) return;
    root.querySelectorAll("[data-action]").forEach((el) => {
      el.addEventListener("click", (ev) => {
        ev.stopPropagation();
        const action = el.getAttribute("data-action");
        if (action === "tab") {
          this._activeTab = el.getAttribute("data-tab") || "temps";
          this.render();
        } else if (action === "download-logset") {
          downloadLogSetFile(attrs.log_set_content || "");
        } else if (action === "save-baseline") {
          const nameInput = root.getElementById?.("nd-baseline-name");
          const name = nameInput?.value?.trim();
          const entityId = el.getAttribute("data-entity");
          if (this._hass) {
            if (!name && entityId) {
              this._hass.callService("button", "press", { entity_id: entityId });
            } else {
              this._hass.callService("nibe_debug", "save_baseline", name ? { name } : {});
            }
          }
        } else if (action === "delete-baseline") {
          const baselineId = el.getAttribute("data-baseline-id");
          if (this._hass) {
            this._hass.callService(
              "nibe_debug",
              "delete_baseline",
              baselineId ? { baseline_id: baselineId } : {}
            );
          }
        } else if (action === "clear-baseline") {
          if (this._hass) {
            this._hass.callService("nibe_debug", "clear_baseline", {});
          }
        } else if (action === "press") {
          const entityId = el.getAttribute("data-entity");
          if (entityId && this._hass) {
            this._hass.callService("button", "press", { entity_id: entityId });
          }
        } else if (action === "toggle") {
          const entityId = el.getAttribute("data-entity");
          if (entityId && this._hass) {
            this._hass.callService("switch", "toggle", { entity_id: entityId });
          }
        } else if (action === "open-modal") {
          this._modalOpen = true;
          this.render();
        } else if (action === "close-modal") {
          this._modalOpen = false;
          this.render();
        } else if (action === "open-dhw-modal") {
          this._dhwModalOpen = true;
          this.render();
        } else if (action === "close-dhw-modal") {
          this._dhwModalOpen = false;
          this.render();
        } else if (action === "dhw-boost") {
          const eid = el.getAttribute("data-entity");
          const kind = el.getAttribute("data-kind");
          const isActive = el.getAttribute("data-active") === "true";
          if (eid && this._hass) {
            this._dhwBoostPending = true;
            if (this._dhwPendingTimer) clearTimeout(this._dhwPendingTimer);
            this._dhwPendingTimer = setTimeout(() => {
              this._dhwBoostPending = false;
              this._dhwPendingTimer = null;
              if (this._hass) this.render();
            }, 12e3);
            this._dhwPendingTimer?.unref?.();
            this.render();
            if (kind === "water_heater") {
              this._hass.callService("water_heater", "set_operation_mode", {
                entity_id: eid,
                operation_mode: isActive ? "heat_pump" : "high_demand"
              });
            } else {
              this._hass.callService("select", "select_option", {
                entity_id: eid,
                option: isActive ? "NORMAL" : "LUXURY"
              });
            }
          }
        } else if (action === "dhw-comfort") {
          const eid = el.getAttribute("data-entity");
          const option = el.getAttribute("data-option");
          if (eid && option && this._hass) {
            this._hass.callService("select", "select_option", {
              entity_id: eid,
              option
            });
          }
        }
      });
    });
    root.querySelectorAll("[data-more-info]").forEach((el) => {
      el.addEventListener("click", (ev) => {
        ev.stopPropagation();
        const entityId = el.getAttribute("data-more-info");
        if (entityId) {
          this.dispatchEvent(
            new CustomEvent("hass-more-info", {
              bubbles: true,
              composed: true,
              detail: { entityId }
            })
          );
        }
      });
    });
    const baseSelect = root.getElementById?.("nd-baseline-select");
    if (baseSelect) {
      baseSelect.addEventListener("change", () => {
        if (this._hass && baseSelect.value) {
          this._hass.callService("nibe_debug", "select_baseline", {
            baseline_id: baseSelect.value
          });
        }
      });
    }
    root.querySelectorAll("input.nd-num").forEach((input) => {
      input.addEventListener("change", () => {
        const entityId = input.getAttribute("data-entity");
        const val = Number(input.value);
        if (entityId && !Number.isNaN(val) && this._hass) {
          this._hass.callService("number", "set_value", {
            entity_id: entityId,
            value: val
          });
        }
      });
    });
  }
  render() {
    if (!this.shadowRoot) return;
    const prevModalScroll = this.shadowRoot.querySelector?.(".modal-card")?.scrollTop || 0;
    this._lastRenderSig = this._computeRenderSignature(this._hass);
    const lang = getLang(this._hass);
    const tr = t(lang);
    const entityId = this._resolveEntityId();
    const stateObj = entityId ? this._hass?.states?.[entityId] : null;
    if (!stateObj) {
      this.shadowRoot.innerHTML = `
        <style>${CARD_STYLES}</style>
        <ha-card>
          <div class="header">
            <div class="title-wrap">
              <div class="icon-box">${PUMP_ICON}</div>
              <div class="title-meta">
                <div class="title">${escapeHtml(this._config?.name || tr.title_default)}</div>
                <div class="subtitle">${escapeHtml(tr.status.warming_up)} (v${CARD_VERSION})</div>
              </div>
            </div>
          </div>
        </ha-card>
      `;
      return;
    }
    const attrs = stateObj.attributes || {};
    const live = attrs.live || {};
    const e24 = attrs.energy_24h || {};
    const statusKey = stateObj.state || "warming_up";
    const statusText = tr.status[statusKey] || statusKey;
    const modeText = tr.modes[live.mode] || live.mode || "\u2014";
    const rawTitle = this._config?.name || attrs.friendly_name || tr.title_default;
    const title = this._config?.name ? rawTitle : rawTitle.replace(/\s+(Diagnostic Summary|Podsumowanie diagnostyki)$/i, "").trim() || tr.title_default;
    const companions = findCompanionEntities(this._hass, entityId);
    const isCompact = this._config?.layout === "compact";
    const fmtKpi = (val, decimals = 1, unit = "") => {
      if (val === null || val === void 0 || Number.isNaN(Number(val))) {
        return "\u2014";
      }
      return `${Number(val).toFixed(decimals)}${unit ? `<span class="kpi-unit">${escapeHtml(unit)}</span>` : ""}`;
    };
    const homeTemp = live.room_temp;
    const dhwTemp = live.bt7_hw_top ?? live.bt6_hw_load;
    const heatingTemp = live.effective_supply ?? live.bt2_supply ?? live.bt12_condenser_out;
    const tiles = attrs.tile_entities || {};
    const dhwBoost = attrs.dhw_boost || {};
    const dhwWhEid = dhwBoost.water_heater_entity_id || (dhwBoost.kind === "water_heater" ? dhwBoost.entity_id : null);
    const dhwWhState = dhwWhEid ? this._hass?.states?.[dhwWhEid] : null;
    const dhwComfortEid = dhwBoost.comfort_select_entity_id || (dhwBoost.kind === "select" ? dhwBoost.entity_id : null);
    const dhwComfortState = dhwComfortEid ? this._hass?.states?.[dhwComfortEid] : null;
    const dhwBoostActive = dhwBoost.kind === "water_heater" ? String(dhwWhState?.state || dhwBoost.mode || "").toLowerCase() === "high_demand" : dhwBoost.kind === "select" ? String(dhwComfortState?.state || dhwBoost.mode || "").toUpperCase() === "LUXURY" : Boolean(dhwBoost.active);
    const dhwTargetLow = dhwWhState?.attributes?.target_temp_low ?? dhwBoost.target_temp_low;
    const dhwTargetHigh = dhwWhState?.attributes?.target_temp_high ?? dhwBoost.target_temp_high;
    const dhwSub = dhwTargetLow != null && dhwTargetHigh != null ? `${fmtNum(dhwTargetLow, 0)}\u2013${fmtNum(dhwTargetHigh, 0)} \xB0C${live.bt6_hw_load != null ? ` \xB7 BT6 ${fmtNum(live.bt6_hw_load, 1)}\xB0` : ""}` : live.bt7_hw_top != null && live.bt6_hw_load != null ? `BT6 ${fmtNum(live.bt6_hw_load, 1, "\xB0C")}` : "";
    const tileAttrs = (baseClass, key) => {
      const eid = tiles[key];
      return eid ? `class="${baseClass} clickable" data-more-info="${escapeHtml(eid)}"` : `class="${baseClass}"`;
    };
    const tempStrip = `
      <div class="temp-grid">
        <div ${tileAttrs("temp-tile home", "home")}>
          <div class="kpi-label">${escapeHtml(tr.temps.home)}</div>
          <div class="kpi-val">${fmtKpi(homeTemp, 1, "\xB0C")}</div>
          ${live.target_room_temp != null ? `<div class="kpi-sub">${escapeHtml(tr.temps.target)} ${fmtNum(live.target_room_temp, 1, "\xB0C")}</div>` : ""}
        </div>
        <div class="temp-tile dhw clickable" data-action="open-dhw-modal">
          <div class="kpi-label">${escapeHtml(tr.temps.dhw)}${dhwBoostActive ? `<span class="lux-chip">LUX</span>` : ""}</div>
          <div class="kpi-val">${fmtKpi(dhwTemp, 1, "\xB0C")}</div>
          ${dhwSub ? `<div class="kpi-sub">${escapeHtml(dhwSub)}</div>` : ""}
        </div>
        <div ${tileAttrs("temp-tile heating", "heating")}>
          <div class="kpi-label">${escapeHtml(tr.temps.heating)}</div>
          <div class="kpi-val">${fmtKpi(heatingTemp, 1, "\xB0C")}</div>
          ${live.calc_supply_s1 != null ? `<div class="kpi-sub">S1 ${fmtNum(live.calc_supply_s1, 1, "\xB0C")}</div>` : ""}
        </div>
      </div>
    `;
    const buildKpiStrip = (compact) => `
      <div class="kpi-grid ${compact ? "compact" : ""}">
        ${compact ? "" : `
        <div ${tileAttrs("kpi", "cop_now")}>
          <div class="kpi-label">${escapeHtml(tr.kpi.cop_now)}</div>
          <div class="kpi-val ${(live.cop || 0) >= 3.2 ? "good" : live.cop ? "warn" : ""}">${fmtKpi(live.cop, 2)}</div>
        </div>
        `}
        <div ${tileAttrs("kpi", "cop_24h")}>
          <div class="kpi-label">${escapeHtml(tr.kpi.cop_24h)}</div>
          <div class="kpi-val ${(e24.cop_24h || 0) >= 3.2 ? "good" : ""}">${fmtKpi(e24.cop_24h, 2)}</div>
          ${e24.cop_window_hours != null ? `<div class="kpi-sub">${fmtNum(e24.cop_window_hours, 1, "h")}</div>` : ""}
        </div>
        <div ${tileAttrs("kpi", "heating_24h")}>
          <div class="kpi-label">${escapeHtml(tr.kpi.heating_24h)}</div>
          <div class="kpi-val">${fmtKpi(e24.heating_el_kwh, 1, "kWh")}</div>
          ${e24.heating_th_kwh != null || e24.heating_share_pct != null ? `<div class="kpi-sub">${e24.heating_share_pct != null ? fmtNum(e24.heating_share_pct, 0, "%") : ""}${e24.heating_th_kwh != null ? ` \u2192 ${fmtNum(e24.heating_th_kwh, 1, "kWh th")}` : ""}</div>` : ""}
        </div>
        <div ${tileAttrs("kpi", "dhw_24h")}>
          <div class="kpi-label">${escapeHtml(tr.kpi.dhw_24h)}</div>
          <div class="kpi-val">${fmtKpi(e24.dhw_el_kwh, 1, "kWh")}</div>
          ${e24.dhw_th_kwh != null || e24.dhw_share_pct != null ? `<div class="kpi-sub">${e24.dhw_share_pct != null ? fmtNum(e24.dhw_share_pct, 0, "%") : ""}${e24.dhw_th_kwh != null ? ` \u2192 ${fmtNum(e24.dhw_th_kwh, 1, "kWh th")}` : ""}</div>` : ""}
        </div>
        ${compact ? "" : `
        <div ${tileAttrs("kpi", "immersion_24h")}>
          <div class="kpi-label">${escapeHtml(tr.kpi.immersion_24h)}</div>
          <div class="kpi-val ${(e24.immersion_el_kwh || 0) > 0.2 ? "bad" : "good"}">${fmtKpi(e24.immersion_el_kwh, 2, "kWh")}</div>
        </div>
        <div ${tileAttrs("kpi", "delta_t")}>
          <div class="kpi-label">${escapeHtml(tr.kpi.delta_t)}</div>
          <div class="kpi-val">${fmtKpi(live.delta_t, 1, "\xB0C")}</div>
        </div>
        <div ${tileAttrs("kpi", "cost_24h")}>
          <div class="kpi-label">${escapeHtml(tr.kpi.cost_24h)}</div>
          <div class="kpi-val">${fmtKpi(e24.cost_pln, 2, "PLN")}</div>
          ${(() => {
      const parts = [];
      if ((e24.battery_covered_el_kwh || 0) > 0.05) parts.push(`BAT ${fmtNum(e24.battery_covered_el_kwh, 1)}`);
      if ((e24.pv_covered_el_kwh || 0) > 0.05) parts.push(`PV ${fmtNum(e24.pv_covered_el_kwh, 1)}`);
      return parts.length ? `<div class="kpi-sub">${escapeHtml(parts.join(" \xB7 "))} kWh</div>` : "";
    })()}
        </div>
        <div ${tileAttrs("kpi", "score")}>
          <div class="kpi-label">${escapeHtml(tr.kpi.score)}</div>
          <div class="kpi-val ${(attrs.health_score || 0) >= 85 ? "good" : "warn"}">${attrs.health_score ?? 100}<span class="kpi-unit">%</span></div>
        </div>
        `}
      </div>
    `;
    const fullPanel = renderDiagnosticsPanel({
      attrs,
      companions,
      hass: this._hass,
      lang,
      tr,
      activeTab: this._activeTab
    });
    this.shadowRoot.innerHTML = `
      <style>${CARD_STYLES}</style>
      <ha-card>
        <div class="header">
          <div class="title-wrap">
            <div class="icon-box">${PUMP_ICON}</div>
            <div class="title-meta">
              <div class="title">${escapeHtml(title)}</div>
              <div class="subtitle">${escapeHtml(modeText)} \xB7 BT1 ${fmtNum(live.bt1_outdoor, 1, "\xB0C")} \xB7 ${fmtNum(live.cpr_freq, 0, "Hz")} \xB7 DM ${fmtNum(live.degree_minutes, 0)}</div>
            </div>
          </div>
          <span class="badge ${escapeHtml(statusKey)}">${escapeHtml(statusText)}</span>
        </div>

        ${tempStrip}
        ${buildKpiStrip(isCompact)}

        ${isCompact ? `<button class="nd-btn primary full-width" data-action="open-modal">${escapeHtml(tr.controls.expand)}</button>` : fullPanel}
      </ha-card>
      ${isCompact && this._modalOpen ? `
        <div class="modal-backdrop" data-action="close-modal">
          <div class="modal-card" onclick="event.stopPropagation()">
            <div class="header">
              <div class="title">${escapeHtml(title)}</div>
              <button class="nd-btn" data-action="close-modal">${escapeHtml(tr.controls.close)}</button>
            </div>
            ${tempStrip}
            ${buildKpiStrip(false)}
            ${fullPanel}
          </div>
        </div>
      ` : ""}
      ${this._dhwModalOpen ? renderDhwMicroDashboard({ attrs, hass: this._hass, lang, tr, dhwPending: this._dhwBoostPending }) : ""}
    `;
    this._bindEvents(attrs);
    const modalEl = this.shadowRoot.querySelector?.(".modal-card");
    if (modalEl && prevModalScroll > 0) {
      modalEl.scrollTop = prevModalScroll;
    }
  }
};

// frontend/src/editor.js
var NibeDebugCardEditor = class extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._config = {};
  }
  setConfig(config) {
    this._config = { ...config };
    this._render();
  }
  set hass(hass) {
    this._hass = hass;
    this._render();
  }
  _emitChange(patch) {
    this._config = { ...this._config, ...patch };
    this.dispatchEvent(
      new CustomEvent("config-changed", {
        detail: { config: this._config },
        bubbles: true,
        composed: true
      })
    );
  }
  _render() {
    const summaryEntities = Object.keys(this._hass?.states || {}).filter(
      (eid) => eid.startsWith("sensor.") && eid.endsWith("_diagnostic_summary")
    );
    this.shadowRoot.innerHTML = `
      <style>
        .wrap { display: flex; flex-direction: column; gap: 12px; padding: 8px 0; font-family: inherit; }
        label { display: flex; flex-direction: column; gap: 4px; font-size: 13px; font-weight: 600; }
        input, select { padding: 8px; border-radius: 8px; border: 1px solid rgba(148,163,184,0.3); background: transparent; color: inherit; font-size: 13px; }
      </style>
      <div class="wrap">
        <label>
          Diagnostic Summary Entity
          <select id="entity">
            <option value="">Auto-detect</option>
            ${summaryEntities.map(
      (eid) => `<option value="${eid}" ${this._config.entity === eid ? "selected" : ""}>${eid}</option>`
    ).join("")}
          </select>
        </label>
        <label>
          Card Title (Optional)
          <input id="name" type="text" value="${this._config.name || ""}" placeholder="NIBE BA-SVM 10-200" />
        </label>
        <label>
          Layout
          <select id="layout">
            <option value="expanded" ${this._config.layout !== "compact" ? "selected" : ""}>Expanded (Full Console)</option>
            <option value="compact" ${this._config.layout === "compact" ? "selected" : ""}>Compact (KPI Summary + Modal)</option>
          </select>
        </label>
      </div>
    `;
    this.shadowRoot.getElementById("entity")?.addEventListener("change", (e) => {
      const val = e.target.value;
      this._emitChange(val ? { entity: val } : { entity: void 0 });
    });
    this.shadowRoot.getElementById("name")?.addEventListener("input", (e) => {
      this._emitChange({ name: e.target.value });
    });
    this.shadowRoot.getElementById("layout")?.addEventListener("change", (e) => {
      this._emitChange({ layout: e.target.value });
    });
  }
};

// frontend/src/index.js
if (!customElements.get("nibe-debug-card")) {
  customElements.define("nibe-debug-card", NibeDebugCard);
}
if (!customElements.get("nibe-debug-card-editor")) {
  customElements.define("nibe-debug-card-editor", NibeDebugCardEditor);
}
window.customCards = window.customCards || [];
if (!window.customCards.some((c) => c.type === "nibe-debug-card")) {
  window.customCards.push({
    type: "nibe-debug-card",
    name: "NIBE BA-SVM Smart Debugger",
    description: "Local-first COP, kWh split, cycle diagnostics, USB LOG.SET generator, and G12w/PV optimizer for NIBE heat pumps.",
    preview: true,
    documentationURL: "https://github.com/kujbol/nibe_debug"
  });
}
console.info(
  `%c NIBE-DEBUG-CARD %c v${CARD_VERSION} `,
  "color:#fff;background:#0f172a;font-weight:700;padding:2px 6px;border-radius:4px 0 0 4px;",
  "color:#0f172a;background:#10b981;font-weight:700;padding:2px 6px;border-radius:0 4px 4px 0;"
);
