<p align="center">
  <img src="https://raw.githubusercontent.com/kujbol/nibe_debug/main/images/logo.png" alt="NIBE Smart Debugger Logo" width="200" style="border-radius: 24px; box-shadow: 0 8px 24px rgba(0,0,0,0.4);">
</p>

<h1 align="center">NIBE Smart Debugger & Optimizer</h1>

<p align="center">
  <strong>Local-first COP, energy breakdown, cycle diagnostics, USB <code>LOG.SET</code> generator, and G12w/PV optimization for NIBE BA-SVM / VVM320 + EB101 heat pumps</strong>
</p>

<p align="center">
  <a href="https://github.com/hacs/default"><img src="https://img.shields.io/badge/HACS-Custom-41BDF5.svg" alt="HACS"></a>
  <a href="https://github.com/kujbol/nibe_debug/releases"><img src="https://img.shields.io/github/v/release/kujbol/nibe_debug?color=10b981" alt="GitHub Release"></a>
  <a href="https://opensource.org/licenses/MIT"><img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License: MIT"></a>
</p>

**NIBE Smart Debugger & Optimizer** is a HACS-compatible Home Assistant custom integration and bundled Lovelace dashboard card (`custom:nibe-debug-card`) designed specifically for **NIBE BA-SVM 10-200** (and VVM320) indoor modules paired with **EB101** outdoor inverter units connected over **NibeGW / ESPHome RS485** (`nibe_heatpump`).

It solves the two biggest pain points of debugging a NIBE heat pump over RS485:
1. **Curated Telemetry Without Bus Saturation**: Automatically discovers and enables the exact **20 fast-push `LOG.SET` registers** + **11 slow/control registers** (out of 800+ disabled Nibe entities) and generates an authentic **`LOG.SET`** file ready for USB Menu 7.
2. **Real-Time Energy, COP & Hardware Diagnostics**: Separates space heating vs. domestic hot water (DHW) vs. resistive immersion heater consumption (`kWh` & `PLN`), tracks COP and Carnot efficiency over time, detects hardware anomalies, and optionally shifts heating/DHW into **G12w** off-peak and **FoxESS solar PV** surplus windows.

---

## Quick Start Workflow

### 1. Install via HACS
1. Open **HACS → Integrations → ⋮ → Custom repositories**.
2. Add this repository URL with category **Integration**.
3. Search for **NIBE Smart Debugger & Optimizer**, click **Download**, and restart Home Assistant.

### 2. Add Integration in Home Assistant
1. Go to **Settings → Devices & Services → Add Integration → NIBE Smart Debugger & Optimizer**.
2. Link your `climate` / `water_heater` entities (auto-detected if `nibe_heatpump` is installed), choose your emitter type (`Underfloor`, `Radiators`, or `Mixed`), and optionally link your FoxESS PV Power / Battery SoC sensors or an external heat pump power meter.
3. Keep **Auto-enable recommended NIBE diagnostic entities** checked — the integration will automatically enable the curated 31 entities in HA's Entity Registry without saturating RS485 polling.

### 3. Load `LOG.SET` via USB (Menu 7) for High-Frequency Push Updates
1. On the Lovelace card (or via the **Export USB LOG.SET** button / `nibe_debug.generate_log_set` service), click **Download LOG.SET** (**Pobierz LOG.SET**).
2. Copy the downloaded `LOG.SET` file to the root of a **FAT32** USB flash drive.
3. Insert the USB drive into the NIBE BA-SVM indoor unit and load it under **Menu 7 (USB)**.
4. Within minutes, the 20 core registers stream automatically every ~1–2 seconds with zero polling overhead.

---

## Important Register Differences: BA-SVM 10-200 (VVM320) + EB101 vs. Ground-Source Pumps

Many online NIBE guides quote F1145/F1245 ground-source register IDs (`43136`, `43141`, `40017`) that **do not exist** in the VVM320 / BA-SVM + EB101 profile. This integration maps the verified VVM320 + EB101 registers from `nibe`:

