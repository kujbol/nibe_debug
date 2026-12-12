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
            energy_24h: { cop_24h: 3.72, heating_el_kwh: 11.4, dhw_el_kwh: 3.2, heating_share_pct: 78.1, dhw_share_pct: 21.9, immersion_el_kwh: 0.0, cost_pln: 11.2, sample_hours: 24.0 },
            cycles_24h: { starts_24h: 6, avg_run_min_24h: 120, defrosts_24h: 2, defrost_time_pct_24h: 1.5 },
            extra_metrics: { carnot_efficiency_pct: 47.5, evaporator_depression: 4.1, dhw_decay_c_per_h: 0.45, cheap_share_pct: 68.0, cost_per_kwh_th: 0.21 },
            calibration: { status: "calibrated", agreement_pct: 96.5, nibe_hm_th_kwh: 56.0, calculated_th_kwh: 54.0, power_source: "eb101_current", flow_sensor_ok: true },
            saved_baselines: [
              { id: "snap_1", name: "Dzień 1", avg_outdoor_c: 2.0, cop_24h: 3.1 },
              { id: "snap_2", name: "Krzywa 3", avg_outdoor_c: 1.0, cop_24h: 3.72 },
            ],
            selected_baseline_id: "snap_1",
            baseline_comparison: {
              baseline_id: "snap_1",
              baseline_name: "Dzień 1",
              captured_at: "2026-12-09T08:00:00+01:00",
              baseline_outdoor_c: 2.0,
              current_outdoor_c: 1.0,
              baseline_min_outdoor_c: -0.5,
              baseline_max_outdoor_c: 4.5,
              current_min_outdoor_c: -1.5,
              current_max_outdoor_c: 3.5,
              outdoor_delta_c: -1.0,
              weather_match: "close",
              baseline_sample_hours: 24.0,
              current_sample_hours: 24.0,
              headline_savings_pct: 18.5,
              metrics: {
                avg_outdoor_c: { key: "avg_outdoor_c", baseline: 2.0, current: 1.0, delta: -1.0, pct_change: null, improved: null, higher_is_better: null },
                el_kwh_per_hdd: { key: "el_kwh_per_hdd", baseline: 1.2, current: 0.98, delta: -0.22, pct_change: -18.3, improved: true },
                cop_24h: { key: "cop_24h", baseline: 3.1, current: 3.72, delta: 0.62, pct_change: 20.0, improved: true },
              },
            },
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
    assert.ok(html.includes("Delta-T"));
    assert.ok(html.includes("Ocena"));
    assert.ok(html.includes("Dom"));
    assert.ok(html.includes("Ciepła woda"));
    assert.ok(html.includes("Woda CO"));
    assert.ok(html.includes("78 %"));
    assert.ok(html.includes("Walidacja pomiaru"));
    assert.ok(html.includes('id="nd-baseline-select"'));
    assert.ok(html.includes("Śr. temp. zewn. BT1"));
    assert.ok(html.includes("Zbliżona pogoda"));
    assert.ok(html.includes("-18.5%"));
    assert.ok(html.includes("Obniż próg grzałki"));
    assert.ok(html.includes("Pobierz LOG.SET"));
    assert.strictEqual(card.getCardSize(), 8);
  });

  it("supports compact layout sizing and grid options", () => {
    const card = new NibeDebugCard();
    card.setConfig({ layout: "compact" });
    assert.strictEqual(card.getCardSize(), 3);
    assert.deepStrictEqual(card.getGridOptions(), { columns: 12, min_columns: 6 });
  });

  it("renders simplified 3+3 compact layout and omits instant cop, immersion, delta-t, cost, and score", () => {
    const card = new NibeDebugCard();
    card.setConfig({ layout: "compact" });
    card.hass = {
      language: "pl",
      states: {
        "sensor.nibe_diagnostic_summary": {
          entity_id: "sensor.nibe_diagnostic_summary",
          state: "optimal",
          attributes: {
            friendly_name: "NIBE BA-SVM 10-200 Diagnostic Summary",
            health_score: 95,
            live: { mode: "idle", room_temp: 21.4, target_room_temp: 21.0, bt7_hw_top: 48.2, effective_supply: 31.5, delta_t: 4.5, cop: 3.9 },
            energy_24h: { cop_24h: 3.6, heating_el_kwh: 14.0, dhw_el_kwh: 3.0, immersion_el_kwh: 0.0, cost_pln: 12.99 },
          },
        },
      },
    };
    const html = card.shadowRoot.innerHTML;
    assert.ok(!html.includes("10-200 Diagnostic Summary"));
    assert.ok(html.includes(">NIBE BA-SVM 10-200<"));
    assert.ok(html.includes('<span class="kpi-unit">kWh</span>'));
    assert.ok(html.includes("Dom"));
    assert.ok(html.includes("21.4"));
    assert.ok(html.includes("Ciepła woda"));
    assert.ok(html.includes("48.2"));
    assert.ok(html.includes("Woda CO"));
    assert.ok(html.includes("31.5"));
    assert.ok(html.includes("COP 24h"));
    assert.ok(html.includes("CO 24h"));
    assert.ok(html.includes("CWU 24h"));
    assert.ok(!html.includes("Chwilowe COP"));
    assert.ok(!html.includes("Grzałka 24h"));
    assert.ok(!html.includes("Delta-T"));
    assert.ok(!html.includes("Koszt 24h"));
    assert.ok(!html.includes("Ocena"));
    assert.ok(html.includes("full-width"));
  });

  it("attaches data-more-info on tiles and dispatches hass-more-info on click", () => {
    const dispatched = [];
    const handlers = {};
    const card = new NibeDebugCard();
    card.dispatchEvent = (ev) => {
      dispatched.push(ev);
      return true;
    };
    card.shadowRoot.querySelectorAll = (selector) => {
      if (selector === "[data-more-info]") {
        return [
          {
            getAttribute: (attr) => (attr === "data-more-info" ? "climate.vvm320_climate_system_s1" : null),
            addEventListener: (name, fn) => {
              handlers[name] = fn;
            },
          },
        ];
      }
      return [];
    };

    card.setConfig({ layout: "expanded" });
    card.hass = {
      language: "pl",
      states: {
        "sensor.nibe_diagnostic_summary": {
          entity_id: "sensor.nibe_diagnostic_summary",
          state: "optimal",
          attributes: {
            health_score: 95,
            live: { mode: "idle", room_temp: 21.2 },
            energy_24h: { cop_24h: 3.61, cost_pln: 12.99 },
            tile_entities: {
              home: "climate.vvm320_climate_system_s1",
              cop_24h: "sensor.nibe_24h_cop",
              cost_24h: "sensor.nibe_24h_estimated_cost",
            },
          },
        },
      },
    };

    const html = card.shadowRoot.innerHTML;
    assert.ok(html.includes('data-more-info="climate.vvm320_climate_system_s1"'));
    assert.ok(html.includes('data-more-info="sensor.nibe_24h_cop"'));
    assert.ok(html.includes('data-more-info="sensor.nibe_24h_estimated_cost"'));

    handlers.click({ stopPropagation: () => {} });
    assert.strictEqual(dispatched.length, 1);
    assert.strictEqual(dispatched[0].type, "hass-more-info");
    assert.strictEqual(dispatched[0].detail.entityId, "climate.vvm320_climate_system_s1");
  });

  it("skips re-render on unrelated hass updates and preserves modal scrollTop", () => {
    const card = new NibeDebugCard();
    let renderCount = 0;
    const origRender = card.render.bind(card);
    card.render = () => {
      renderCount += 1;
      origRender();
    };
    const modalEl = { scrollTop: 320 };
    card.shadowRoot.querySelector = (sel) => (sel === ".modal-card" ? modalEl : null);

    card.setConfig({ layout: "expanded" });
    card.hass = {
      language: "pl",
      states: {
        "sensor.nibe_diagnostic_summary": {
          entity_id: "sensor.nibe_diagnostic_summary",
          state: "optimal",
          last_updated: "2026-12-12T20:10:00Z",
          attributes: { updated_at: "2026-12-12T20:10:00+01:00", live: {}, energy_24h: {} },
        },
        "sensor.unrelated_clock": { state: "20:10:00", last_updated: "2026-12-12T20:10:00Z" },
      },
    };
    assert.strictEqual(renderCount, 1);

    // Unrelated entity changes -> render skipped!
    card.hass = {
      language: "pl",
      states: {
        "sensor.nibe_diagnostic_summary": {
          entity_id: "sensor.nibe_diagnostic_summary",
          state: "optimal",
          last_updated: "2026-12-12T20:10:00Z",
          attributes: { updated_at: "2026-12-12T20:10:00+01:00", live: {}, energy_24h: {} },
        },
        "sensor.unrelated_clock": { state: "20:10:01", last_updated: "2026-12-12T20:10:01Z" },
      },
    };
    assert.strictEqual(renderCount, 1);

    // Relevant summary entity updates -> renders and restores modalEl.scrollTop
    card.hass = {
      language: "pl",
      states: {
        "sensor.nibe_diagnostic_summary": {
          entity_id: "sensor.nibe_diagnostic_summary",
          state: "optimal",
          last_updated: "2026-12-12T20:10:30Z",
          attributes: { updated_at: "2026-12-12T20:10:30+01:00", live: {}, energy_24h: {} },
        },
      },
    };
    assert.strictEqual(renderCount, 2);
    assert.strictEqual(modalEl.scrollTop, 320);
  });

  it("renders DHW Lux Boost button and toggles water_heater operation_mode on click", () => {
    const serviceCalls = [];
    const handlers = [];
    const card = new NibeDebugCard();
    card.shadowRoot.querySelectorAll = (sel) => {
      if (sel === "[data-action]") {
        const fakeBtn = {
          attrs: {
            "data-action": "dhw-boost",
            "data-entity": "water_heater.kotlownia_vvm320_hot_water",
            "data-kind": "water_heater",
            "data-active": "false",
          },
          getAttribute: (k) => fakeBtn.attrs[k] ?? null,
          addEventListener: (_ev, fn) => handlers.push({ el: fakeBtn, fn }),
        };
        return [fakeBtn];
      }
      return [];
    };

    card.setConfig({ layout: "compact" });
    card.hass = {
      language: "pl",
      callService: (domain, service, data) => serviceCalls.push({ domain, service, data }),
      states: {
        "water_heater.kotlownia_vvm320_hot_water": {
          entity_id: "water_heater.kotlownia_vvm320_hot_water",
          state: "heat_pump",
          last_updated: "2026-12-12T20:45:00Z",
          attributes: { operation_list: ["high_demand", "heat_pump"] },
        },
        "sensor.nibe_diagnostic_summary": {
          entity_id: "sensor.nibe_diagnostic_summary",
          state: "optimal",
          attributes: {
            live: { mode: "idle" },
            energy_24h: {},
            dhw_boost: {
              entity_id: "water_heater.kotlownia_vvm320_hot_water",
              kind: "water_heater",
              active: false,
              mode: "heat_pump",
            },
          },
        },
      },
    };

    const html = card.shadowRoot.innerHTML;
    assert.ok(html.includes("Szybkie grzanie CWU (Lux)"));
    assert.ok(!html.includes('class="nd-btn primary full-width"'));

    handlers[0].fn({ stopPropagation: () => {} });
    assert.strictEqual(serviceCalls.length, 1);
    assert.strictEqual(serviceCalls[0].domain, "water_heater");
    assert.strictEqual(serviceCalls[0].service, "set_operation_mode");
    assert.strictEqual(serviceCalls[0].data.operation_mode, "high_demand");

    // When active, click turns it back to heat_pump
    handlers[0].el.attrs["data-active"] = "true";
    handlers[0].fn({ stopPropagation: () => {} });
    assert.strictEqual(serviceCalls[1].data.operation_mode, "heat_pump");
  });
});
