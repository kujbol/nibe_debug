/**
 * Interactive SVG diagnostic charts for Temperatures/Cycles, COP/Energy, and DM/Hz.
 */

import { MODE_COLORS } from "./constants.js";
import { escapeHtml, fmtNum } from "./utils.js";

function buildPolyline(points, width, height, pad, minVal, maxVal, accessor) {
  const span = Math.max(1e-3, maxVal - minVal);
  const usableW = width - pad * 2;
  const usableH = height - pad * 2;
  const coords = [];

  points.forEach((pt, idx) => {
    const val = accessor(pt);
    if (val === null || val === undefined || Number.isNaN(Number(val))) return;
    const x = pad + (points.length > 1 ? (idx / (points.length - 1)) * usableW : usableW / 2);
    const y = pad + usableH - ((Number(val) - minVal) / span) * usableH;
    coords.push(`${x.toFixed(1)},${y.toFixed(1)}`);
  });
  return coords.join(" ");
}

function renderTimeTicks(points, width, height, pad) {
  if (!points.length) return "";
  const idxs = [0, Math.floor(points.length / 2), points.length - 1];
  const unique = [...new Set(idxs)];
  const usableW = width - pad * 2;
  return unique
    .map((i) => {
      const ts = points[i]?.ts;
      if (!ts) return "";
      const d = new Date(ts * 1000);
      const lbl = `${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}`;
      const x = pad + (points.length > 1 ? (i / (points.length - 1)) * usableW : usableW / 2);
      return `<text x="${x.toFixed(1)}" y="${height - 2}" font-size="9" fill="#94a3b8" text-anchor="middle">${lbl}</text>`;
    })
    .join("");
}

function renderCheapShading(points, width, height, pad) {
  if (points.length < 2) return "";
  const usableW = width - pad * 2;
  const stepW = usableW / Math.max(1, points.length - 1);
  return points
    .map((pt, idx) => {
      if (!pt.cheap) return "";
      const x = pad + idx * stepW;
      return `<rect x="${x.toFixed(1)}" y="${pad}" width="${(stepW + 0.6).toFixed(1)}" height="${height - pad * 2}" fill="rgba(16, 185, 129, 0.08)"/>`;
    })
    .join("");
}

