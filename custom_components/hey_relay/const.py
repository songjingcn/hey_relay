"""Constants for the Hey Relay (hey.relay.h100) integration."""
from __future__ import annotations

DOMAIN = "hey_relay"
MANUFACTURER = "Hey"
DEFAULT_NAME = "智能断路器"
DEFAULT_SCAN_INTERVAL = 30
DEFAULT_TIMEOUT = 10

CONF_DID = "did"
CONF_IP = "ip"
CONF_TOKEN = "token"
CONF_NAME = "name"
CONF_MODEL = "model"

MODEL_H100 = "hey.relay.h100"
SUPPORTED_MODELS = (MODEL_H100,)

# MIoT service / property ids (siid, piid) — verified against devices
PROP_SWITCH = (2, 1)
PROP_TEMPERATURE = (2, 6)
PROP_DEFAULT_POWER_ON_STATE = (2, 8)
PROP_ENERGY = (3, 1)
PROP_CURRENT = (3, 2)
PROP_VOLTAGE = (3, 3)
PROP_LEAKAGE = (3, 4)
PROP_POWER = (3, 6)
PROP_OVERVOLTAGE = (4, 1)
PROP_OVERCURRENT = (4, 2)
PROP_OVERLEAKAGE = (4, 3)

READ_PROPS = [
    PROP_SWITCH,
    PROP_TEMPERATURE,
    PROP_ENERGY,
    PROP_CURRENT,
    PROP_VOLTAGE,
    PROP_LEAKAGE,
    PROP_POWER,
]

# Raw value scaling. The spec declares electric-power in watt and the
# remaining electrical fields as plain integers; the factors below were
# derived from live readings (234 V, 11849 raw, 1682 raw electric-power).
SCALE_CURRENT = 0.001     # raw -> A
SCALE_POWER = 1.0         # raw -> W
SCALE_ENERGY = 0.001      # raw -> kWh
SCALE_LEAKAGE = 1.0       # raw -> mA
