/**
 * Main NIBE Smart Debugger & Optimizer Lovelace Card Component.
 */

import { CARD_VERSION, PUMP_ICON } from "./constants.js";
import { renderDhwMicroDashboard } from "./dhw-panel.js";
import { renderDiagnosticsPanel } from "./diagnostics-panel.js";
import { CARD_STYLES } from "./styles.js";
import {
  discoverDiagnosticEntity,
  downloadLogSetFile,
  escapeHtml,
  findCompanionEntities,
  fmtNum,
  getLang,
  t,
} from "./utils.js";

export class NibeDebugCard extends HTMLElement {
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
      ...(config || {}),
      entity: config?.entity || undefined,
      layout: config?.layout || "expanded",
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
    const compParts = Object.keys(companions)
      .sort()
      .map((k) => {
        const c = companions[k];
        return c ? `${k}:${c.state}:${c.last_updated || ""}` : `${k}:null`;
      })
      .join("|");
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
      compParts,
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
      min_columns: 6,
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
            }, 12000);
            this._dhwPendingTimer?.unref?.();
            this.render();

            if (kind === "water_heater") {
              this._hass.callService("water_heater", "set_operation_mode", {
                entity_id: eid,
                operation_mode: isActive ? "heat_pump" : "high_demand",
              });
            } else {
              this._hass.callService("select", "select_option", {
                entity_id: eid,
                option: isActive ? "NORMAL" : "LUXURY",
              });
            }
          }
        } else if (action === "dhw-comfort") {
          const eid = el.getAttribute("data-entity");
          const option = el.getAttribute("data-option");
          if (eid && option && this._hass) {
            this._hass.callService("select", "select_option", {
              entity_id: eid,
              option,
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
              detail: { entityId },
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
            baseline_id: baseSelect.value,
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
            value: val,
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
    const modeText = tr.modes[live.mode] || live.mode || "—";
    const rawTitle = this._config?.name || attrs.friendly_name || tr.title_default;
    const title = this._config?.name
      ? rawTitle
      : rawTitle.replace(/\s+(Diagnostic Summary|Podsumowanie diagnostyki)$/i, "").trim() || tr.title_default;
    const companions = findCompanionEntities(this._hass, entityId);
    const isCompact = this._config?.layout === "compact";

    const fmtKpi = (val, decimals = 1, unit = "") => {
      if (val === null || val === undefined || Number.isNaN(Number(val))) {
        return "—";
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
    const dhwBoostActive = dhwBoost.kind === "water_heater"
      ? String(dhwWhState?.state || dhwBoost.mode || "").toLowerCase() === "high_demand"
      : dhwBoost.kind === "select"
        ? String(dhwComfortState?.state || dhwBoost.mode || "").toUpperCase() === "LUXURY"
        : Boolean(dhwBoost.active);
    const dhwTargetLow = dhwWhState?.attributes?.target_temp_low ?? dhwBoost.target_temp_low;
    const dhwTargetHigh = dhwWhState?.attributes?.target_temp_high ?? dhwBoost.target_temp_high;
    const dhwSub =
      dhwTargetLow != null && dhwTargetHigh != null
        ? `${fmtNum(dhwTargetLow, 0)}–${fmtNum(dhwTargetHigh, 0)} °C${live.bt6_hw_load != null ? ` · BT6 ${fmtNum(live.bt6_hw_load, 1)}°` : ""}`
        : live.bt7_hw_top != null && live.bt6_hw_load != null
          ? `BT6 ${fmtNum(live.bt6_hw_load, 1, "°C")}`
          : "";

    const tileAttrs = (baseClass, key) => {
      const eid = tiles[key];
      return eid
        ? `class="${baseClass} clickable" data-more-info="${escapeHtml(eid)}"`
        : `class="${baseClass}"`;
    };

    const tempStrip = `
      <div class="temp-grid">
        <div ${tileAttrs("temp-tile home", "home")}>
          <div class="kpi-label">${escapeHtml(tr.temps.home)}</div>
          <div class="kpi-val">${fmtKpi(homeTemp, 1, "°C")}</div>
          ${live.target_room_temp != null ? `<div class="kpi-sub">${escapeHtml(tr.temps.target)} ${fmtNum(live.target_room_temp, 1, "°C")}</div>` : ""}
        </div>
        <div class="temp-tile dhw clickable" data-action="open-dhw-modal">
          <div class="kpi-label">${escapeHtml(tr.temps.dhw)}${dhwBoostActive ? `<span class="lux-chip">LUX</span>` : ""}</div>
          <div class="kpi-val">${fmtKpi(dhwTemp, 1, "°C")}</div>
          ${dhwSub ? `<div class="kpi-sub">${escapeHtml(dhwSub)}</div>` : ""}
        </div>
        <div ${tileAttrs("temp-tile heating", "heating")}>
          <div class="kpi-label">${escapeHtml(tr.temps.heating)}</div>
          <div class="kpi-val">${fmtKpi(heatingTemp, 1, "°C")}</div>
          ${live.calc_supply_s1 != null ? `<div class="kpi-sub">S1 ${fmtNum(live.calc_supply_s1, 1, "°C")}</div>` : ""}
        </div>
      </div>
    `;

    const buildKpiStrip = (compact) => `
      <div class="kpi-grid ${compact ? "compact" : ""}">
        ${
          compact
            ? ""
            : `
        <div ${tileAttrs("kpi", "cop_now")}>
          <div class="kpi-label">${escapeHtml(tr.kpi.cop_now)}</div>
          <div class="kpi-val ${(live.cop || 0) >= 3.2 ? "good" : live.cop ? "warn" : ""}">${fmtKpi(live.cop, 2)}</div>
        </div>
        `
        }
        <div ${tileAttrs("kpi", "cop_24h")}>
          <div class="kpi-label">${escapeHtml(tr.kpi.cop_24h)}</div>
          <div class="kpi-val ${(e24.cop_24h || 0) >= 3.2 ? "good" : ""}">${fmtKpi(e24.cop_24h, 2)}</div>
          ${e24.cop_window_hours != null ? `<div class="kpi-sub">${fmtNum(e24.cop_window_hours, 1, "h")}</div>` : ""}
        </div>
        <div ${tileAttrs("kpi", "heating_24h")}>
          <div class="kpi-label">${escapeHtml(tr.kpi.heating_24h)}</div>
          <div class="kpi-val">${fmtKpi(e24.heating_el_kwh, 1, "kWh")}</div>
          ${(e24.heating_th_kwh != null || e24.heating_share_pct != null)
            ? `<div class="kpi-sub">${e24.heating_share_pct != null ? fmtNum(e24.heating_share_pct, 0, "%") : ""}${e24.heating_th_kwh != null ? ` → ${fmtNum(e24.heating_th_kwh, 1, "kWh th")}` : ""}</div>`
            : ""}
        </div>
        <div ${tileAttrs("kpi", "dhw_24h")}>
          <div class="kpi-label">${escapeHtml(tr.kpi.dhw_24h)}</div>
          <div class="kpi-val">${fmtKpi(e24.dhw_el_kwh, 1, "kWh")}</div>
          ${(e24.dhw_th_kwh != null || e24.dhw_share_pct != null)
            ? `<div class="kpi-sub">${e24.dhw_share_pct != null ? fmtNum(e24.dhw_share_pct, 0, "%") : ""}${e24.dhw_th_kwh != null ? ` → ${fmtNum(e24.dhw_th_kwh, 1, "kWh th")}` : ""}</div>`
            : ""}
        </div>
        ${
          compact
            ? ""
            : `
        <div ${tileAttrs("kpi", "immersion_24h")}>
          <div class="kpi-label">${escapeHtml(tr.kpi.immersion_24h)}</div>
          <div class="kpi-val ${(e24.immersion_el_kwh || 0) > 0.2 ? "bad" : "good"}">${fmtKpi(e24.immersion_el_kwh, 2, "kWh")}</div>
        </div>
        <div ${tileAttrs("kpi", "delta_t")}>
          <div class="kpi-label">${escapeHtml(tr.kpi.delta_t)}</div>
          <div class="kpi-val">${fmtKpi(live.delta_t, 1, "°C")}</div>
        </div>
        <div ${tileAttrs("kpi", "cost_24h")}>
          <div class="kpi-label">${escapeHtml(tr.kpi.cost_24h)}</div>
          <div class="kpi-val">${fmtKpi(e24.cost_pln, 2, "PLN")}</div>
          ${(() => {
            const parts = [];
            if ((e24.battery_covered_el_kwh || 0) > 0.05) parts.push(`BAT ${fmtNum(e24.battery_covered_el_kwh, 1)}`);
            if ((e24.pv_covered_el_kwh || 0) > 0.05) parts.push(`PV ${fmtNum(e24.pv_covered_el_kwh, 1)}`);
            return parts.length ? `<div class="kpi-sub">${escapeHtml(parts.join(" · "))} kWh</div>` : "";
          })()}
        </div>
        <div ${tileAttrs("kpi", "score")}>
          <div class="kpi-label">${escapeHtml(tr.kpi.score)}</div>
          <div class="kpi-val ${(attrs.health_score || 0) >= 85 ? "good" : "warn"}">${attrs.health_score ?? 100}<span class="kpi-unit">%</span></div>
        </div>
        `
        }
      </div>
    `;

    const fullPanel = renderDiagnosticsPanel({
      attrs,
      companions,
      hass: this._hass,
      lang,
      tr,
      activeTab: this._activeTab,
    });

    this.shadowRoot.innerHTML = `
      <style>${CARD_STYLES}</style>
      <ha-card>
        <div class="header">
          <div class="title-wrap">
            <div class="icon-box">${PUMP_ICON}</div>
            <div class="title-meta">
              <div class="title">${escapeHtml(title)}</div>
              <div class="subtitle">${escapeHtml(modeText)} · BT1 ${fmtNum(live.bt1_outdoor, 1, "°C")} · ${fmtNum(live.cpr_freq, 0, "Hz")} · DM ${fmtNum(live.degree_minutes, 0)}</div>
            </div>
          </div>
          <span class="badge ${escapeHtml(statusKey)}">${escapeHtml(statusText)}</span>
        </div>

        ${tempStrip}
        ${buildKpiStrip(isCompact)}

        ${
          isCompact
            ? `<button class="nd-btn primary full-width" data-action="open-modal">${escapeHtml(tr.controls.expand)}</button>`
            : fullPanel
        }
      </ha-card>
      ${
        isCompact && this._modalOpen
          ? `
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
      `
          : ""
      }
      ${
        this._dhwModalOpen
          ? renderDhwMicroDashboard({ attrs, hass: this._hass, lang, tr, dhwPending: this._dhwBoostPending })
          : ""
      }
    `;

    this._bindEvents(attrs);
    const modalEl = this.shadowRoot.querySelector?.(".modal-card");
    if (modalEl && prevModalScroll > 0) {
      modalEl.scrollTop = prevModalScroll;
    }
  }
}
