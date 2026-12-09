import { describe, it } from "node:test";
import assert from "node:assert";
import {
  discoverDiagnosticEntity,
  findCompanionEntities,
  fmtNum,
  getLang,
  t,
} from "../src/utils.js";

describe("Frontend Utils", () => {
  it("detects Polish and English language safely", () => {
    assert.strictEqual(getLang({ language: "pl" }), "pl");
    assert.strictEqual(getLang({ language: "pl-PL" }), "pl");
    assert.strictEqual(getLang({ language: "en-US" }), "en");
    assert.strictEqual(getLang(null), "en");
    assert.strictEqual(t("pl").kpi.cop_now, "Chwilowe COP");
  });

  it("formats numbers safely with fallback dash", () => {
    assert.strictEqual(fmtNum(3.456, 2), "3.46");
    assert.strictEqual(fmtNum(5.1, 1, "°C"), "5.1 °C");
    assert.strictEqual(fmtNum(null, 1, "°C"), "—");
  });

  it("discovers summary entity and companion controls", () => {
    const hass = {
      states: {
        "sensor.nibe_ba_svm_diagnostic_summary": { state: "optimal", attributes: {} },
        "switch.nibe_ba_svm_smart_optimizer": { state: "off", attributes: {} },
        "switch.nibe_ba_svm_immersion_guard": { state: "on", attributes: {} },
        "number.nibe_ba_svm_bivalence_temperature": { state: "-7.0", attributes: {} },
        "button.nibe_ba_svm_enable_core_nibe_entities": { state: "unknown", attributes: {} },
      },
    };
    const eid = discoverDiagnosticEntity(hass);
    assert.strictEqual(eid, "sensor.nibe_ba_svm_diagnostic_summary");
    const comps = findCompanionEntities(hass, eid);
    assert.strictEqual(comps.smartOptimizer.entity_id, "switch.nibe_ba_svm_smart_optimizer");
    assert.strictEqual(comps.bivalenceTemp.entity_id, "number.nibe_ba_svm_bivalence_temperature");
    assert.strictEqual(comps.enableButton.entity_id, "button.nibe_ba_svm_enable_core_nibe_entities");
  });

  it("prefers companion_entities registry map and handles area-prefixed entities", () => {
    const hass = {
      states: {
        "sensor.kotlownia_nibe_ba_svm_10_200_diagnostic_summary": {
          state: "optimal",
          attributes: {
            companion_entities: {
              smart_optimizer: "switch.kotlownia_nibe_ba_svm_10_200_smart_optimizer",
              immersion_guard: "switch.kotlownia_nibe_ba_svm_10_200_immersion_heater_guard",
            },
          },
        },
        "switch.kotlownia_nibe_ba_svm_10_200_smart_optimizer": { state: "off", attributes: {} },
        "switch.kotlownia_nibe_ba_svm_10_200_immersion_heater_guard": { state: "on", attributes: {} },
        "switch.kotlownia_nibe_ba_svm_10_200_g12w_pv_thermal_shift": { state: "off", attributes: {} },
        "number.kotlownia_nibe_ba_svm_10_200_base_heat_offset_s1": { state: "0", attributes: {} },
      },
    };
    const eid = discoverDiagnosticEntity(hass);
    const comps = findCompanionEntities(hass, eid);
    assert.strictEqual(comps.smartOptimizer.entity_id, "switch.kotlownia_nibe_ba_svm_10_200_smart_optimizer");
    assert.strictEqual(comps.immersionGuard.entity_id, "switch.kotlownia_nibe_ba_svm_10_200_immersion_heater_guard");
    assert.strictEqual(comps.g12wShift.entity_id, "switch.kotlownia_nibe_ba_svm_10_200_g12w_pv_thermal_shift");
    assert.strictEqual(comps.baseHeatOffset.entity_id, "number.kotlownia_nibe_ba_svm_10_200_base_heat_offset_s1");
  });
});
