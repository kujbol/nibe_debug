"""Constants, register catalog, and alarm definitions for NIBE Smart Debugger."""

from __future__ import annotations

from dataclasses import dataclass

DOMAIN = "nibe_debug"
DEFAULT_NAME = "NIBE BA-SVM 10-200"
EVENT_PROBLEM = f"{DOMAIN}_problem"
PROBLEM_HISTORY_MAX_ITEMS = 50

# Frontend Lovelace card bundle paths
FRONTEND_DIR = "frontend"
FRONTEND_FILE = "nibe-debug-card.js"
FRONTEND_URL = f"/{DOMAIN}/{FRONTEND_FILE}"

# Configuration keys
CONF_NAME = "name"
CONF_NIBE_ENTRY_ID = "nibe_entry_id"
CONF_CLIMATE_ENTITY = "climate_entity"
CONF_WATER_HEATER_ENTITY = "water_heater_entity"
CONF_EMITTER_TYPE = "emitter_type"
CONF_EXTERNAL_POWER_ENTITY = "external_power_entity"
CONF_PV_POWER_ENTITY = "pv_power_entity"
CONF_BATTERY_SOC_ENTITY = "battery_soc_entity"

CONF_TARIFF_MODE = "tariff_mode"
CONF_CHEAP_PRICE_PLN = "cheap_price_pln"
CONF_PEAK_PRICE_PLN = "peak_price_pln"
CONF_GRID_VOLTAGE = "grid_voltage"
CONF_BIVALENCE_TEMP = "bivalence_temp"
CONF_MAX_BACKUP_KW = "max_backup_kw"
CONF_BASE_HEAT_OFFSET = "base_heat_offset"
CONF_CHEAP_OFFSET_BOOST = "cheap_offset_boost"
CONF_PEAK_OFFSET_CUT = "peak_offset_cut"
CONF_AUTO_ENABLE_ENTITIES = "auto_enable_entities"
CONF_NOMINAL_FLOW_L_MIN = "nominal_flow_l_min"

# Emitter types
EMITTER_UNDERFLOOR = "underfloor"
EMITTER_RADIATORS = "radiators"
EMITTER_MIXED = "mixed"
EMITTER_TYPES = [EMITTER_UNDERFLOOR, EMITTER_RADIATORS, EMITTER_MIXED]

EMITTER_DELTA_T_TARGETS: dict[str, tuple[float, float]] = {
    EMITTER_UNDERFLOOR: (4.0, 7.0),
    EMITTER_RADIATORS: (7.0, 10.0),
    EMITTER_MIXED: (5.0, 8.5),
}

# Tariff modes
TARIFF_G12W = "g12w"
TARIFF_FLAT = "flat"
TARIFF_MODES = [TARIFF_G12W, TARIFF_FLAT]

# Defaults
DEFAULT_EMITTER_TYPE = EMITTER_UNDERFLOOR
DEFAULT_TARIFF_MODE = TARIFF_G12W
DEFAULT_CHEAP_PRICE_PLN = 0.72
DEFAULT_PEAK_PRICE_PLN = 1.35
DEFAULT_GRID_VOLTAGE = 230.0
DEFAULT_BIVALENCE_TEMP = -7.0
DEFAULT_MAX_BACKUP_KW = 6.0
DEFAULT_BASE_HEAT_OFFSET = 0
DEFAULT_CHEAP_OFFSET_BOOST = 1
DEFAULT_PEAK_OFFSET_CUT = -1
DEFAULT_AUTO_ENABLE_ENTITIES = True
DEFAULT_NOMINAL_FLOW_L_MIN = 20.0

# Hardware / optimizer safety bounds
MIN_BIVALENCE_TEMP = -20.0
MAX_BIVALENCE_TEMP = 5.0
STEP_BIVALENCE_TEMP = 0.5

MIN_OFFSET = -5
MAX_OFFSET = 5

OPTIMIZER_WRITE_COOLDOWN_SECONDS = 900  # 15 minutes EEPROM wear protection
BUS_SATURATION_THRESHOLD = 42
HISTORY_MAX_POINTS = 288  # 24 hours at 5-minute resolution
NIBE_LOG_SET_MAX_SLOTS = 20
DEFAULT_NIBE_MODEL_ID = 9350  # BA-SVM 10-200 / VVM320 firmware family
BATTERY_ROUND_TRIP_EFFICIENCY = 0.90

