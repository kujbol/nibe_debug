import { describe, it } from "node:test";
import assert from "node:assert";
import { renderDiagnosticChart } from "../src/charts.js";
import { t } from "../src/utils.js";

describe("Frontend SVG Diagnostic Charts", () => {
  const sampleHistory = [
    { ts: 1765200000, bt1: 2.0, bt2: 33.5, bt3: 28.0, calc_s1: 33.0, bt7: 51.0, bt6: 48.0, room: 21.2, dm: -85, freq: 38, add_kw: 0, cop: 3.9, el_kw: 1.4, mode: "space_heating", cheap: true },
    { ts: 1765200300, bt1: 1.8, bt2: 34.0, bt3: 28.4, calc_s1: 33.2, bt7: 50.8, bt6: 47.9, room: 21.3, dm: -92, freq: 42, add_kw: 0, cop: 3.8, el_kw: 1.5, mode: "space_heating", cheap: false },
  ];

  it("renders temperatures, cop_energy, and brain SVG charts", () => {
    const tr = t("pl");
    const tempsHtml = renderDiagnosticChart(sampleHistory, "temps", tr);
    assert.ok(tempsHtml.includes("<svg"));
    assert.ok(tempsHtml.includes("Supply (BT2/BT12)"));
    assert.ok(tempsHtml.includes("Return (BT3)"));

    const copHtml = renderDiagnosticChart(sampleHistory, "cop_energy", tr);
    assert.ok(copHtml.includes("<svg"));
    assert.ok(copHtml.includes("G12w Off-Peak"));

    const brainHtml = renderDiagnosticChart(sampleHistory, "brain", tr);
    assert.ok(brainHtml.includes("Degree Minutes"));

    const homeDhwHtml = renderDiagnosticChart(sampleHistory, "home_dhw", tr);
    assert.ok(homeDhwHtml.includes("<svg"));
    assert.ok(homeDhwHtml.includes("Home Room"));
    assert.ok(homeDhwHtml.includes("BT6 HW Load"));
  });

  it("handles empty history gracefully", () => {
    const html = renderDiagnosticChart([], "temps", t("en"));
    assert.ok(html.includes("Waiting for Telemetry"));
  });
});
