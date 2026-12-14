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

    handlers.click({ stopPropagation: () => { } });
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

  it("opens DHW micro-dashboard from Hot Water tile with expected range, blockers, chart, and boost controls", () => {
    const serviceCalls = [];
    const handlers = {};
    const card = new NibeDebugCard();
    card.shadowRoot.querySelectorAll = (sel) => {
      if (sel === "[data-action]") {
        const fakeBoostBtn = {
          attrs: {
            "data-action": "dhw-boost",
            "data-entity": "water_heater.kotlownia_vvm320_hot_water",
            "data-kind": "water_heater",
            "data-active": "false",
          },
          getAttribute: (k) => fakeBoostBtn.attrs[k] ?? null,
          addEventListener: (_ev, fn) => {
            handlers.boost = fn;
            handlers.boostEl = fakeBoostBtn;
          },
        };
        const fakeComfortBtn = {
          attrs: {
            "data-action": "dhw-comfort",
            "data-entity": "select.hot_water_comfort_mode_47041",
            "data-option": "LUXURY",
          },
          getAttribute: (k) => fakeComfortBtn.attrs[k] ?? null,
          addEventListener: (_ev, fn) => {
            handlers.comfort = fn;
          },
        };
        return [fakeBoostBtn, fakeComfortBtn];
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
          attributes: {
            operation_list: ["high_demand", "heat_pump"],
            target_temp_low: 39.0,
            target_temp_high: 43.0,
            current_temperature: 43.7,
          },
        },
        "select.hot_water_comfort_mode_47041": {
          entity_id: "select.hot_water_comfort_mode_47041",
          state: "NORMAL",
          last_updated: "2026-12-12T20:45:00Z",
          attributes: { options: ["ECONOMY", "NORMAL", "LUXURY", "SMART CONTROL"] },
        },
        "sensor.nibe_diagnostic_summary": {
          entity_id: "sensor.nibe_diagnostic_summary",
          state: "optimal",
          attributes: {
            live: { mode: "idle", bt7_hw_top: 43.7, bt6_hw_load: 43.5 },
            energy_24h: {},
            history_24h: [
              { ts: 1765560000, bt7: 41.2, bt6: 40.8, cheap: true },
              { ts: 1765563600, bt7: 43.7, bt6: 43.5, cheap: false },
            ],
            dhw_boost: {
              entity_id: "water_heater.kotlownia_vvm320_hot_water",
              kind: "water_heater",
              active: false,
              mode: "heat_pump",
              water_heater_entity_id: "water_heater.kotlownia_vvm320_hot_water",
              target_temp_low: 39.0,
              target_temp_high: 43.0,
              comfort_select_entity_id: "select.hot_water_comfort_mode_47041",
              comfort_mode: "NORMAL",
              comfort_options: ["ECONOMY", "NORMAL", "LUXURY", "SMART CONTROL"],
              bt7_entity_id: "sensor.bt7_hw_top_40013",
              bt6_entity_id: "sensor.bt6_hw_load_40014",
              blockers: [
                {
                  id: "immersion_limit",
                  status: "warning",
                  label_pl: "Limit grzałki elektrycznej (47212)",
                  detail_pl: "Ustawiono 0 kW — tylko sprężarka",
                },
              ],
            },
          },
        },
      },
    };

    // Standalone footer LUX button removed; Hot Water tile opens DHW micro-dashboard
    const compactHtml = card.shadowRoot.innerHTML;
    assert.ok(compactHtml.includes('class="nd-btn primary full-width"'));
    assert.ok(!compactHtml.includes("Szybkie grzanie CWU (Lux)"));
    assert.ok(compactHtml.includes('data-action="open-dhw-modal"'));
    assert.ok(compactHtml.includes("39–43 °C"));

    // Open concise daily DHW micro-dashboard modal (HA radial gauge style)
    card._dhwModalOpen = true;
    card.render();
    const modalHtml = card.shadowRoot.innerHTML;
    assert.ok(modalHtml.includes("Ciepła woda (CWU)"));
    assert.ok(modalHtml.includes("dhw-dial-svg"));
    assert.ok(modalHtml.includes("39–43"));
    assert.ok(modalHtml.includes("Profil: NORMAL"));
    assert.ok(modalHtml.includes("Szybkie grzanie CWU (Lux)"));
    assert.ok(modalHtml.includes("Gotowe — tylko sprężarka (grzałka 0 kW)"));
    assert.ok(modalHtml.includes('data-more-info="sensor.bt7_hw_top_40013"'));
    // Permanent comfort pills, detailed 5-rule breakdown & DHW chart are NOT shown in compact daily popup
    assert.ok(!modalHtml.includes('data-action="dhw-comfort"'));
    assert.ok(!modalHtml.includes("Diagnostyka zasobnika CWU i blokad"));
    assert.ok(!modalHtml.includes("Ustawiono 0 kW — tylko sprężarka"));

    // Expanded/full diagnostics console includes permanent comfort pills + DHW debugging chart + blockers
    card.setConfig({ layout: "expanded" });
    const expandedHtml = card.shadowRoot.innerHTML;
    assert.ok(expandedHtml.includes("Diagnostyka zasobnika CWU i blokad"));
    assert.ok(expandedHtml.includes("Ustawiono 0 kW — tylko sprężarka"));
    assert.ok(expandedHtml.includes("Zakres docelowy"));
    assert.ok(expandedHtml.includes('data-action="dhw-comfort"'));
    assert.ok(expandedHtml.includes('data-more-info="sensor.bt6_hw_load_40014"'));

    handlers.boost({ stopPropagation: () => { } });
    assert.strictEqual(serviceCalls.length, 1);
    assert.strictEqual(serviceCalls[0].domain, "water_heater");
    assert.strictEqual(serviceCalls[0].service, "set_operation_mode");
    assert.strictEqual(serviceCalls[0].data.operation_mode, "high_demand");
    assert.ok(card.shadowRoot.innerHTML.includes("Wysyłanie do NIBE..."));

    handlers.comfort({ stopPropagation: () => { } });
    assert.strictEqual(serviceCalls.length, 2);
    assert.strictEqual(serviceCalls[1].domain, "select");
    assert.strictEqual(serviceCalls[1].service, "select_option");
    assert.strictEqual(serviceCalls[1].data.option, "LUXURY");

    // Verify stratified BT6 (17.4 °C) does not pull BT7 (40.4 °C) dot to bottom-left,
    // and active Temporary Lux shows ~55 °C target instead of stale 39–43 °C.
    card.setConfig({ layout: "compact" });
    card._dhwModalOpen = true;
    const prevHass = card._hass;
    card.hass = {
      ...prevHass,
      states: {
        ...prevHass.states,
        "water_heater.kotlownia_vvm320_hot_water": {
          entity_id: "water_heater.kotlownia_vvm320_hot_water",
          state: "high_demand",
          last_updated: "2026-12-14T21:10:00Z",
          attributes: {
            operation_list: ["high_demand", "heat_pump"],
            target_temp_low: 39.0,
            target_temp_high: 43.0,
            current_temperature: 40.4,
          },
        },
        "sensor.nibe_diagnostic_summary": {
          entity_id: "sensor.nibe_diagnostic_summary",
          state: "optimal",
          attributes: {
            ...prevHass.states["sensor.nibe_diagnostic_summary"].attributes,
            live: { mode: "dhw", bt7_hw_top: 40.4, bt6_hw_load: 17.4 },
          },
        },
      },
    };
    const luxHtml = card.shadowRoot.innerHTML;
    assert.ok(luxHtml.includes("Dół zasobnika (BT6): 17.4 °C"));
    assert.ok(luxHtml.includes("~55"));
    assert.ok(luxHtml.includes("Normalny: 39–43 °C"));
    const circleMatch = luxHtml.match(/<circle cx="([\d.]+)" cy="([\d.]+)"/);
    assert.ok(circleMatch, "Expected dial marker circle");
    assert.ok(Number(circleMatch[2]) < 80, `Expected BT7=40.4 °C knob near upper arc (cy=${circleMatch[2]}), not bottom-left`);
  });
});
