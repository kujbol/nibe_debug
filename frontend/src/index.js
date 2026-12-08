/**
 * Entrypoint for NIBE Smart Debugger Lovelace card bundle.
 */

import { NibeDebugCard } from "./card.js";
import { CARD_VERSION } from "./constants.js";
import { NibeDebugCardEditor } from "./editor.js";

if (!customElements.get("nibe-debug-card")) {
  customElements.define("nibe-debug-card", NibeDebugCard);
}

if (!customElements.get("nibe-debug-card-editor")) {
  customElements.define("nibe-debug-card-editor", NibeDebugCardEditor);
}

window.customCards = window.customCards || [];
if (!window.customCards.some((c) => c.type === "nibe-debug-card")) {
  window.customCards.push({
    type: "nibe-debug-card",
    name: "NIBE BA-SVM Smart Debugger",
    description:
      "Local-first COP, kWh split, cycle diagnostics, USB LOG.SET generator, and G12w/PV optimizer for NIBE heat pumps.",
    preview: true,
    documentationURL: "https://github.com/kujbol/nibe_debug",
  });
}

console.info(
  `%c NIBE-DEBUG-CARD %c v${CARD_VERSION} `,
  "color:#fff;background:#0f172a;font-weight:700;padding:2px 6px;border-radius:4px 0 0 4px;",
  "color:#0f172a;background:#10b981;font-weight:700;padding:2px 6px;border-radius:0 4px 4px 0;"
);
