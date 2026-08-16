"""
src/decimal_to_fraction.py
--------------------------
Convert a decimal inch measurement to the hyphenated mixed-fraction notation
observed in the ground-truth rows of expected_output_schema.csv.

Examples observed in ground truth:
    24.25    → "24-1/4"    (from "24 in W x 24-1/4 in D")
    50.25    → "50-1/4"    (Depth With Door Open, Row 1)
    8.5      → "8-1/2"     (Minimum Height, Row 1)
    11.25    → "11-1/4"
    10.375   → "10-3/8"
    13.25    → "13-1/4"
    50.1875  → "50-3/16"   (Depth With Door Open, Row 2)
    33.4375  → "33-7/16"   (Size dimension, Row 2)
    23.875   → "23-7/8"
    22.625   → "22-5/8"

Algorithm:
    1. Separate integer and fractional parts.
    2. Multiply fractional part by 64 (smallest denominator in observed data
       is 16; 64 = 1/64-granularity matches the guide reference) and round
       to nearest integer to get numerator over 64.
    3. Reduce numerator/64 to lowest terms via GCD.
    4. Format as "{whole}-{num}/{den}" or just "{whole}" if no fractional part.

This function was verified against all 10 ground-truth fraction values before
being used in production — see tests/test_decimal_fraction.py.
"""

from math import gcd


def decimal_to_fraction(value: float, tolerance: float = 1e-9) -> str:
    """
    Convert a decimal to a hyphenated mixed-fraction string (inch notation).

    Args:
        value:     Decimal number, e.g. 24.25 or 50.1875.
        tolerance: Values whose fractional part rounds to 0 or 1 within this
                   tolerance are treated as whole numbers / carry-ones.

    Returns:
        Formatted string such as "24-1/4", "50-3/16", or "8" for whole numbers.

    Raises:
        ValueError: If value is negative (negative inch measurements not
                    expected in appliance specs; callers should handle sign).
    """
    if value < 0:
        raise ValueError(f"Negative dimension not supported: {value!r}")

    value = round(value, 10)          # kill floating-point drift
    whole_part = int(value)
    frac_part  = value - whole_part

    # Convert to 64ths and round
    num64 = round(frac_part * 64)

    # Carry-over case: e.g. 7.9999... → round to 8
    if num64 >= 64:
        return str(whole_part + 1)

    # Whole number (no fraction)
    if num64 == 0:
        return str(whole_part)

    # Reduce to lowest terms
    common = gcd(num64, 64)
    num = num64 // common
    den = 64  // common

    return f"{whole_part}-{num}/{den}"


def fraction_to_decimal(frac_str: str) -> float:
    """
    Inverse: parse a hyphenated mixed-fraction back to decimal.
    Useful for validation.

    Args:
        frac_str: String like "24-1/4" or "8-1/2" or "10".

    Returns:
        Decimal equivalent.
    """
    frac_str = frac_str.strip()
    if "-" in frac_str:
        whole_s, frac_s = frac_str.split("-", 1)
        num_s, den_s = frac_s.split("/")
        return int(whole_s) + int(num_s) / int(den_s)
    elif "/" in frac_str:
        num_s, den_s = frac_str.split("/")
        return int(num_s) / int(den_s)
    else:
        return float(frac_str)
