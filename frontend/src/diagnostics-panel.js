/**
 * Diagnostics, recommendations, hardware health, and optimizer controls panel.
 */

import { renderDiagnosticChart, renderDhwTankChart } from "./charts.js";
import { escapeHtml, fmtNum } from "./utils.js";

export function renderDiagnosticsPanel({
  attrs,
  companions,
  hass,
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
  const problemHistory = Array.isArray(attrs.problem_history)
    ? attrs.problem_history.slice(-10).reverse()
    : [];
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
    const hmText =
      cal.agreement_pct != null
        ? `${fmtNum(cal.agreement_pct, 0, "%")} (${fmtNum(cal.calculated_th_kwh, 1)} / ${fmtNum(cal.nibe_hm_th_kwh, 1)} kWh)`
        : val.collecting;

    const compRows = comp?.metrics
      ? Object.values(comp.metrics)
          .filter((m) => m.baseline != null || m.current != null)
          .map((m) => {
            const label = val.metrics[m.key] || m.key;
            const dec = m.key === "starts_24h" ? 0 : (m.key.includes("pct") || m.key === "avg_outdoor_c") ? 1 : 2;
            const unit = m.key === "avg_outdoor_c" ? " °C" : "";
            const dStr =
              m.delta == null
                ? "—"
                : `${m.delta > 0 ? "+" : ""}${Number(m.delta).toFixed(dec)}${unit}${m.pct_change != null ? ` (${m.pct_change > 0 ? "+" : ""}${m.pct_change}%)` : ""}`;
            const cls = m.improved === true ? "delta-good" : m.improved === false ? "delta-bad" : "";
            return `<tr><td>${escapeHtml(label)}</td><td>${fmtNum(m.baseline, dec, unit.trim())}</td><td>${fmtNum(m.current, dec, unit.trim())}</td><td class="${cls}">${escapeHtml(dStr)}</td></tr>`;
          })
          .join("")
      : "";

    const rangeTxt = (lo, hi) =>
      lo != null && hi != null ? ` [${fmtNum(lo, 1)}..${fmtNum(hi, 1)}°C]` : "";
    const matchBadge =
      comp?.weather_match === "close"
        ? `<span class="delta-good">${escapeHtml(val.weather_close)}</span>`
        : comp?.weather_match === "moderate"
          ? `<span style="color:var(--nd-amber);font-weight:700;">${escapeHtml(val.weather_moderate)}</span>`
          : comp?.weather_match === "divergent"
            ? `<span class="delta-bad">${escapeHtml(val.weather_divergent)}</span>`
            : "";

    const baselineSelectHtml = savedBaselines.length
      ? `
        <div class="baseline-bar">
          <span style="font-size:12px;color:var(--nd-muted);">${escapeHtml(val.select_label)}:</span>
          <select class="nd-select" id="nd-baseline-select">
            ${savedBaselines
              .map((b) => {
                const label = `${b.name || b.id} (${fmtNum(b.avg_outdoor_c, 1, "°C")}, COP ${fmtNum(b.cop_24h, 2)})`;
                return `<option value="${escapeHtml(b.id)}" ${b.id === selectedBaselineId ? "selected" : ""}>${escapeHtml(label)}</option>`;
              })
              .join("")}
          </select>
          <button class="nd-btn" data-action="delete-baseline" data-baseline-id="${escapeHtml(selectedBaselineId)}">${escapeHtml(val.delete_btn)}</button>
          ${savedBaselines.length > 1 ? `<button class="nd-btn" data-action="clear-baseline">${escapeHtml(val.clear_btn)}</button>` : ""}
        </div>
      `
      : "";

    return `
      <div class="section-title">${escapeHtml(val.title)}</div>
      <div class="chart-box">
        <div class="banner" style="margin-bottom:8px;">
          <div class="banner-info">
            <span>${escapeHtml(val.power_src)}: <strong>${escapeHtml(cal.power_source || live.power_source || "—")}</strong></span>
            · <span>${escapeHtml(val.thermal_src)}: <strong>${escapeHtml(cal.thermal_source || live.thermal_source || "—")}</strong></span>
            · <span style="color:${cal.flow_sensor_ok ? "var(--nd-accent)" : "var(--nd-muted)"}">${escapeHtml(cal.flow_sensor_ok ? val.flow_ok : val.flow_wait)}</span>
            <div>${escapeHtml(val.hm_check)}: <strong>${escapeHtml(hmText)}</strong></div>
          </div>
        </div>
        <div class="baseline-bar">
          <input type="text" id="nd-baseline-name" class="nd-text-input" placeholder="${escapeHtml(val.name_placeholder)}" maxlength="48" />
          <button class="nd-btn primary" data-action="save-baseline" data-entity="${escapeHtml(companions.saveBaselineButton?.entity_id || "")}">${escapeHtml(val.save_btn)}</button>
        </div>
        ${baselineSelectHtml}
        ${
          comp
            ? `
          <div style="font-size:12px;display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px;margin-bottom:4px;">
            <span>${escapeHtml(val.weather_ctx)}: ${fmtNum(comp.baseline_outdoor_c, 1, "°C")}${escapeHtml(rangeTxt(comp.baseline_min_outdoor_c, comp.baseline_max_outdoor_c))} (${fmtNum(comp.baseline_sample_hours, 1, "h")}) → ${fmtNum(comp.current_outdoor_c, 1, "°C")}${escapeHtml(rangeTxt(comp.current_min_outdoor_c, comp.current_max_outdoor_c))} (${fmtNum(comp.current_sample_hours, 1, "h")})${matchBadge ? ` · ${matchBadge}` : ""}</span>
            ${
              comp.headline_savings_pct != null
                ? `<span>${escapeHtml(comp.headline_basis === "heating_el_kwh_per_hdd" ? val.headline_heating : val.headline)}: <strong class="${comp.headline_savings_pct >= 0 ? "delta-good" : "delta-bad"}">${comp.headline_savings_pct > 0 ? "-" : "+"}${Math.abs(comp.headline_savings_pct).toFixed(1)}%</strong></span>`
                : ""
            }
          </div>
          <table class="cmp-table">
            <thead><tr><th></th><th>${escapeHtml(comp.baseline_name || val.before)}</th><th>${escapeHtml(val.after)}</th><th>${escapeHtml(val.delta)}</th></tr></thead>
            <tbody>${compRows}</tbody>
          </table>
        `
            : `<div style="font-size:12px;color:var(--nd-muted);">${escapeHtml(val.progress_hint)} (${fmtNum(e24.sample_hours ?? 0, 1, "h")} / 24h)</div>`
        }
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
      <button class="tab ${activeTab === "home_dhw" ? "active" : ""}" data-action="tab" data-tab="home_dhw">${escapeHtml(tr.tabs.home_dhw)}</button>
      <button class="tab ${activeTab === "cop_energy" ? "active" : ""}" data-action="tab" data-tab="cop_energy">${escapeHtml(tr.tabs.cop_energy)}</button>
      <button class="tab ${activeTab === "brain" ? "active" : ""}" data-action="tab" data-tab="brain">${escapeHtml(tr.tabs.brain)}</button>
    </div>

    ${renderDiagnosticChart(attrs.history_24h, activeTab, tr)}

    ${renderValidationSection()}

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

    ${
      problemHistory.length
        ? `
          <div class="section-title">${escapeHtml(tr.sections.recent_history)} (${problemHistory.length})</div>
          ${problemHistory
            .map((item) => {
              const title = lang === "pl" ? item.title_pl || item.title_en : item.title_en || item.title_pl;
              const detail = lang === "pl" ? item.detail_pl || item.detail_en : item.detail_en || item.detail_pl;
              const dt = item.ts ? new Date(item.ts * 1000) : null;
              const timeStr = dt
                ? `${String(dt.getHours()).padStart(2, "0")}:${String(dt.getMinutes()).padStart(2, "0")}`
                : "—";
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
                    <span class="finding-meta">${escapeHtml(metaParts.join(" · "))}</span>
                  </div>
                  ${detail ? `<div class="finding-body">${escapeHtml(detail)}</div>` : ""}
                </div>
              `;
            })
            .join("")}
        `
        : ""
    }

    <div class="metrics-grid">
      <div class="kpi"><div class="kpi-label">${escapeHtml(tr.metrics.carnot)}</div><div class="kpi-val">${fmtNum(extra.carnot_efficiency_pct, 1, "%")}</div></div>
      <div class="kpi"><div class="kpi-label">${escapeHtml(tr.metrics.flow)}</div><div class="kpi-val">${live.bf1_flow != null ? fmtNum(live.bf1_flow, 1, "l/m") : live.eb101_charge_pump_speed != null ? fmtNum(live.eb101_charge_pump_speed, 0, "%") : "—"}</div></div>
      <div class="kpi"><div class="kpi-label">${escapeHtml(tr.metrics.hot_gas)}</div><div class="kpi-val">${fmtNum(live.bt14_hot_gas, 1, "°C")}</div></div>
      <div class="kpi"><div class="kpi-label">${escapeHtml(tr.metrics.evap_dep)}</div><div class="kpi-val">${fmtNum(extra.evaporator_depression, 1, "°C")}</div></div>
      <div class="kpi"><div class="kpi-label">${escapeHtml(tr.metrics.starts_24h)}</div><div class="kpi-val">${cycles.starts_24h ?? 0} (${fmtNum(cycles.avg_run_min_24h, 0, "m")})${extra.lifetime_cpr_starts != null ? ` / Σ ${extra.lifetime_cpr_starts}` : ""}</div></div>
      <div class="kpi"><div class="kpi-label">${escapeHtml(tr.metrics.defrosts_24h)}</div><div class="kpi-val">${cycles.defrosts_24h ?? 0} (${fmtNum(cycles.defrost_time_pct_24h, 1, "%")})</div></div>
      <div class="kpi"><div class="kpi-label">${escapeHtml(tr.metrics.dhw_decay)}</div><div class="kpi-val">${fmtNum(extra.dhw_decay_c_per_h, 2, "°C/h")}</div></div>
      <div class="kpi"><div class="kpi-label">${escapeHtml(tr.metrics.g12w_cheap)}</div><div class="kpi-val">${fmtNum(extra.cheap_share_pct, 1, "%")}</div></div>
      <div class="kpi"><div class="kpi-label">${escapeHtml(tr.metrics.cost_th)}</div><div class="kpi-val">${fmtNum(extra.cost_per_kwh_th, 2, "PLN")}</div></div>
      ${(() => {
        const anode = attrs.anode || {};
        const aStatus = anode.status || "no_telemetry";
        const aEid = (attrs.tile_entities || {}).anode || anode.source_entity_id || "";
        const aCls = aStatus === "ok" ? "good" : aStatus === "fault" ? "bad" : "";
        const aStates = tr.anode_states || {};
        const aVal = aStatus === "reported" && anode.raw_value != null
          ? String(anode.raw_value)
          : aStates[aStatus] || aStatus;
        const aSub = anode.raw_value != null
          ? `Reg 40074: ${anode.raw_value}`
          : anode.alarm_166_active
            ? "Alarm 166!"
            : aStates.no_alarm_166 || "No Alarm 166";
        return `<div class="kpi${aEid ? " clickable" : ""}"${aEid ? ` data-more-info="${escapeHtml(aEid)}"` : ""}><div class="kpi-label">${escapeHtml(tr.metrics.anode || "Titanium Anode (AA8)")}</div><div class="kpi-val ${aCls}">${escapeHtml(aVal)}</div><div class="kpi-sub">${escapeHtml(aSub)}</div></div>`;
      })()}
    </div>

    ${
      dhwBlockers.length || dhw.target_temp_low != null
        ? (() => {
            const historyButtons = [
              dhw.bt7_entity_id ? { eid: dhw.bt7_entity_id, label: "BT7 HW Top" } : null,
              dhw.bt6_entity_id ? { eid: dhw.bt6_entity_id, label: "BT6 HW Load" } : null,
              dhw.water_heater_entity_id ? { eid: dhw.water_heater_entity_id, label: "Water Heater" } : null,
            ]
              .filter((b, i, arr) => b && b.eid && arr.findIndex((x) => x.eid === b.eid) === i)
              .map((b) => `<button class="nd-btn" data-more-info="${escapeHtml(b.eid)}">${escapeHtml(b.label)}</button>`)
              .join("");

            const blockersHtml = dhwBlockers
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
              .join("");

            const comfortEid = dhw.comfort_select_entity_id || (dhw.kind === "select" ? dhw.entity_id : null);
            const comfortState = comfortEid ? hass?.states?.[comfortEid] : null;
            const comfortMode = comfortState?.state ?? dhw.comfort_mode ?? "";
            const comfortOptions = Array.isArray(comfortState?.attributes?.options)
              ? comfortState.attributes.options
              : Array.isArray(dhw.comfort_options)
                ? dhw.comfort_options
                : [];
            const comfortPillsHtml =
              comfortEid && comfortOptions.length
                ? `
                  <div class="chart-box" style="margin-bottom:10px;">
                    <div class="kpi-label" style="margin-bottom:6px;">${escapeHtml(dp.comfort_mode || "Comfort Mode (Reg 47041)")}</div>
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

            const anode = attrs.anode || {};
            const anodeDot = anode.status === "ok" ? "ok" : anode.status === "fault" ? "blocked" : "warning";
            const anodeDetail = lang === "pl" ? anode.detail_pl || anode.detail_en : anode.detail_en;
            const anodeRowHtml = anode.status
              ? `
                <div class="blocker-row">
                  <span class="blocker-dot ${anodeDot}"></span>
                  <div class="blocker-text">
                    <div class="blocker-title">${escapeHtml(tr.metrics.anode || "Titanium Anode (AA8)")} (Reg 40074)</div>
                    <div class="blocker-detail">${escapeHtml(anodeDetail || "")}</div>
                  </div>
                </div>
              `
              : "";

            const allDhwRowsHtml = `${anodeRowHtml}${blockersHtml}`;

            return `
              <div class="section-title">${escapeHtml(dp.debug_section_title || "Hot Water (DHW) Tank Diagnostics")}</div>
              ${renderDhwTankChart(attrs.history_24h, dhw.target_temp_low, dhw.target_temp_high, tr)}
              ${comfortPillsHtml}
              ${allDhwRowsHtml ? `<div class="chart-box blocker-list">${allDhwRowsHtml}</div>` : ""}
              ${historyButtons ? `<div class="btn-row" style="margin-bottom:14px;">${historyButtons}</div>` : ""}
            `;
          })()
        : ""
    }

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