export function renderDiagnosticChart(history, tab, tr) {
  const width = 640;
  const height = 185;
  const pad = 18;
  const pts = Array.isArray(history) ? history : [];

  if (!pts.length) {
    return `<div class="chart-box"><div style="padding:24px;text-align:center;font-size:12px;color:var(--nd-muted)">${escapeHtml(tr.status.warming_up)}</div></div>`;
  }

  const cheapBg = renderCheapShading(pts, width, height, pad);
  const timeTicks = renderTimeTicks(pts, width, height, pad);

  if (tab === "cop_energy") {
    const cops = pts.map((p) => p.cop).filter((v) => v !== null && v !== undefined);
    const minC = 0;
    const maxC = Math.max(6, ...(cops.length ? cops : [5]));
    const copLine = buildPolyline(pts, width, height, pad, minC, maxC, (p) => p.cop);
    const elVals = pts.map((p) => p.el_kw).filter((v) => v !== null && v !== undefined);
    const maxEl = Math.max(4, ...(elVals.length ? elVals : [3]));
    const elLine = buildPolyline(pts, width, height, pad, 0, maxEl, (p) => p.el_kw);
    const addLine = buildPolyline(pts, width, height, pad, 0, maxEl, (p) => p.add_kw);

    return `
      <div class="chart-box">
        <svg viewBox="0 0 ${width} ${height}" width="100%" preserveAspectRatio="none">
          ${cheapBg}
          <line x1="${pad}" y1="${height - pad}" x2="${width - pad}" y2="${height - pad}" stroke="rgba(148,163,184,0.25)"/>
          ${copLine ? `<polyline fill="none" stroke="#10b981" stroke-width="2.2" points="${copLine}"/>` : ""}
          ${elLine ? `<polyline fill="none" stroke="#f59e0b" stroke-width="1.6" stroke-dasharray="4 3" points="${elLine}"/>` : ""}
          ${addLine ? `<polyline fill="none" stroke="#ef4444" stroke-width="1.8" points="${addLine}"/>` : ""}
          ${timeTicks}
        </svg>
        <div class="chart-legend">
          <span><span class="dot" style="background:#10b981"></span>COP (0–${fmtNum(maxC, 0)})</span>
          <span><span class="dot" style="background:#f59e0b"></span>El. kW</span>
          <span><span class="dot" style="background:#ef4444"></span>Immersion kW</span>
          <span><span class="dot" style="background:rgba(16,185,129,0.45)"></span>G12w Off-Peak</span>
        </div>
      </div>
    `;
  }

  if (tab === "brain") {
    const dms = pts.map((p) => p.dm).filter((v) => v !== null && v !== undefined);
    const minDm = Math.min(-500, ...(dms.length ? dms : [-200]));
    const maxDm = Math.max(100, ...(dms.length ? dms : [50]));
    const dmLine = buildPolyline(pts, width, height, pad, minDm, maxDm, (p) => p.dm);
    const hzLine = buildPolyline(pts, width, height, pad, 0, 110, (p) => p.freq);

    return `
      <div class="chart-box">
        <svg viewBox="0 0 ${width} ${height}" width="100%" preserveAspectRatio="none">
          ${cheapBg}
          <line x1="${pad}" y1="${height - pad}" x2="${width - pad}" y2="${height - pad}" stroke="rgba(148,163,184,0.25)"/>
          ${dmLine ? `<polyline fill="none" stroke="#8b5cf6" stroke-width="2.0" points="${dmLine}"/>` : ""}
          ${hzLine ? `<polyline fill="none" stroke="#06b6d4" stroke-width="1.8" points="${hzLine}"/>` : ""}
          ${timeTicks}
        </svg>
        <div class="chart-legend">
          <span><span class="dot" style="background:#8b5cf6"></span>Degree Minutes (DM)</span>
          <span><span class="dot" style="background:#06b6d4"></span>Compressor Hz (0–110)</span>
        </div>
      </div>
    `;
  }

  if (tab === "home_dhw") {
    const allT = [];
    pts.forEach((p) => {
      [p.room, p.bt7, p.bt6, p.bt1].forEach((v) => {
        if (v !== null && v !== undefined) allT.push(Number(v));
      });
    });
    const minT = Math.min(-5, ...(allT.length ? allT : [0])) - 2;
    const maxT = Math.max(55, ...(allT.length ? allT : [50])) + 2;

    const roomLine = buildPolyline(pts, width, height, pad, minT, maxT, (p) => p.room);
    const bt7Line = buildPolyline(pts, width, height, pad, minT, maxT, (p) => p.bt7);
    const bt6Line = buildPolyline(pts, width, height, pad, minT, maxT, (p) => p.bt6);
    const bt1Line = buildPolyline(pts, width, height, pad, minT, maxT, (p) => p.bt1);

    return `
      <div class="chart-box">
        <svg viewBox="0 0 ${width} ${height}" width="100%" preserveAspectRatio="none">
          ${cheapBg}
          ${bt1Line ? `<polyline fill="none" stroke="#94a3b8" stroke-width="1.4" stroke-dasharray="3 3" points="${bt1Line}"/>` : ""}
          ${roomLine ? `<polyline fill="none" stroke="#10b981" stroke-width="2.2" points="${roomLine}"/>` : ""}
          ${bt7Line ? `<polyline fill="none" stroke="#f59e0b" stroke-width="2.0" points="${bt7Line}"/>` : ""}
          ${bt6Line ? `<polyline fill="none" stroke="#f97316" stroke-width="1.6" stroke-dasharray="4 2" points="${bt6Line}"/>` : ""}
          ${timeTicks}
        </svg>
        <div class="chart-legend">
          <span><span class="dot" style="background:#10b981"></span>Home Room</span>
          <span><span class="dot" style="background:#f59e0b"></span>BT7 HW Top</span>
          <span><span class="dot" style="background:#f97316"></span>BT6 HW Load</span>
          <span><span class="dot" style="background:#94a3b8"></span>BT1 Outdoor</span>
        </div>
      </div>
    `;
  }

  // Default: temps & cycle mode strip
  const allT = [];
  pts.forEach((p) => {
    [p.bt1, p.bt2, p.bt3, p.calc_s1, p.bt7].forEach((v) => {
      if (v !== null && v !== undefined) allT.push(Number(v));
    });
  });
  const minT = Math.min(-10, ...(allT.length ? allT : [0])) - 2;
  const maxT = Math.max(55, ...(allT.length ? allT : [50])) + 2;

  const bt1Line = buildPolyline(pts, width, height, pad, minT, maxT, (p) => p.bt1);
  const calcLine = buildPolyline(pts, width, height, pad, minT, maxT, (p) => p.calc_s1);
  const bt2Line = buildPolyline(pts, width, height, pad, minT, maxT, (p) => p.bt2);
  const bt3Line = buildPolyline(pts, width, height, pad, minT, maxT, (p) => p.bt3);
  const bt7Line = buildPolyline(pts, width, height, pad, minT, maxT, (p) => p.bt7);

  // Mode cycle bar along top
  const usableW = width - pad * 2;
  const barW = usableW / Math.max(1, pts.length);
  const modeStrip = pts
    .map((p, i) => {
      const col = MODE_COLORS[p.mode] || MODE_COLORS.idle;
      return `<rect x="${(pad + i * barW).toFixed(1)}" y="4" width="${(barW + 0.5).toFixed(1)}" height="5" fill="${col}" opacity="0.85"/>`;
    })
    .join("");

  return `
    <div class="chart-box">
      <svg viewBox="0 0 ${width} ${height}" width="100%" preserveAspectRatio="none">
        ${modeStrip}
        ${cheapBg}
        ${bt1Line ? `<polyline fill="none" stroke="#94a3b8" stroke-width="1.4" stroke-dasharray="3 3" points="${bt1Line}"/>` : ""}
        ${calcLine ? `<polyline fill="none" stroke="#06b6d4" stroke-width="1.5" stroke-dasharray="4 2" points="${calcLine}"/>` : ""}
        ${bt2Line ? `<polyline fill="none" stroke="#ef4444" stroke-width="2.0" points="${bt2Line}"/>` : ""}
        ${bt3Line ? `<polyline fill="none" stroke="#3b82f6" stroke-width="1.8" points="${bt3Line}"/>` : ""}
        ${bt7Line ? `<polyline fill="none" stroke="#f59e0b" stroke-width="1.8" points="${bt7Line}"/>` : ""}
        ${timeTicks}
      </svg>
      <div class="chart-legend">
        <span><span class="dot" style="background:#ef4444"></span>Supply (BT2/BT12)</span>
        <span><span class="dot" style="background:#3b82f6"></span>Return (BT3)</span>
        <span><span class="dot" style="background:#06b6d4"></span>Calc S1</span>
        <span><span class="dot" style="background:#f59e0b"></span>BT7 HW Top</span>
        <span><span class="dot" style="background:#94a3b8"></span>BT1 Outdoor</span>
      </div>
    </div>
  `;
}