| Category | Verified BA-SVM / VVM320 + EB101 Register | Role |
|---|---|---|
| **Outdoor & Heating Loop** | `40004` (`BT1`), `43009` (`Calc S1`), `40008` (`BT2`), `40012` (`BT3`) | Heating curve accuracy & $\Delta T = \text{BT2} - \text{BT3}$ |
| **Flow & Condenser** | `40072` (`BF1 Flow l/m`), `43437` (`Pump %`), `44058` (`BT12 Condenser Out`) | True thermal output $P_{\text{th}} = \frac{\dot{V}}{60} \cdot 4.186 \cdot \Delta T$ |
| **EB101 Outdoor Inverter** | `44701` (`Actual Cpr Hz`), `44866` (`Current A`), `44703` (`Defrosting`) | Real compressor modulation, electrical current draw & defrost cycles |
| **Resistive Backup** | `43084` (`Int. el.add. Power kW`), `47212` (`Max int add`), `47376` (`Stop Temp Add`) | Catches expensive COP 1.0 resistive heater spikes |
| **Control Brain & DHW** | `43005` (`Degree Minutes`), `43086` (`Prio`), `40013` (`BT7`), `40014` (`BT6`) | Compressor start/stop triggers & DHW tank decay |
| **Hardware Health** | `44059` (`BT14 Hot Gas`), `44363` (`BT16 Evap`), `44978` (`Inverter Temp`), `45001` / `44075` (`Alarms`) | Discharge overheating, coil icing, and alarm decoding |
| **Tier-2 Counters & Tuning** | `44308`/`44300`/`44306`/`44298` (`Heat Meters`), `44069` (`Starts`), `47007`/`47011`/`47041`/`47206` | Cumulative thermal meters, start counts, curve & DM tuning |

---

## Created Entities

| Platform | Entity | Purpose |
|---|---|---|
| `sensor` | **Diagnostic Summary** | Hub state (`optimal`, `attention`, `immersion_active`, `hardware_alert`) + full card telemetry |
| `sensor` | **Instant COP** / **24h COP** | Live and rolling 24h COP (plus Heating COP & DHW COP attributes) |
| `sensor` | **Heating Energy** / **Hot Water Energy** / **Immersion Heater Energy** | `kWh` (`TOTAL_INCREASING`) compatible with the HA Energy Dashboard |
| `sensor` | **Thermal Heat Output** | Total delivered thermal `kWh` |
| `sensor` | **Supply Return Delta-T** | Live `BT2 - BT3` spread (°C) |
| `sensor` | **Compressor Starts 24h** | Start counter, avg run time, defrost count & DHW cooling rate |
| `sensor` | **Efficiency Score** | Overall 0–100% health & configuration score |
| `sensor` | **Baseline Energy Change** | Weather-normalized % change (`kWh/HDD`) compared to Day-1 baseline |
| `binary_sensor` | **Hardware Problem** / **Immersion Heater Active** | Instant fault & resistive heat alerting |
| `switch` | **Smart Optimizer** / **Immersion Heater Guard** / **G12w & PV Thermal Shift** | Opt-in local automation (Master switch defaults **OFF** on install) |
| `number` | **Bivalence Temperature** / **Cheap Window Offset Boost** / **Base Heat Offset S1** | Live tuning thresholds |
| `button` | **Enable Core NIBE Entities** / **Export USB LOG.SET** / **Save Baseline Snapshot** | 1-click setup, USB export & Before/After baseline freeze |

---

## Day-1 Baseline & Before/After Validation Workflow

1. **Day 1 (Read-Only Baseline):** Leave **Smart Optimizer** `OFF`. Let `nibe_debug` collect 24 hours of untouched telemetry and cross-check your calculated thermal `kWh` against NIBE's internal Heat Meters right in the card's **Measurement Validation** panel.
2. **Freeze Baseline & Enable Optimizations:** Click **Save Baseline (Day 1)** (or simply turn **Smart Optimizer** `ON` — `nibe_debug` automatically saves your Day-1 baseline the moment you toggle it on!).
3. **Day 2+ Comparison:** Watch the **Baseline Energy Change** (`kWh_el / HDD`, `COP 24h`, `Carnot %`, `Immersion kWh`, `DHW kWh`, `G12w Off-Peak %`, `PLN/kWh_th`, and `Starts 24h`) table update live to prove the real-world impact of every change.

---

## Lovelace Card

The card is auto-registered upon integration startup (`Add Card -> NIBE BA-SVM Smart Debugger`), or add via YAML:

```yaml
type: custom:nibe-debug-card
layout: expanded # or "compact"
```

Auto-switches between **Polish (`pl`)** and **English (`en`)** based on your Home Assistant user language.

---

## Engineering Guide

See [docs/BA_SVM_DEBUGGING_GUIDE.md](docs/BA_SVM_DEBUGGING_GUIDE.md) for the complete BA-SVM 10-200 + EB101 diagnostic playbook covering:
1. Interpreting COP over time and Carnot efficiency
2. Separating space heating vs. hot tap water vs. immersion energy & G12w PLN costs
3. Reading temperature cycles, $\Delta T$, Degree Minutes, and defrosts
4. Optimizing NIBE BA-SVM menu settings + G12w + FoxESS PV/battery synergy
5. Extra high-leverage efficiency metrics
6. Hardware-level fault & wear detection

---

## Development & Releases

```bash
npm install
npm test
npm run build
pytest -v
python3 release.py --dry-run
```

## License

[MIT](LICENSE)
