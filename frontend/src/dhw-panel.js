/**
 * Dedicated Hot Water (DHW / CWU) micro-dashboard modal panel.
 */

import { renderDhwTankChart } from "./charts.js";
import { escapeHtml, fmtNum } from "./utils.js";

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

  const isHeatingDhw = live.mode === "dhw";
  const statusBadgeClass = isLuxActive || isHeatingDhw ? "attention" : "optimal";
  const statusBadgeLabel = isLuxActive
    ? dp.status_lux
    : isHeatingDhw
      ? dp.status_heating
      : dp.status_standby;

  // Scale 25 °C -> 65 °C for visual tank target gauge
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

  const blockers = Array.isArray(dhw.blockers) ? dhw.blockers : [];
  const blockersHtml = blockers.length
    ? blockers
        .map((b) => {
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
        })
        .join("")
    : `<div class="blocker-detail">${escapeHtml(dp.no_blockers_data)}</div>`;

  const boostBtnHtml = dhw.entity_id
    ? `<button class="nd-btn lux full-width ${isLuxActive ? "active" : ""}" data-action="dhw-boost" data-entity="${escapeHtml(dhw.entity_id)}" data-kind="${escapeHtml(dhw.kind || "water_heater")}" data-active="${isLuxActive ? "true" : "false"}">${escapeHtml(isLuxActive ? tr.controls.dhw_boost_active : tr.controls.dhw_boost)}</button>`
    : "";

  const comfortPillsHtml =
    comfortEid && comfortOptions.length
      ? `
        <div style="margin-top:10px;">
          <div class="kpi-label" style="margin-bottom:6px;">${escapeHtml(dp.comfort_mode)}</div>
          <div class="dhw-pills">
            ${comfortOptions
              .map((opt) => {
                const isCur = String(opt).toUpperCase() === String(comfortMode).toUpperCase();
                return `<button class="dhw-pill ${isCur ? "active" : ""}" data-action="dhw-comfort" data-entity="${escapeHtml(comfortEid)}" data-option="${escapeHtml(opt)}">${escapeHtml(opt)}</button>`;
              })
              .join("")}
          </div>
        </div>
      `
      : "";

  const historyButtons = [
    dhw.bt7_entity_id || tiles.dhw ? { eid: dhw.bt7_entity_id || tiles.dhw, label: "BT7 HW Top" } : null,
    dhw.bt6_entity_id ? { eid: dhw.bt6_entity_id, label: "BT6 HW Load" } : null,
    whEid ? { eid: whEid, label: "Water Heater" } : null,
  ]
    .filter((b, i, arr) => b && b.eid && arr.findIndex((x) => x.eid === b.eid) === i)
    .map((b) => `<button class="nd-btn" data-more-info="${escapeHtml(b.eid)}">${escapeHtml(b.label)}</button>`)
    .join("");

  return `
    <div class="modal-backdrop" data-action="close-dhw-modal">
      <div class="modal-card dhw-modal" onclick="event.stopPropagation()">
        <div class="header">
          <div class="title-wrap">
            <div class="title">${escapeHtml(dp.title)}</div>
          </div>
          <div class="btn-row" style="align-items:center;">
            <span class="badge ${statusBadgeClass}">${escapeHtml(statusBadgeLabel)}</span>
            <button class="nd-btn" data-action="close-dhw-modal">${escapeHtml(tr.controls.close)}</button>
          </div>
        </div>

        <div class="chart-box dhw-hero">
          <div class="dhw-hero-top">
            <div>
              <div class="kpi-label">${escapeHtml(dp.current_top)}</div>
              <div class="kpi-val" style="font-size:28px;">${fmtNum(bt7Temp, 1)}<span class="kpi-unit">°C</span></div>
              ${bt6Temp != null ? `<div class="kpi-sub">BT6 Load: ${fmtNum(bt6Temp, 1, "°C")}</div>` : ""}
            </div>
            <div style="text-align:right;">
              <div class="kpi-label">${escapeHtml(dp.expected_range)}</div>
              <div class="kpi-val" style="font-size:20px;justify-content:flex-end;">
                ${targetLow != null && targetHigh != null ? `${fmtNum(targetLow, 1)} – ${fmtNum(targetHigh, 1)}<span class="kpi-unit">°C</span>` : "—"}
              </div>
              <div class="kpi-sub">${escapeHtml(tr.modes[live.mode] || live.mode || "—")}</div>
            </div>
          </div>
          ${rangeBarHtml}
          <div style="margin-top:12px;">${boostBtnHtml}</div>
          ${comfortPillsHtml}
        </div>

        <div class="section-title">${escapeHtml(dp.blockers_title)}</div>
        <div class="chart-box blocker-list">
          ${blockersHtml}
        </div>

        <div class="section-title">${escapeHtml(dp.chart_title)}</div>
        ${renderDhwTankChart(attrs.history_24h, targetLow, targetHigh, tr)}

        ${
          historyButtons
            ? `
          <div class="section-title">${escapeHtml(dp.ha_history)}</div>
          <div class="btn-row">${historyButtons}</div>
        `
            : ""
        }
      </div>
    </div>
  `;
}
