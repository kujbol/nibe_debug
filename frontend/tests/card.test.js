import { describe, it } from "node:test";
import assert from "node:assert";

if (typeof globalThis.HTMLElement === "undefined") {
  globalThis.HTMLElement = class {
    attachShadow() {
      this.shadowRoot = {
        innerHTML: "",
        getElementById: () => null,
        querySelectorAll: () => [],
      };
      return this.shadowRoot;
    }
  };
}

const { NibeDebugCard } = await import("../src/card.js");

describe("Frontend Card - NibeDebugCard", () => {
  it("renders Polish KPIs and recommendations when hass.language is pl", () => {
    const card = new NibeDebugCard();
    card.setConfig({ layout: "expanded" });
    card.hass = {
      language: "pl",
      states: {
        "sensor.nibe_diagnostic_summary": {
          entity_id: "sensor.nibe_diagnostic_summary",
          state: "attention",
          attributes: {
            health_score: 82,
            live: { mode: "space_heating", bt1_outdoor: 2.1, cpr_freq: 40, degree_minutes: -110, cop: 3.85, delta_t: 5.2, bf1_flow: 16.4, bt14_hot_gas: 65.0 },
            energy_24h: { cop_24h: 3.72, heating_el_kwh: 11.4, dhw_el_kwh: 3.2, immersion_el_kwh: 0.0, cost_pln: 11.2 },
            cycles_24h: { starts_24h: 6, avg_run_min_24h: 120, defrosts_24h: 2, defrost_time_pct_24h: 1.5 },
            extra_metrics: { carnot_efficiency_pct: 47.5, evaporator_depression: 4.1, dhw_decay_c_per_h: 0.45, cheap_share_pct: 68.0, cost_per_kwh_th: 0.21 },
            telemetry_readiness: { log_set_enabled: 20, log_set_total: 20, total_enabled_entities: 31, bus_saturated: false },
            recommendations: [
              { severity: "warning", menu_ref: "Menu 4.9.2", register: 47376, title_en: "Test EN", title_pl: "Obniż próg grzałki", detail_en: "EN", detail_pl: "Ustaw -7°C" },
            ],
            hardware_alerts: [],
            optimizer: { smart_optimizer: false, immersion_guard: true, g12w_thermal_shift: true },
            log_set_content: "[NIBL;20261208;9350]\r\n",
            history_24h: [],
          },
        },
      },
    };

    const html = card.shadowRoot.innerHTML;
    assert.ok(html.includes("Chwilowe COP"));
    assert.ok(html.includes("3.85"));
    assert.ok(html.includes("Obniż próg grzałki"));
    assert.ok(html.includes("Pobierz LOG.SET"));
    assert.strictEqual(card.getCardSize(), 8);
  });

  it("supports compact layout sizing", () => {
    const card = new NibeDebugCard();
    card.setConfig({ layout: "compact" });
    assert.strictEqual(card.getCardSize(), 3);
  });
});
