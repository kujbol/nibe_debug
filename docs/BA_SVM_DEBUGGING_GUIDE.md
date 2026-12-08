# NIBE BA-SVM 10-200 + EB101 Debugging & Optimization Playbook

This guide answers the six core diagnostic questions for a **NIBE BA-SVM 10-200** (firmware `9350R2`, VVM320 profile) paired with an **EB101** outdoor inverter unit (firmware `44`) in a 200 m² Polish home on a **G12w** tariff with **FoxESS solar PV & battery storage**.

---

## 1. Understanding COP Over Time

**Coefficient of Performance ($\text{COP}$)** is the ratio of useful heat delivered to the water loop divided by total electrical power consumed:

$$\text{COP} = \frac{P_{\text{th,total}}}{P_{\text{el,total}}}$$

### How `nibe_debug` Calculates It Locally (Without Cloud or Built-In BE1–BE3 CTs)
1. **Thermal Power ($P_{\text{th}}$)**: Computed directly from the hydraulic flow sensor **`BF1 EP14 Flow` (`40072`)** in L/min and the temperature lift across the condenser (**`BT12 Condenser Out` `44058`** minus **`BT3 Return` `40012`**, falling back to `BT2 - BT3` if `BT12` is absent):
   $$P_{\text{th,compr}}\,[\text{kW}] = \frac{\dot{V}_{\text{L/min}}}{60} \times 4.186 \times \Delta T$$
   When internal immersion power (`43084`) is active, it is added on top of condenser heat.
2. **Electrical Power ($P_{\text{el}}$)** (3-tier priority):
   - **Tier 1**: Optional dedicated external power meter (e.g., Shelly 3EM / SDM630) if linked during setup.
   - **Tier 2**: Outdoor unit current sensor **`EB101-EP14 Current Sensor` (`44866`)**: $P_{\text{el,compr}} = \frac{V_{\text{grid}} \times I_{44866} \times 0.96}{1000}$, plus **`Int. el.add. Power` (`43084`)** and circulation pump power.
   - **Tier 3**: Frequency + condensing-temperature model if `44866` is momentarily unavailable.

### Healthy Benchmarks for BA-SVM 10-200 + EB101
- **Space Heating (Underfloor, supply 30–35 °C)**:
  - Outdoor `+7 °C`: **COP 4.2 – 5.2**
  - Outdoor `0 °C`: **COP 3.4 – 4.1**
  - Outdoor `-7 °C`: **COP 2.6 – 3.2**
- **Domestic Hot Water (DHW, tank 48–55 °C)**: **COP 2.2 – 3.0** (lower because condensing temperature must reach 55–60 °C).
- **Red Flag**: If 24h COP drops below **2.5** in mild weather (`BT1 > 0 °C`), check `Immersion 24h (kWh)` and `Defrosts 24h` immediately.

---

## 2. Energy Usage (kWh & PLN) — Heating vs. Hot Tap Water vs. Immersion

Because BA-SVM units without external `BE1–BE3` current transformers report `0` on internal electrical kWh registers, `nibe_debug` integrates instantaneous $P_{\text{el}}$ and $P_{\text{th}}$ every update interval and classifies energy by **Register `43086` (`Prio`)** and **Register `44703` (`Defrosting`)**:

- `sensor.<name>_heating_energy` (`kWh`, `total_increasing`): Space heating electrical consumption (`Prio = Heat`).
- `sensor.<name>_dhw_energy` (`kWh`, `total_increasing`): Hot tap water electrical consumption (`Prio = Hot Water`).
- `sensor.<name>_immersion_energy` (`kWh`, `total_increasing`): Pure resistive immersion heater (`43084`) consumption (tracks waste separately!).
- `sensor.<name>_thermal_output` (`kWh`, `total_increasing`): Total thermal energy delivered.

Add the first three entities directly to **Home Assistant → Settings → Dashboards → Energy → Individual devices** to track daily/monthly heating vs. DHW costs.