export function renderDhwTankChart(history, targetLow, targetHigh, tr) {
  const width = 640;
  const height = 175;
  const pad = 18;
  const pts = Array.isArray(history) ? history : [];

  if (!pts.length) {
    return `<div class="chart-box"><div style="padding:20px;text-align:center;font-size:12px;color:var(--nd-muted)">${escapeHtml(tr.status.warming_up)}</div></div>`;
  }

  const allT = [];
  pts.forEach((p) => {
    [p.bt7, p.bt6].forEach((v) => {
      if (v !== null && v !== undefined) allT.push(Number(v));
    });
  });
  if (targetLow != null) allT.push(Number(targetLow));
  if (targetHigh != null) allT.push(Number(targetHigh));

  const minT = Math.min(30, ...(allT.length ? allT : [35])) - 2;
  const maxT = Math.max(60, ...(allT.length ? allT : [55])) + 2;
  const span = Math.max(1e-3, maxT - minT);
  const usableH = height - pad * 2;
  const usableW = width - pad * 2;
  const toY = (val) => pad + usableH - ((Number(val) - minT) / span) * usableH;

  const cheapBg = renderCheapShading(pts, width, height, pad);
  const timeTicks = renderTimeTicks(pts, width, height, pad);
  const bt7Line = buildPolyline(pts, width, height, pad, minT, maxT, (p) => p.bt7);
  const bt6Line = buildPolyline(pts, width, height, pad, minT, maxT, (p) => p.bt6);

  let targetBand = "";
  if (targetLow != null && targetHigh != null) {
    const yHigh = toY(targetHigh);
    const yLow = toY(targetLow);
    const bandTop = Math.min(yHigh, yLow);
    const bandH = Math.max(2, Math.abs(yLow - yHigh));
    targetBand = `
      <rect x="${pad}" y="${bandTop.toFixed(1)}" width="${usableW}" height="${bandH.toFixed(1)}" fill="rgba(16, 185, 129, 0.14)" />
      <line x1="${pad}" y1="${yHigh.toFixed(1)}" x2="${width - pad}" y2="${yHigh.toFixed(1)}" stroke="rgba(16, 185, 129, 0.55)" stroke-dasharray="4 3" stroke-width="1" />
      <line x1="${pad}" y1="${yLow.toFixed(1)}" x2="${width - pad}" y2="${yLow.toFixed(1)}" stroke="rgba(16, 185, 129, 0.55)" stroke-dasharray="4 3" stroke-width="1" />
      <text x="${width - pad - 4}" y="${(yHigh - 3).toFixed(1)}" font-size="9" fill="#10b981" text-anchor="end">${fmtNum(targetHigh, 1)} °C</text>
      <text x="${width - pad - 4}" y="${(yLow + 10).toFixed(1)}" font-size="9" fill="#10b981" text-anchor="end">${fmtNum(targetLow, 1)} °C</text>
    `;
  }

  return `
    <div class="chart-box" style="margin-bottom:10px;">
      <svg viewBox="0 0 ${width} ${height}" width="100%" preserveAspectRatio="none">
        ${cheapBg}
        ${targetBand}
        <line x1="${pad}" y1="${height - pad}" x2="${width - pad}" y2="${height - pad}" stroke="rgba(148,163,184,0.25)"/>
        ${bt7Line ? `<polyline fill="none" stroke="#f59e0b" stroke-width="2.2" points="${bt7Line}"/>` : ""}
        ${bt6Line ? `<polyline fill="none" stroke="#f97316" stroke-width="1.6" stroke-dasharray="4 2" points="${bt6Line}"/>` : ""}
        ${timeTicks}
      </svg>
      <div class="chart-legend">
        <span><span class="dot" style="background:#f59e0b"></span>BT7 HW Top</span>
        <span><span class="dot" style="background:#f97316"></span>BT6 HW Load</span>
        ${targetLow != null && targetHigh != null ? `<span><span class="dot" style="background:rgba(16,185,129,0.55)"></span>${escapeHtml(tr.dhw_panel?.target_band || "Target Band")}</span>` : ""}
        <span><span class="dot" style="background:rgba(16,185,129,0.25)"></span>G12w Off-Peak</span>
      </div>
    </div>
  `;
}
