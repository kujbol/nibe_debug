/**
 * Clean, daily-use Hot Water (DHW / CWU) micro-dashboard modal.
 * Detailed tank charts and full 5-rule diagnostics live in diagnostics-panel.js.
 */

import { escapeHtml, fmtNum } from "./utils.js";

const HISTORY_ICON = `<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M3 3v18h18"/><path d="M7 14l4-4 3 3 5-6"/></svg>`;

export function renderDhwMicroDashboard({ attrs, hass, lang, tr }) {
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
  const comfortOptions = Array.isArray(comfortState?.attributes?.options)
    ? comfortState.attributes.options
    : Array.isArray(dhw.comfort_options)
      ? dhw.comfort_options
      : [];

  const targetLow = whAttrs.target_temp_low ?? dhw.target_temp_low ?? null;
  const targetHigh = whAttrs.target_temp_high ?? dhw.target_temp_high ?? null;
  const bt7Temp = live.bt7_hw_top ?? whAttrs.current_temperature ?? dhw.current_temperature ?? null;
  const bt6Temp = live.bt6_hw_load ?? null;
  const activeTemp = bt6Temp ?? bt7Temp;

  const isLuxActive =
    dhw.kind === "water_heater"
      ? String(whState?.state || dhw.mode || "").toLowerCase() === "high_demand"
      : dhw.kind === "select"
        ? String(comfortMode).toUpperCase() === "LUXURY"
        : Boolean(dhw.active);

  const historyEntity = dhw.bt7_entity_id || tiles.dhw || whEid || "";
  const opModeRaw = String(whState?.state || dhw.water_heater_state || dhw.mode || "").toLowerCase();
  const opModeLabel =
    opModeRaw === "high_demand"
      ? dp.mode_high_demand
      : opModeRaw === "heat_pump"
        ? dp.mode_heat_pump
        : whState?.state || dhw.mode || "—";

  // Visual target range gauge (25 °C -> 65 °C)
  const scaleMin = 25;
  const scaleSpan = 40;
  const toPct = (v) => Math.max(0, Math.min(100, ((Number(v) - scaleMin) / scaleSpan) * 100));

  const rangeBarHtml =
    targetLow != null && targetHigh != null
      ? (() => {
          const leftPct = toPct(Math.min(targetLow, targetHigh));
          const rightPct = toPct(Math.max(targetLow, targetHigh));
          const markerHtml =
            activeTemp != null
              ? `<div class="dhw-range-marker" style="left:${toPct(activeTemp).toFixed(1)}%"></div>`
              : "";
          return `
            <div class="dhw-range-wrap">
              <div class="dhw-range-bar">
                <div class="dhw-range-band" style="left:${leftPct.toFixed(1)}%;width:${Math.max(3, rightPct - leftPct).toFixed(1)}%"></div>
                ${markerHtml}
              </div>
              <div class="dhw-range-labels">
                <span>${scaleMin}°C</span>
                <span>${escapeHtml(dp.expected_range)}: <strong>${fmtNum(targetLow, 1)} – ${fmtNum(targetHigh, 1)} °C</strong></span>
                <span>65°C</span>
              </div>
            </div>
          `;
        })()
      : "";

  // Single concise pump-readiness / blocker validation summary
  const blockers = Array.isArray(dhw.blockers) ? dhw.blockers : [];
  const blockedItems = blockers.filter((b) => b.status === "blocked");
  const immersionWarn = blockers.find((b) => b.id === "immersion_limit" && b.status === "warning");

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

  const boostBtnHtml = dhw.entity_id
    ? `<button class="nd-btn lux full-width ${isLuxActive ? "active" : ""}" data-action="dhw-boost" data-entity="${escapeHtml(dhw.entity_id)}" data-kind="${escapeHtml(dhw.kind || "water_heater")}" data-active="${isLuxActive ? "true" : "false"}">${escapeHtml(isLuxActive ? tr.controls.dhw_boost_active : tr.controls.dhw_boost)}</button>`
    : "";

  const comfortPillsHtml =
    comfortEid && comfortOptions.length
      ? `
        <div class="dhw-pills" style="margin-top:8px;">
          ${comfortOptions
            .map((opt) => {
              const isCur = String(opt).toUpperCase() === String(comfortMode).toUpperCase();
              return `<button class="dhw-pill ${isCur ? "active" : ""}" data-action="dhw-comfort" data-entity="${escapeHtml(comfortEid)}" data-option="${escapeHtml(opt)}">${escapeHtml(opt)}</button>`;
            })
            .join("")}
        </div>
      `
      : "";

  const tempCardAttrs = historyEntity
    ? `class="dhw-center clickable" data-more-info="${escapeHtml(historyEntity)}" title="${escapeHtml(dp.history_tooltip)}"`
    : `class="dhw-center"`;

  return `
    <div class="modal-backdrop" data-action="close-dhw-modal">
      <div class="modal-card dhw-modal" onclick="event.stopPropagation()">
        <div class="header" style="margin-bottom:10px;">
          <div class="title-wrap">
            <div class="title">${escapeHtml(dp.title)}</div>
          </div>
          <div class="btn-row" style="align-items:center;gap:6px;">
            ${
              historyEntity
                ? `<button class="icon-btn" data-more-info="${escapeHtml(historyEntity)}" title="${escapeHtml(dp.history_tooltip)}" aria-label="${escapeHtml(dp.history_tooltip)}">${HISTORY_ICON}</button>`
                : ""
            }
            <button class="icon-btn" data-action="close-dhw-modal" aria-label="${escapeHtml(tr.controls.close)}">✕</button>
          </div>
        </div>

        <div class="chart-box">
          <div ${tempCardAttrs}>
            <div class="kpi-label">${escapeHtml(dp.current_top)}</div>
            <div class="dhw-temp-main">${fmtNum(bt7Temp, 1)}<span class="kpi-unit">°C</span></div>
            <div class="kpi-sub">${escapeHtml(dp.history_hint)}</div>
          </div>
          ${rangeBarHtml}
        </div>

        <div class="chart-box">
          <div class="dhw-config-row">
            <span>${escapeHtml(dp.mode_label)}: <strong>${escapeHtml(opModeLabel)}</strong></span>
            ${comfortMode ? `<span>${escapeHtml(dp.comfort_short)}: <strong>${escapeHtml(comfortMode)}</strong></span>` : ""}
          </div>
          ${comfortPillsHtml}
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