### Typical 200 m² Polish House Split (Heating Season)
- **Space Heating**: ~75–85% of total kWh (shown live as `%` share on the card's `CO 24h` tile).
- **Hot Tap Water (DHW)**: ~15–25% of total kWh (~2.5–4.5 kWh_el/day for a family of 3–4). `nibe_debug` automatically raises a recommendation (`dhw_excessive_daily_kwh`) if daily DHW exceeds **6.0 kWh_el/24h**, and separately checks `BT7` decay (`> 1.2 °C/h`) and `QN10` valve bleed.

### Validating Changes (Day-1 Baseline vs. Day-2+)
Run Day 1 with `Smart Optimizer` **OFF** to establish your baseline, verify the **NIBE Heat Meter match (%)** in the card's Validation panel, then freeze the baseline via **Save Baseline (Day 1)** (or simply switch `Smart Optimizer` **ON**, which auto-saves the Day-1 snapshot). Compare weather-normalized **`kWh_el / HDD`** and **`24h COP`** after 24 hours.

---

## 3. Reading Temperature Over Time & Cycles

Use the **Temps & Cycles** and **DM & Compressor Hz** tabs in `custom:nibe-debug-card`:

- **Supply vs. Target (`BT2` vs. `Calc. Supply S1`)**: During steady heating, `BT2` (`40008`) should hug `Calc. Supply S1` (`43009`) within `±1.5 °C`. If `BT2` spikes rapidly above `Calc. S1` and the compressor shuts off, water flow is restricted (closed loops/TRVs).
- **Spread ($\Delta T = \text{BT2} - \text{BT3}$)**:
  - **Underfloor heating**: target **4–7 °C**
  - **Radiators**: target **7–10 °C**
  - **Mixed**: target **5–8.5 °C**
- **Degree Minutes (`DM`, `43005`)**: NIBE's thermal debt integrator ($\text{DM} = \int (\text{BT2} - \text{Calc S1})\,dt$).
  - Factory start threshold: `-60 DM`.
  - Factory immersion start: `-400` to `-700 DM` below compressor start.
  - When `DM` drops deeply right after a 30-minute DHW cycle or defrost, factory settings can accidentally trigger the 3–9 kW immersion heater even at `+2 °C` outdoor!
- **Compressor Modulation (`44701`, Hz)**: Healthy inverter operation runs **long, continuous cycles** at **25–55 Hz** (`< 1–2 starts/hour`, average run `> 45–90 min`). More than **3 starts/hour** indicates short-cycling.

---

## 4. Optimizing NIBE BA-SVM Configuration for Lowest Energy & Cost

### Step A: Eliminate Resistive Backup Waste (Biggest Immediate Win)
1. **Menu 4.9.2 (`Stop Temperature Additive`, register `47376`)**: Factory default is often `+15 °C`! Lower to **`-7 °C`** (or enable **Immersion Heater Guard** in `nibe_debug` with Bivalence Temp `-7 °C`). Resistive heat has `COP = 1.0` (~3.5× more expensive than the compressor).
2. **Menu 4.9.2 / `DM diff start add.` (`47209` / `48072`)**: Increase from `400` to **`700–900 DM`** so normal post-DHW or post-defrost DM dips never trigger electric backup.
3. **Menu 2.9.1 (`Periodic HW / Legionella`, `47050`)**: Schedule periodic 60–65 °C disinfection to run only during **FoxESS PV surplus** or **G12w cheap afternoon window (`13:00–15:00`)**, or disable automatic immersion boost if using external thermal disinfection schedules.

### Step B: Flatten the Heating Curve (2–3% Energy Saved per 1 °C Lower Flow Temp)
1. Open all underfloor loops / radiator TRVs in main living areas so the heat pump modulates against the full water volume of the 200 m² house.
2. **Menu 1.9.1 (`Heat Curve S1`, `47007`) & `Heat Offset S1` (`47011`)**: Lower curve slope by 1 step (typically `3`–`5` for underfloor, `6`–`8` for radiators) until indoor temperature stabilizes naturally at your setpoint without room thermostats throttling flow.

### Step C: Stop Compressor Short-Cycling
1. **Menu 4.9.3 (`DM start heating`, `47206`)**: Change from `-60` to **`-100` or `-120 DM`** (especially for high-thermal-mass screed underfloor heating). This halves compressor starts without noticeable room temperature swing.

### Step D: Align Heating & DHW with Polish G12w + FoxESS PV/Battery
G12w cheap windows (`22:00–06:00`, `13:00–15:00` Mon–Fri, plus all Sat–Sun) are ~45% cheaper per kWh than peak windows (`06:00–13:00`, `15:00–22:00` Mon–Fri). Moreover, **`13:00–15:00` is the warmest outdoor air window of the day** — running space heating boost and DHW then yields both **higher COP** AND **off-peak tariff / solar PV**:
- Enable **Smart Optimizer** + **G12w & PV Thermal Shift** in `nibe_debug`:
  - **PV Surplus** (`PV >= 2.5 kW`, `Battery SoC >= 85%`): boosts `Heat Offset S1` (`+2`) and switches DHW to `Luxury` to store free solar energy as thermal mass and hot water.
  - **13:00–15:00 & 04:00–06:00 G12w Cheap Windows**: applies `+1` offset pre-heat and `Normal` DHW.
  - **Peak Windows (`06:00–13:00`, `15:00–22:00`)**: trims offset (`-1`) and sets DHW to `Economy` so the house coasts on thermal mass.

---

## 5. Additional High-Leverage Metrics Tracked by `nibe_debug`

1. **Carnot Efficiency %** (`carnot_efficiency_pct`): Compares your actual COP against the thermodynamic Carnot limit for $(T_{\text{cond}}, T_{\text{outdoor}})$. Healthy inverter heat pumps achieve **42–55%**. Dropping below **35%** exposes hidden mechanical or hydraulic drag independently of weather.
2. **Evaporator Depression (`BT1 - BT16`, `40004 - 44363`)**: Normally `3–7 °C`. Widening past **`12 °C`** signals frost buildup, dirty outdoor fins, or failing defrost initiation.
3. **Hot Gas Discharge Margin (`BT14`, `44059`)**: Healthy range `50–85 °C`. Climbing above `95 °C` warns of high head pressure, low flow, or refrigerant undercharge before a compressor trip occurs.
4. **DHW Passive Cooling Rate (`dhw_decay_c_per_h`)**: Measures °C/h tank loss during idle periods (excluding sudden shower draws). Healthy insulated tank = `0.2–0.5 °C/h`. Anything **`> 1.2 °C/h`** proves either 24/7 HWC circulation losses or a leaking `QN10` 3-way valve.
5. **Thermal Energy per Heating Degree Day (`kWh_th / HDD`)**: Normalizes your 200 m² building's daily heat demand against outdoor weather so you can objectively verify whether curve/insulation changes actually lowered house heat loss.
6. **Effective Thermal Cost (`PLN / kWh_th`)**: Combines COP, G12w off-peak share, and PV self-consumption into your true cost per unit of heat delivered.

---

## 6. Potential Hardware-Level Errors & Failure Modes

`nibe_debug` monitors seven hardware signatures continuously (`binary_sensor.<name>_hardware_problem`):

| Hardware Issue | Diagnostic Signature in Telemetry | Action |
|---|---|---|
| **Clogged Mud / Magnetic Filter** | `BF1 Flow (40072) < 7 L/min` while `Pump Speed (43437) >= 80%` and high $\Delta T > 10\text{ °C}$ | Isolate and clean the magnetic/mesh strainer on the return line; bleed air. |
| **Weeping 3-Way Valve (`QN10`)** | `BT2 Supply (40008)` rises `> +3.5 °C` during `Prio = Hot Water`, or `BT7` drops rapidly during `Prio = Heat` | Inspect/replace `QN10` cartridge/actuator bleeding hot tank water into heating pipes. |
| **Refrigerant Shortage / EEV Fault** | `BT14 Hot Gas (44059) >= 98 °C`, low COP despite normal $\Delta T$, or Alarm `281`/`282` | Call certified refrigeration technician to check subcooling, EEV, and leak test. |
| **Evaporator Icing / Defrost Failure** | `BT1 - BT16 > 12 °C` sustained `> 45 min` without `44703 = Active`, or `> 24` defrosts/24h | Clear ice/leaves around outdoor unit, verify drain pan heater and `BT16` sensor clip. |
| **NTC Thermistor Open/Short** | Any `BT*` sensor reading `< -45 °C` or `> 125 °C` | Inspect terminal block wiring and thermistor resistance curve. |
| **Inverter Overheating** | `44978 Inverter Temp >= 75 °C` | Clean outdoor fan/heatsink airflow path. |
| **RS485 Bus Saturation / CRC Drops** | `> 35` NIBE entities enabled without `LOG.SET`, causing 2+ minute update lag or Alarm `181` | Disable unused entities via `Enable Core NIBE Entities` button and load `LOG.SET` via Menu 7. |
