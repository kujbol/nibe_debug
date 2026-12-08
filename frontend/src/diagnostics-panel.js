/**
 * Diagnostics, recommendations, hardware health, and optimizer controls panel.
 */

import { renderDiagnosticChart } from "./charts.js";
import { escapeHtml, fmtNum } from "./utils.js";

export function renderDiagnosticsPanel({
  attrs,
  companions,
  lang,
  tr,
  activeTab,
}) {
  const live = attrs.live || {};
  const e24 = attrs.energy_24h || {};
  const cycles = attrs.cycles_24h || {};
  const extra = attrs.extra_metrics || {};
  const ready = attrs.telemetry_readiness || {};
  const recs = Array.isArray(attrs.recommendations) ? attrs.recommendations : [];
  const alerts = Array.isArray(attrs.hardware_alerts) ? attrs.hardware_alerts : [];
  const opt = attrs.optimizer || {};

  const busHealthy = !ready.bus_saturated;
  const logSetCount = ready.log_set_enabled ?? 0;
  const logSetTotal = ready.log_set_total ?? 20;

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
        · <span style="color:${busHealthy ? "var(--nd-accent)" : "var(--nd-amber)"}">${escapeHtml(busHealthy ? tr.telemetry.bus_ok : tr.telemetry.bus_high)} (${ready.total_enabled_entities ?? 0})</span>
        <div style="color:var(--nd-muted);font-size:11px;">${escapeHtml(tr.telemetry.usb_hint)}</div>
      </div>
      <div class="btn-row">
        ${companions.enableButton ? `<button class="nd-btn" data-action="press" data-entity="${escapeHtml(companions.enableButton.entity_id)}">${escapeHtml(tr.telemetry.enable_btn)}</button>` : ""}
        <button class="nd-btn primary" data-action="download-logset">${escapeHtml(tr.telemetry.download_btn)}</button>
      </div>
    </div>

    <div class="tabs">
      <button class="tab ${activeTab === "temps" ? "active" : ""}" data-action="tab" data-tab="temps">${escapeHtml(tr.tabs.temps)}</button>
      <button class="tab ${activeTab === "cop_energy" ? "active" : ""}" data-action="tab" data-tab="cop_energy">${escapeHtml(tr.tabs.cop_energy)}</button>
      <button class="tab ${activeTab === "brain" ? "active" : ""}" data-action="tab" data-tab="brain">${escapeHtml(tr.tabs.brain)}</button>
    </div>

    ${renderDiagnosticChart(attrs.history_24h, activeTab, tr)}

    <div class="section-title">${escapeHtml(tr.sections.recommendations)} (${recs.length})</div>
    ${
      recs.length
        ? recs
            .map((r) => {
              const title = lang === "pl" ? r.title_pl || r.title_en : r.title_en;
              const detail = lang === "pl" ? r.detail_pl || r.detail_en : r.detail_en;
              return `
                <div class="finding ${escapeHtml(r.severity || "info")}">
                  <div class="finding-head">
                    <span>${escapeHtml(title)}</span>
                    <span class="finding-meta">${escapeHtml(r.menu_ref || "")} · Reg ${escapeHtml(r.register || "")}</span>
                  </div>
                  <div class="finding-body">${escapeHtml(detail)}</div>
                </div>
              `;
            })
            .join("")
        : `<div class="finding info"><div class="finding-body">${escapeHtml(tr.sections.no_recs)}</div></div>`
    }

    <div class="section-title">${escapeHtml(tr.sections.hardware)}</div>
    ${
      alerts.length
        ? alerts
            .map((a) => {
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
            })
            .join("")
        : `<div class="finding info"><div class="finding-body">${escapeHtml(tr.sections.no_alerts)}</div></div>`
    }

    <div class="metrics-grid">
      <div class="kpi"><div class="kpi-label">${escapeHtml(tr.metrics.carnot)}</div><div class="kpi-val">${fmtNum(extra.carnot_efficiency_pct, 1, "%")}</div></div>
      <div class="kpi"><div class="kpi-label">${escapeHtml(tr.metrics.flow)}</div><div class="kpi-val">${fmtNum(live.bf1_flow, 1, "l/m")}</div></div>
      <div class="kpi"><div class="kpi-label">${escapeHtml(tr.metrics.hot_gas)}</div><div class="kpi-val">${fmtNum(live.bt14_hot_gas, 1, "°C")}</div></div>
      <div class="kpi"><div class="kpi-label">${escapeHtml(tr.metrics.evap_dep)}</div><div class="kpi-val">${fmtNum(extra.evaporator_depression, 1, "°C")}</div></div>
      <div class="kpi"><div class="kpi-label">${escapeHtml(tr.metrics.starts_24h)}</div><div class="kpi-val">${cycles.starts_24h ?? 0} (${fmtNum(cycles.avg_run_min_24h, 0, "m")})</div></div>
      <div class="kpi"><div class="kpi-label">${escapeHtml(tr.metrics.defrosts_24h)}</div><div class="kpi-val">${cycles.defrosts_24h ?? 0} (${fmtNum(cycles.defrost_time_pct_24h, 1, "%")})</div></div>
      <div class="kpi"><div class="kpi-label">${escapeHtml(tr.metrics.dhw_decay)}</div><div class="kpi-val">${fmtNum(extra.dhw_decay_c_per_h, 2, "°C/h")}</div></div>
      <div class="kpi"><div class="kpi-label">${escapeHtml(tr.metrics.g12w_cheap)}</div><div class="kpi-val">${fmtNum(extra.cheap_share_pct, 1, "%")}</div></div>
      <div class="kpi"><div class="kpi-label">${escapeHtml(tr.metrics.cost_th)}</div><div class="kpi-val">${fmtNum(extra.cost_per_kwh_th, 2, "PLN")}</div></div>
    </div>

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