# Dead EB100 registers on BA-SVM 10-200 split hydroboxes (report unknown/0 when EB101 is active)
DEPRECATED_EB100_REGISTERS: tuple[int, ...] = (
    40008,
    40012,
    43437,
    44298,
    44300,
    44306,
    44308,
)


@dataclass(frozen=True)
class NibeRegisterSpec:
    """Definition of a NIBE Modbus/NibeGW register for VVM320 / BA-SVM 10-200 + EB101."""

    address: int
    title: str
    unit: str | None
    size: str
    factor: int
    key: str
    tier: int  # 1 = LOG.SET fast-push, 2 = slow-polled / writable control


# Exact 20 single-slot registers (16-bit / 8-bit) for BA-SVM 10-200 / VVM320 + EB101
LOG_SET_REGISTERS: tuple[NibeRegisterSpec, ...] = (
    NibeRegisterSpec(40004, "BT1 Outdoor Temperature", "°C", "s16", 10, "bt1_outdoor", 1),
    NibeRegisterSpec(40121, "BT63 Add Supply Temp", "°C", "s16", 10, "bt63_supply", 1),
    NibeRegisterSpec(40071, "BT25 Ext. Supply", "°C", "s16", 10, "bt25_supply", 1),
    NibeRegisterSpec(44058, "EB101-EP14-BT12 Condensor Out", "°C", "s16", 10, "bt12_condenser_out", 1),
    NibeRegisterSpec(44055, "EB101-EP14-BT3 Return Temp.", "°C", "s16", 10, "eb101_bt3_return", 1),
    NibeRegisterSpec(43009, "Calc. Supply S1", "°C", "s16", 10, "calc_supply_s1", 1),
    NibeRegisterSpec(40013, "BT7 HW Top", "°C", "s16", 10, "bt7_hw_top", 1),
    NibeRegisterSpec(40014, "BT6 HW Load", "°C", "s16", 10, "bt6_hw_load", 1),
    NibeRegisterSpec(43005, "Degree Minutes (16 bit)", "DM", "s16", 10, "degree_minutes", 1),
    NibeRegisterSpec(43084, "Int. el.add. Power", "kW", "s16", 100, "int_add_power", 1),
    NibeRegisterSpec(43086, "Prio", None, "u8", 1, "prio", 1),
    NibeRegisterSpec(44396, "EB101 Speed charge pump", "%", "u8", 1, "eb101_charge_pump_speed", 1),
    NibeRegisterSpec(44706, "EB101-EP14 Calculated Power Outdoor Unit", "kW", "u8", 1, "eb101_calc_power", 1),
    NibeRegisterSpec(44059, "EB101-EP14-BT14 Hot Gas Temp", "°C", "s16", 10, "bt14_hot_gas", 1),
    NibeRegisterSpec(44363, "EB101-EP14-BT16 Evaporator", "°C", "s16", 10, "bt16_evaporator", 1),
    NibeRegisterSpec(44701, "EB101-EP14 Actual Cpr Frequency Outdoor Unit", "Hz", "s16", 10, "cpr_freq", 1),
    NibeRegisterSpec(44703, "EB101-EP14 Defrosting Outdoor Unit", None, "u8", 1, "defrosting", 1),
    NibeRegisterSpec(44866, "EB101-EP14 Current Sensor", "A", "s16", 10, "eb101_current", 1),
    NibeRegisterSpec(45001, "Alarm", None, "s16", 1, "alarm", 1),
    NibeRegisterSpec(44075, "EB101-EP14 Alarm number", None, "u16", 1, "eb101_alarm", 1),
)

