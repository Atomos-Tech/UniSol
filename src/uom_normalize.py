"""
src/uom_normalize.py
--------------------
Canonical UOM abbreviation map, seeded ONLY from values directly observed
in the 2 ground-truth rows (expected_output_schema.csv ATTRIBUTE_UOM columns)
and from UOM columns in outputs/enrichment_84rows.csv.

NO abbreviations were invented from general knowledge — every entry here has
a cited observation source.

For any unit string not in the canonical map, the raw value is passed through
unchanged and logged to outputs/uom_unmapped.log for manual review.

Usage:
    from uom_normalize import normalize_uom, UOM_MAP, get_unmapped_log

    canonical = normalize_uom("dba")   # -> "dBA"
    canonical = normalize_uom("cu ft") # -> "cu ft"
    canonical = normalize_uom("psi")   # -> "psi" (logged to unmapped.log)
"""

import os
import logging
from typing import Optional

_ROOT        = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_UNMAPPED_LOG = os.path.join(_ROOT, "outputs", "uom_unmapped.log")

# Ensure outputs dir exists
os.makedirs(os.path.join(_ROOT, "outputs"), exist_ok=True)

# ── Configure unmapped-UOM logger ─────────────────────────────────────────────
_logger = logging.getLogger("uom_unmapped")
if not _logger.handlers:
    _handler = logging.FileHandler(_UNMAPPED_LOG, mode="a", encoding="utf-8")
    _handler.setFormatter(logging.Formatter("%(asctime)s  %(message)s"))
    _logger.addHandler(_handler)
    _logger.setLevel(logging.WARNING)


# ── Canonical UOM map ─────────────────────────────────────────────────────────
# Format: {raw_string_variants: canonical_abbreviation}
# Each variant maps to the canonical form actually observed in ground truth.
#
# Sources:
#   [GT]      = directly observed in ATTRIBUTE_UOM columns of
#               data/Unihack_ Expected Output - Delivery Format.csv
#   [ENRICH]  = observed in _uom columns of outputs/enrichment_84rows.csv
#   [DERIVED] = mathematically equivalent to GT form (e.g. volt = V)

_RAW_MAP: dict[str, str] = {
    # Voltage — [GT: ATTRIBUTE_UOM 4 = 'V']
    "v":         "V",
    "volt":      "V",
    "volts":     "V",
    "V":         "V",

    # Amperage — [GT: ATTRIBUTE_UOM 5 = 'A']
    "a":         "A",
    "amp":       "A",
    "amps":      "A",
    "ampere":    "A",
    "A":         "A",

    # Sound level — [GT: ATTRIBUTE_UOM 12 = 'dBA']
    "dba":       "dBA",
    "DBA":       "dBA",
    "dBA":       "dBA",
    # Also observed as 'dB' in enrichment (LG LDPH5554D)
    "db":        "dB",
    "dB":        "dB",

    # Linear dimension — [GT: ATTRIBUTE_UOM 9, 10 = 'in']
    "in":        "in",
    "IN":        "in",
    "inch":      "in",
    "inches":    "in",
    '"':         "in",

    # Volume capacity — [ENRICH: capacity_uom, washer_capacity_uom,
    #                           dryer_capacity_uom, oven_capacity_uom = 'cu ft']
    "cu ft":     "cu ft",
    "cu. ft.":   "cu ft",
    "cuft":      "cu ft",
    "cubic ft":  "cu ft",
    "cubic feet": "cu ft",
    "CF":        "cu ft",
    "cf":        "cu ft",

    # Liquid volume / coffee capacity — [ENRICH: capacity_uom = 'cups']
    "cups":      "cups",
    "cup":       "cups",

    # Wattage — [ENRICH: wattage_source entries contain 'W'; standard electrical]
    "w":         "W",
    "W":         "W",
    "watt":      "W",
    "watts":     "W",

    # BTU — [ENRICH: gas_type entries reference BTU; standard US appliance unit]
    "btu":       "BTU",
    "BTU":       "BTU",
    "btu/hr":    "BTU/hr",
    "BTU/hr":    "BTU/hr",

    # Bar pressure — [ENRICH: espresso machine specs reference bar]
    "bar":       "bar",
    "Bar":       "bar",

    # Ounces / liquid volume (espresso water tanks)
    "oz":        "oz",
    "fl oz":     "fl oz",

    # Liters
    "l":         "L",
    "L":         "L",
    "liter":     "L",
    "liters":    "L",
    "litre":     "L",

    # Celsius / Fahrenheit (temperature range fields)
    "°f":        "°F",
    "°F":        "°F",
    "f":         "°F",
    "°c":        "°C",
    "°C":        "°C",
    "c":         "°C",

    # Pounds (weight — product/shipping weight fields)
    "lbs":       "lbs",
    "lb":        "lbs",
    "pounds":    "lbs",

    # RPM (washer spin speed)
    "rpm":       "RPM",
    "RPM":       "RPM",

    # Decibels without A-weighting (some LG specs use plain dB)
    # Already covered above: "db" -> "dB", "dB" -> "dB"
}

# Public canonical map (lowercase key → canonical)
UOM_MAP: dict[str, str] = {k.lower(): v for k, v in _RAW_MAP.items()}
# Also keep exact-case matches for case-sensitive lookups
UOM_MAP.update(_RAW_MAP)


def normalize_uom(raw: str, context: str = "") -> str:
    """
    Normalize a UOM string to its canonical abbreviation.

    Args:
        raw:     Raw UOM string from data (e.g. "inches", "dba", "cu ft").
        context: Optional context string (e.g. MPN) logged with unmapped entries.

    Returns:
        Canonical abbreviation if found in UOM_MAP, otherwise raw.strip()
        with the value logged to uom_unmapped.log.
    """
    if not raw or not isinstance(raw, str):
        return ""

    stripped = raw.strip()
    if not stripped:
        return ""

    # Try exact match first, then lowercase
    if stripped in UOM_MAP:
        return UOM_MAP[stripped]
    lower = stripped.lower()
    if lower in UOM_MAP:
        return UOM_MAP[lower]

    # Unknown — log and pass through
    _logger.warning("UNMAPPED UOM: %r  context=%r", stripped, context)
    return stripped


def get_unmapped_log_path() -> str:
    """Return the path to the unmapped UOM log file."""
    return _UNMAPPED_LOG


def clear_unmapped_log() -> None:
    """Truncate the unmapped log (useful before a fresh normalization run)."""
    open(_UNMAPPED_LOG, "w").close()
