/**
 * Clean, daily-use Hot Water (DHW / CWU) micro-dashboard modal matching HA's native radial gauge.
 * Permanent comfort profile switching, 24h chart, and 5-rule diagnostics live in diagnostics-panel.js.
 */

import { escapeHtml, fmtNum } from "./utils.js";

const HISTORY_ICON = `<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M3 3v18h18"/><path d="M7 14l4-4 3 3 5-6"/></svg>`;

function polar(cx, cy, r, deg) {
  const rad = (deg * Math.PI) / 180;
  return {
    x: cx + r * Math.cos(rad),
    y: cy + r * Math.sin(rad),
  };
}

function arcPath(cx, cy, r, startDeg, endDeg) {
  const sweep = Math.max(0.5, endDeg - startDeg);
  const s = polar(cx, cy, r, startDeg);
  const e = polar(cx, cy, r, startDeg + sweep);
  const large = sweep > 180 ? 1 : 0;
  return `M ${s.x.toFixed(1)} ${s.y.toFixed(1)} A ${r} ${r} 0 ${large} 1 ${e.x.toFixed(1)} ${e.y.toFixed(1)}`;
}

export function renderDhwMicroDashboard({ attrs, hass, lang, tr, dhwPending = false }) {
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

  const isLuxActive =
    dhw.kind === "water_heater"
      ? String(whState?.state || dhw.mode || "").toLowerCase() === "high_demand"
      : dhw.kind === "select"
        ? String(comfortMode).toUpperCase() === "LUXURY"
        : Boolean(dhw.active);

  // Evaluate readiness blockers first so Lux target reflects immersion heater limit (47212)
  const blockers = Array.isArray(dhw.blockers) ? dhw.blockers : [];
  const blockedItems = blockers.filter((b) => b.status === "blocked");
  const immersionWarn = blockers.find((b) => b.id === "immersion_limit" && b.status === "warning");

  const historyEntity = dhw.bt7_entity_id || tiles.dhw || whEid || "";
  const isHeatingDhw = live.mode === "dhw";

  // 270° radial arc from 135° (bottom-left) clockwise to 405° (bottom-right), 25 °C – 65 °C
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

  const centerStatus = isLuxActive
    ? dp.status_lux
    : isHeatingDhw
      ? dp.status_heating
      : dp.status_standby;
  const normalRangeStr =
    targetLow != null && targetHigh != null
      ? `${fmtNum(targetLow, 0)}–${fmtNum(targetHigh, 0)}`
      : null;
  const rangeStr = isLuxActive ? `~${luxTarget}` : normalRangeStr || fmtNum(bt7Temp, 1);
  const subProfileText = isLuxActive && normalRangeStr
    ? `${dp.normal_range}: ${normalRangeStr} °C`
    : comfortMode
      ? `${dp.comfort_short}: ${comfortMode}`
      : "";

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

  const boostLabel = dhwPending
    ? dp.sending
    : isLuxActive
      ? tr.controls.dhw_boost_active
      : tr.controls.dhw_boost;

  const boostBtnHtml = dhw.entity_id
    ? `<button class="nd-btn lux full-width ${isLuxActive ? "active" : ""}" data-action="dhw-boost" data-entity="${escapeHtml(dhw.entity_id)}" data-kind="${escapeHtml(dhw.kind || "water_heater")}" data-active="${isLuxActive ? "true" : "false"}" ${dhwPending ? "disabled" : ""}>${escapeHtml(boostLabel)}</button>`
    : "";

  const historyAttrs = historyEntity
    ? `clickable" data-more-info="${escapeHtml(historyEntity)}" title="${escapeHtml(dp.history_tooltip)}"`
    : `"`;

  return `
    <div class="modal-backdrop" data-action="close-dhw-modal">
      <div class="modal-card dhw-modal" onclick="event.stopPropagation()">
        <div class="header" style="margin-bottom:4px;">
          <div class="title-wrap">
            <div class="title">${escapeHtml(dp.title)}</div>
          </div>
          <div class="btn-row" style="align-items:center;gap:6px;">
            ${historyEntity
      ? `<button class="icon-btn" data-more-info="${escapeHtml(historyEntity)}" title="${escapeHtml(dp.history_tooltip)}" aria-label="${escapeHtml(dp.history_tooltip)}">${HISTORY_ICON}</button>`
      : ""
    }
            <button class="icon-btn" data-action="close-dhw-modal" aria-label="${escapeHtml(tr.controls.close)}">✕</button>
          </div>
        </div>

        <div class="dhw-top-temp ${historyAttrs}>
          <div class="kpi-label">${escapeHtml(dp.current_top)}</div>
          <div class="dhw-top-temp-val">${fmtNum(bt7Temp, 1, "°C")}</div>
          ${showBt6Sub ? `<div class="kpi-sub">${escapeHtml(dp.bt6_load)}: ${fmtNum(bt6Temp, 1, "°C")}</div>` : ""}
        </div>

        <div class="dhw-dial-wrap">
          <svg class="dhw-dial-svg" viewBox="0 0 240 212" aria-label="${escapeHtml(dp.title)}">
            <path d="${trackD}" fill="none" stroke="rgba(148, 163, 184, 0.22)" stroke-width="15" stroke-linecap="round" />
            ${activeArcD
      ? `<path d="${activeArcD}" fill="none" stroke="${isLuxActive ? "#f59e0b" : "#b45309"}" stroke-width="15" stroke-linecap="round" />`
      : ""
    }
            ${knobPos
      ? `<circle cx="${knobPos.x.toFixed(1)}" cy="${knobPos.y.toFixed(1)}" r="7.5" fill="#ffffff" stroke="${isLuxActive ? "#f59e0b" : "#d97706"}" stroke-width="3" />`
      : ""
    }
          </svg>
          <div class="dhw-dial-center ${historyAttrs}>
            <div class="dhw-dial-status">${escapeHtml(centerStatus)}</div>
            <div class="dhw-dial-range">${escapeHtml(rangeStr)}<span class="kpi-unit">°C</span></div>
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