# Tier 2: Slow-polled energy/start/runtime counters, optional BF1, and writable tuning settings
TIER2_REGISTERS: tuple[NibeRegisterSpec, ...] = (
    NibeRegisterSpec(44978, "EB101-EP14 Inverter Temperature", "°C", "s16", 10, "inverter_temp", 2),
    NibeRegisterSpec(40072, "BF1 EP14 Flow", "l/m", "s16", 10, "bf1_flow", 2),
    NibeRegisterSpec(40074, "EB100-FR1 Anode Status", None, "s16", 1, "anode_status", 2),
    NibeRegisterSpec(42395, "EB101-EP14 Heat Meter - Heat Cpr and Add", "kWh", "u32", 10, "hm_heat_total", 2),
    NibeRegisterSpec(42393, "EB101-EP14 Heat Meter - HW Cpr and Add", "kWh", "u32", 10, "hm_hw_total", 2),
    NibeRegisterSpec(42439, "Heat Meter - Heat Cpr and Add - Total system", "kWh", "u32", 10, "hm_sys_heat_total", 2),
    NibeRegisterSpec(42437, "Heat Meter - HW Cpr and Add - Total system", "kWh", "u32", 10, "hm_sys_hw_total", 2),
    NibeRegisterSpec(44069, "EB101-EP14 Compressor starts", None, "u32", 1, "cpr_starts", 2),
    NibeRegisterSpec(44071, "EB101-EP14 Tot. op.time compr", "h", "u32", 1, "cpr_tot_hours", 2),
    NibeRegisterSpec(44073, "EB101-EP14 Tot. HW op.time compr", "h", "u32", 1, "cpr_hw_hours", 2),
    NibeRegisterSpec(47007, "Heat Curve S1", None, "s8", 1, "heat_curve_s1", 2),
    NibeRegisterSpec(47011, "Heat Offset S1", None, "s8", 1, "heat_offset_s1", 2),
    NibeRegisterSpec(47041, "Hot water comfort mode", None, "s8", 1, "hw_comfort_mode", 2),
    NibeRegisterSpec(47206, "DM start heating", None, "s16", 1, "dm_start_heating", 2),
    NibeRegisterSpec(47212, "Max int add. power", "kW", "s16", 100, "max_int_add_power", 2),
    NibeRegisterSpec(47376, "Stop Temperature Additive", "°C", "s16", 10, "stop_temp_additive", 2),
)

ALL_RECOMMENDED_REGISTERS: tuple[NibeRegisterSpec, ...] = LOG_SET_REGISTERS + TIER2_REGISTERS
REGISTER_BY_KEY: dict[str, NibeRegisterSpec] = {r.key: r for r in ALL_RECOMMENDED_REGISTERS}
REGISTER_BY_ADDRESS: dict[int, NibeRegisterSpec] = {r.address: r for r in ALL_RECOMMENDED_REGISTERS}

# Informational NIBE status codes on alarm registers that do not represent hardware faults
NIBE_INFO_ALARM_CODES: frozenset[int] = frozenset({183})

# Common NIBE BA-SVM / VVM320 / EB101 (F2040/AMS/HBS) alarm codes
NIBE_ALARM_DESCRIPTIONS: dict[int, tuple[str, str]] = {
    45: ("Low pressure / defrost / outdoor communication warning", "Ostrzeżenie niskiego ciśnienia / odszraniania / komunikacji EB101"),
    51: ("Outdoor sensor BT1/BT28 fault", "Błąd czujnika zewnętrznego BT1/BT28"),
    162: ("High condenser out temperature (BT12)", "Za wysoka temperatura na wyjściu skraplacza (BT12)"),
    163: ("High condenser return temperature (BT3)", "Za wysoka temperatura powrotu skraplacza (BT3)"),
    166: ("Titanium anode / AA8 board fault (FR1)", "Błąd anody tytanowej / płytki AA8 (FR1)"),
    181: ("Communication lost with accessory / MODBUS40 / NibeGW", "Utrata komunikacji z akcesorium / MODBUS40 / NibeGW"),
    183: ("Defrosting in progress (informational)", "Trwa odszranianie jednostki zewnętrznej (informacja)"),
    220: ("Low flow / Flow sensor BF1 fault", "Zbyt niski przepływ lub błąd przepływomierza BF1"),
    251: ("Communication fault EB101 outdoor unit", "Błąd komunikacji z jednostką zewnętrzną EB101"),
    280: ("High pressure switch / pressostat tripped", "Zadziałał presostat wysokiego ciśnienia (HP)"),
    281: ("Low pressure switch / refrigerant shortage", "Niskie ciśnienie czynnika (LP) — sprawdź szczelność / odszranianie"),
    282: ("High compressor hot gas temperature (BT14)", "Za wysoka temperatura gorącego gazu sprężarki (BT14)"),
    291: ("Outdoor unit inverter / compressor protection active", "Zabezpieczenie falownika / sprężarki jednostki zewnętrznej"),
}
