/**
 * Visual Lovelace card editor for NIBE Smart Debugger card.
 */

export class NibeDebugCardEditor extends HTMLElement {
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
        composed: true,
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
            ${summaryEntities
              .map(
                (eid) =>
                  `<option value="${eid}" ${this._config.entity === eid ? "selected" : ""}>${eid}</option>`
              )
              .join("")}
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
      this._emitChange(val ? { entity: val } : { entity: undefined });
    });
    this.shadowRoot.getElementById("name")?.addEventListener("input", (e) => {
      this._emitChange({ name: e.target.value });
    });
    this.shadowRoot.getElementById("layout")?.addEventListener("change", (e) => {
      this._emitChange({ layout: e.target.value });
    });
  }
}
