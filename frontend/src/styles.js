/**
 * Scoped Shadow DOM styles for NIBE Smart Debugger Lovelace card.
 */

export const CARD_STYLES = `
  :host {
    display: block;
    font-family: var(--paper-font-body1_-_font-family, system-ui, -apple-system, sans-serif);
    --nd-bg: var(--ha-card-background, var(--card-background-color, #111827));
    --nd-surface: rgba(148, 163, 184, 0.08);
    --nd-border: rgba(148, 163, 184, 0.18);
    --nd-text: var(--primary-text-color, #f1f5f9);
    --nd-muted: var(--secondary-text-color, #94a3b8);
    --nd-accent: #10b981;
    --nd-blue: #3b82f6;
    --nd-amber: #f59e0b;
    --nd-red: #ef4444;
    --nd-cyan: #06b6d4;
  }

  ha-card {
    background: var(--nd-bg);
    color: var(--nd-text);
    border-radius: var(--ha-card-border-radius, 16px);
    border: 1px solid var(--nd-border);
    padding: 16px;
    overflow: hidden;
    container-type: inline-size;
  }

  .header {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 8px 12px;
    margin-bottom: 14px;
  }

  .title-wrap {
    display: flex;
    align-items: center;
    gap: 10px;
    min-width: 0;
    flex: 1 1 200px;
  }

  .title-meta {
    min-width: 0;
    flex: 1;
  }

  .icon-box {
    width: 38px;
    height: 38px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: rgba(59, 130, 246, 0.14);
    color: var(--nd-blue);
    flex-shrink: 0;
  }

  .title {
    font-size: 16px;
    font-weight: 700;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .subtitle {
    font-size: 12px;
    color: var(--nd-muted);
    margin-top: 2px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .badge {
    font-size: 11px;
    font-weight: 700;
    padding: 4px 10px;
    border-radius: 999px;
    letter-spacing: 0.02em;
    white-space: nowrap;
    flex-shrink: 0;
  }
  .badge.optimal { background: rgba(16, 185, 129, 0.18); color: #10b981; }
  .badge.attention { background: rgba(245, 158, 11, 0.18); color: #f59e0b; }
  .badge.immersion_active,
  .badge.hardware_alert { background: rgba(239, 68, 68, 0.2); color: #ef4444; }
  .badge.warming_up { background: rgba(148, 163, 184, 0.18); color: var(--nd-muted); }

  .temp-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 8px;
    margin-bottom: 10px;
  }

  .temp-tile {
    background: var(--nd-surface);
    border: 1px solid var(--nd-border);
    border-radius: 10px;
    padding: 10px 12px;
    min-width: 0;
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 3px;
  }
  .temp-tile.home { border-top: 2px solid var(--nd-accent); }
  .temp-tile.dhw { border-top: 2px solid var(--nd-amber); }
  .temp-tile.heating { border-top: 2px solid var(--nd-red); }

  .kpi-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 8px;
    margin-bottom: 14px;
  }
  .kpi-grid.compact {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
  @container (min-width: 560px) {
    .kpi-grid { grid-template-columns: repeat(4, minmax(0, 1fr)); }
    .kpi-grid.compact { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  }

  .kpi {
    background: var(--nd-surface);
    border: 1px solid var(--nd-border);
    border-radius: 10px;
    padding: 10px 12px;
    min-width: 0;
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 3px;
  }
  .kpi-label {
    font-size: 11px;
    font-weight: 500;
    color: var(--nd-muted);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .kpi-val {
    font-size: 18px;
    font-weight: 700;
    line-height: 1.2;
    white-space: nowrap;
    font-variant-numeric: tabular-nums;
    display: flex;
    align-items: baseline;
    gap: 4px;
  }
  .kpi-unit {
    font-size: 12px;
    font-weight: 500;
    opacity: 0.78;
  }
  .kpi-sub {
    font-size: 11px;
    color: var(--nd-muted);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    font-variant-numeric: tabular-nums;
  }
  .kpi-val.good { color: var(--nd-accent); }
  .kpi-val.warn { color: var(--nd-amber); }
  .kpi-val.bad { color: var(--nd-red); }

  .clickable {
    cursor: pointer;
    transition: border-color 0.15s ease, background 0.15s ease, transform 0.1s ease;
  }
  .clickable:hover {
    border-color: rgba(59, 130, 246, 0.55);
    background: rgba(148, 163, 184, 0.14);
  }
  .clickable:active {
    transform: scale(0.985);
  }

  table.cmp-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 12px;
    margin-top: 8px;
  }
  table.cmp-table th, table.cmp-table td {
    padding: 5px 6px;
    border-bottom: 1px solid var(--nd-border);
    text-align: right;
  }
  table.cmp-table th:first-child, table.cmp-table td:first-child {
    text-align: left;
    color: var(--nd-muted);
  }
  table.cmp-table tr:last-child td { border-bottom: none; }
  .delta-good { color: var(--nd-accent); font-weight: 700; }
  .delta-bad { color: var(--nd-red); font-weight: 700; }

  .banner {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    background: var(--nd-surface);
    border: 1px solid var(--nd-border);
    border-radius: 12px;
    padding: 10px 12px;
    margin-bottom: 14px;
  }

  .banner-info {
    font-size: 12px;
    line-height: 1.4;
  }

  .btn-row {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }

  button.nd-btn {
    border: 1px solid var(--nd-border);
    background: rgba(59, 130, 246, 0.14);
    color: var(--nd-text);
    font-size: 12px;
    font-weight: 600;
    padding: 6px 12px;
    border-radius: 8px;
    cursor: pointer;
    transition: background 0.15s ease;
  }
  button.nd-btn:hover { background: rgba(59, 130, 246, 0.26); }
  button.nd-btn.primary { background: rgba(16, 185, 129, 0.18); border-color: rgba(16, 185, 129, 0.4); }
  button.nd-btn.primary:hover { background: rgba(16, 185, 129, 0.3); }
  button.nd-btn.full-width {
    display: flex;
    width: 100%;
    justify-content: center;
    align-items: center;
    padding: 10px 14px;
    font-size: 13px;
    border-radius: 10px;
  }
  button.nd-btn.lux {
    background: rgba(245, 158, 11, 0.16);
    border-color: rgba(245, 158, 11, 0.45);
    color: #fbbf24;
  }
  button.nd-btn.lux:hover { background: rgba(245, 158, 11, 0.28); }
  button.nd-btn.lux.active {
    background: rgba(245, 158, 11, 0.34);
    border-color: #f59e0b;
    color: #fef3c7;
  }
  .compact-actions {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 4px;
  }
  .compact-actions .nd-btn {
    flex: 1 1 150px;
    display: flex;
    justify-content: center;
    align-items: center;
    padding: 10px 12px;
    font-size: 13px;
    border-radius: 10px;
  }

  .tabs {
    display: flex;
    gap: 6px;
    margin-bottom: 10px;
    flex-wrap: wrap;
  }
  .tab {
    padding: 5px 11px;
    font-size: 12px;
    font-weight: 600;
    border-radius: 8px;
    border: 1px solid var(--nd-border);
    background: transparent;
    color: var(--nd-muted);
    cursor: pointer;
  }
  .tab.active {
    background: rgba(59, 130, 246, 0.2);
    color: var(--nd-text);
    border-color: rgba(59, 130, 246, 0.5);
  }

  .chart-box {
    background: var(--nd-surface);
    border: 1px solid var(--nd-border);
    border-radius: 12px;
    padding: 10px;
    margin-bottom: 14px;
  }
  .chart-legend {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    font-size: 11px;
    color: var(--nd-muted);
    margin-top: 6px;
  }
  .dot {
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    margin-right: 4px;
  }

  .section-title {
    font-size: 13px;
    font-weight: 700;
    margin: 12px 0 8px;
    color: var(--nd-text);
  }

  .finding {
    border-left: 3px solid var(--nd-amber);
    background: var(--nd-surface);
    border-radius: 8px;
    padding: 8px 10px;
    margin-bottom: 8px;
    font-size: 12px;
  }
  .finding.critical { border-left-color: var(--nd-red); }
  .finding.info { border-left-color: var(--nd-cyan); }
  .finding-head {
    display: flex;
    flex-wrap: wrap;
    align-items: baseline;
    justify-content: space-between;
    gap: 4px 8px;
    font-weight: 700;
  }
  .finding-meta {
    font-size: 11px;
    color: var(--nd-accent);
    white-space: nowrap;
  }
  .finding-body {
    margin-top: 3px;
    color: var(--nd-muted);
    line-height: 1.35;
  }

  .metrics-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 8px;
    margin-bottom: 12px;
  }
  @container (min-width: 520px) {
    .metrics-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  }
  @media (max-width: 600px) {
    .metrics-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  }

  .control-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 6px 0;
    border-bottom: 1px solid var(--nd-border);
    font-size: 12px;
  }
  .control-row:last-child { border-bottom: none; }

  .baseline-bar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
    margin-bottom: 10px;
  }
  .nd-text-input,
  .nd-select {
    background: var(--nd-surface);
    color: var(--nd-text);
    border: 1px solid var(--nd-border);
    border-radius: 8px;
    padding: 6px 8px;
    font-size: 12px;
    font-family: inherit;
  }
  .nd-text-input {
    flex: 1 1 160px;
    min-width: 120px;
  }
  .nd-select {
    flex: 1 1 200px;
    min-width: 150px;
  }

  .toggle {
    width: 38px;
    height: 20px;
    border-radius: 999px;
    background: rgba(148, 163, 184, 0.35);
    position: relative;
    cursor: pointer;
    border: none;
    transition: background 0.15s;
  }
  .toggle.on { background: var(--nd-accent); }
  .toggle::after {
    content: "";
    position: absolute;
    top: 2px;
    left: 2px;
    width: 16px;
    height: 16px;
    border-radius: 50%;
    background: #fff;
    transition: transform 0.15s;
  }
  .toggle.on::after { transform: translateX(18px); }

  .modal-backdrop {
    position: fixed;
    inset: 0;
    z-index: 9999;
    background: rgba(2, 6, 23, 0.78);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 16px;
  }
  .modal-card {
    background: var(--nd-bg);
    color: var(--nd-text);
    border: 1px solid var(--nd-border);
    border-radius: 16px;
    max-width: 820px;
    width: 100%;
    max-height: 90vh;
    overflow-y: auto;
    padding: 18px;
  }
  .dhw-modal {
    max-width: 380px;
  }
  .dhw-top-temp {
    text-align: center;
    padding: 4px 10px;
    border-radius: 10px;
    border: 1px solid transparent;
    width: fit-content;
    margin: 0 auto 2px;
  }
  .dhw-top-temp-val {
    font-size: 20px;
    font-weight: 700;
    margin-top: 2px;
    font-variant-numeric: tabular-nums;
  }
  .dhw-dial-wrap {
    position: relative;
    width: 240px;
    height: 212px;
    margin: 0 auto 10px;
  }
  .dhw-dial-svg {
    width: 100%;
    height: 100%;
    display: block;
  }
  .dhw-dial-center {
    position: absolute;
    inset: 38px 36px 26px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    border-radius: 50%;
    border: 1px solid transparent;
  }
  .dhw-dial-status {
    font-size: 12px;
    font-weight: 600;
    color: var(--nd-muted);
    margin-bottom: 2px;
  }
  .dhw-dial-range {
    font-size: 32px;
    font-weight: 700;
    line-height: 1.1;
    font-variant-numeric: tabular-nums;
    display: inline-flex;
    align-items: baseline;
    gap: 3px;
  }
  .dhw-dial-profile {
    font-size: 11px;
    color: var(--nd-muted);
    margin-top: 6px;
  }
  .icon-btn {
    width: 32px;
    height: 32px;
    border-radius: 8px;
    border: 1px solid var(--nd-border);
    background: var(--nd-surface);
    color: var(--nd-text);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    font-size: 14px;
    font-weight: 600;
    transition: background 0.15s ease, border-color 0.15s ease;
  }
  .icon-btn:hover {
    background: rgba(59, 130, 246, 0.22);
    border-color: rgba(59, 130, 246, 0.5);
  }
  .dhw-config-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    font-size: 12px;
    color: var(--nd-muted);
  }
  .dhw-config-row strong {
    color: var(--nd-text);
  }
  .dhw-status-pill {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 8px 10px;
    border-radius: 10px;
    font-size: 12px;
    border: 1px solid var(--nd-border);
    background: var(--nd-surface);
  }
  .dhw-status-pill.ok { border-color: rgba(16, 185, 129, 0.4); color: var(--nd-accent); }
  .dhw-status-pill.warning { border-color: rgba(245, 158, 11, 0.45); color: var(--nd-amber); }
  .dhw-status-pill.blocked { border-color: rgba(239, 68, 68, 0.5); color: var(--nd-red); }
  .dhw-range-wrap {
    margin-top: 10px;
  }
  .dhw-range-bar {
    position: relative;
    height: 8px;
    border-radius: 999px;
    background: rgba(148, 163, 184, 0.2);
    overflow: visible;
  }
  .dhw-range-band {
    position: absolute;
    top: 0;
    height: 100%;
    border-radius: 999px;
    background: rgba(16, 185, 129, 0.45);
  }
  .dhw-range-marker {
    position: absolute;
    top: -4px;
    width: 14px;
    height: 14px;
    margin-left: -7px;
    border-radius: 50%;
    background: #fbbf24;
    border: 2px solid #0f172a;
    box-shadow: 0 0 0 2px rgba(245, 158, 11, 0.45);
  }
  .dhw-range-labels {
    display: flex;
    justify-content: space-between;
    font-size: 11px;
    color: var(--nd-muted);
    margin-top: 5px;
  }
  .dhw-pills {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }
  .dhw-pill {
    padding: 5px 10px;
    font-size: 11px;
    font-weight: 600;
    border-radius: 8px;
    border: 1px solid var(--nd-border);
    background: transparent;
    color: var(--nd-muted);
    cursor: pointer;
  }
  .dhw-pill.active {
    background: rgba(245, 158, 11, 0.22);
    border-color: rgba(245, 158, 11, 0.65);
    color: #fbbf24;
  }
  .blocker-list {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  .blocker-row {
    display: flex;
    align-items: flex-start;
    gap: 8px;
  }
  .blocker-dot {
    width: 9px;
    height: 9px;
    border-radius: 50%;
    margin-top: 4px;
    flex-shrink: 0;
  }
  .blocker-dot.ok { background: var(--nd-accent); }
  .blocker-dot.warning { background: var(--nd-amber); }
  .blocker-dot.blocked { background: var(--nd-red); }
  .blocker-title {
    font-size: 12px;
    font-weight: 600;
    line-height: 1.3;
  }
  .blocker-detail {
    font-size: 11px;
    color: var(--nd-muted);
    line-height: 1.35;
  }
  .lux-chip {
    display: inline-block;
    margin-left: 5px;
    padding: 1px 5px;
    border-radius: 4px;
    font-size: 10px;
    font-weight: 700;
    background: rgba(245, 158, 11, 0.22);
    color: #fbbf24;
    vertical-align: middle;
  }
`;
