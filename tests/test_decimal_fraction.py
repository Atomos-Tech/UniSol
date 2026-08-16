"""
tests/test_decimal_fraction.py
-------------------------------
Unit tests for src/decimal_to_fraction.py.

ALL test fixtures are derived from actual fractional values in the 2 ground-truth
rows of data/Unihack_ Expected Output - Delivery Format.csv. Every decimal value
was computed by reversing the fraction string (not assumed) and verified before
hardcoding — see the verification run in the Prompt 6 implementation notes.

Verification table (computed from fraction → decimal, not assumed):
    24-1/4   → 24 + 1/4  = 24.25    ✓
    50-1/4   → 50 + 1/4  = 50.25    ✓
    8-1/2    →  8 + 1/2  =  8.5     ✓
    11-1/4   → 11 + 1/4  = 11.25    ✓
    10-3/8   → 10 + 3/8  = 10.375   ✓
    13-1/4   → 13 + 1/4  = 13.25    ✓
    50-3/16  → 50 + 3/16 = 50.1875  ✓
    33-7/16  → 33 + 7/16 = 33.4375  ✓
    23-7/8   → 23 + 7/8  = 23.875   ✓
    22-5/8   → 22 + 5/8  = 22.625   ✓

Run with: python3 -m pytest tests/test_decimal_fraction.py -v
      or: python3 tests/test_decimal_fraction.py
"""

import sys
import os

# Allow import from src/ without installing the package
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from decimal_to_fraction import decimal_to_fraction, fraction_to_decimal


# ── Ground-truth fixtures ─────────────────────────────────────────────────────
# Source: data/Unihack_ Expected Output - Delivery Format.csv
# Row 1 (PDSH4816AF):  "24 in W x 24-1/4 in D", "50-1/4 in Depth With Door Open",
#                      "8-1/2 in Upper Rack", "11-1/4 in Lower Rack Minimum Height",
#                      "10-3/8 in Upper Rack", "13-1/4 in Lower Rack Maximum Height"
# Row 2 (WDTS7024RZ):  "50-3/16 in Depth With Door Open", "33-7/16 in H",
#                      "23-7/8 in W", "22-5/8 in D"

GT_FIXTURES: list[tuple[float, str]] = [
    (24.25,   "24-1/4"),    # Row 1: depth "24 in W x 24-1/4 in D"
    (50.25,   "50-1/4"),    # Row 1: Depth With Door Open
    (8.5,     "8-1/2"),     # Row 1: Min Height upper rack
    (11.25,   "11-1/4"),    # Row 1: Min Height lower rack
    (10.375,  "10-3/8"),    # Row 1: Max Height upper rack
    (13.25,   "13-1/4"),    # Row 1: Max Height lower rack
    (50.1875, "50-3/16"),   # Row 2: Depth With Door Open
    (33.4375, "33-7/16"),   # Row 2: Size height
    (23.875,  "23-7/8"),    # Row 2: Size width
    (22.625,  "22-5/8"),    # Row 2: Size depth
]


class TestGroundTruthFractions:
    """Tests derived strictly from observed ground-truth values."""

    def test_24_quarter(self):
        assert decimal_to_fraction(24.25) == "24-1/4"

    def test_50_quarter(self):
        assert decimal_to_fraction(50.25) == "50-1/4"

    def test_8_half(self):
        assert decimal_to_fraction(8.5) == "8-1/2"

    def test_11_quarter(self):
        assert decimal_to_fraction(11.25) == "11-1/4"

    def test_10_three_eighths(self):
        assert decimal_to_fraction(10.375) == "10-3/8"

    def test_13_quarter(self):
        assert decimal_to_fraction(13.25) == "13-1/4"

    def test_50_three_sixteenths(self):
        assert decimal_to_fraction(50.1875) == "50-3/16"

    def test_33_seven_sixteenths(self):
        assert decimal_to_fraction(33.4375) == "33-7/16"

    def test_23_seven_eighths(self):
        assert decimal_to_fraction(23.875) == "23-7/8"

    def test_22_five_eighths(self):
        assert decimal_to_fraction(22.625) == "22-5/8"


class TestEdgeCases:
    """Non-ground-truth edge cases verifying algorithm robustness."""

    def test_whole_number(self):
        """Integer inputs produce no fraction part."""
        assert decimal_to_fraction(24.0) == "24"
        assert decimal_to_fraction(0.0) == "0"
        assert decimal_to_fraction(100.0) == "100"

    def test_one_half(self):
        """0.5 → 1/2 (simplest non-trivial case)."""
        assert decimal_to_fraction(0.5) == "0-1/2"

    def test_one_quarter(self):
        assert decimal_to_fraction(0.25) == "0-1/4"

    def test_three_quarters(self):
        assert decimal_to_fraction(0.75) == "0-3/4"

    def test_one_eighth(self):
        assert decimal_to_fraction(0.125) == "0-1/8"

    def test_one_sixteenth(self):
        assert decimal_to_fraction(0.0625) == "0-1/16"

    def test_one_thirtysecond(self):
        assert decimal_to_fraction(0.03125) == "0-1/32"

    def test_one_sixtyfourth(self):
        """Smallest observable fraction (1/64)."""
        assert decimal_to_fraction(1 / 64) == "0-1/64"

    def test_carry_case(self):
        """
        Value very close to the next whole number should carry.
        e.g. 7.999... rounds to 8 (not 7-64/64).
        """
        result = decimal_to_fraction(7.999999999)
        assert result == "8", f"Expected '8', got {result!r}"

    def test_negative_raises(self):
        """Negative values should raise ValueError — not expected in specs."""
        try:
            decimal_to_fraction(-1.5)
            assert False, "Should have raised ValueError"
        except ValueError:
            pass

    def test_float_precision(self):
        """Floating-point noise must not corrupt output."""
        # 1/3 is not representable — round to nearest 64th
        result = decimal_to_fraction(1 / 3)
        # 1/3 * 64 = 21.333 → rounds to 21 → gcd(21,64)=1 → 21/64
        assert result == "0-21/64"


class TestInverseConsistency:
    """Verify decimal_to_fraction and fraction_to_decimal are exact inverses for GT values."""

    def test_all_gt_fixtures_round_trip(self):
        for dec, frac_str in GT_FIXTURES:
            # fraction_to_decimal(frac_str) should equal dec
            recovered = fraction_to_decimal(frac_str)
            assert abs(recovered - dec) < 1e-9, (
                f"fraction_to_decimal({frac_str!r}) = {recovered}, expected {dec}"
            )
            # decimal_to_fraction(dec) should equal frac_str
            generated = decimal_to_fraction(dec)
            assert generated == frac_str, (
                f"decimal_to_fraction({dec}) = {generated!r}, expected {frac_str!r}"
            )


# ── Standalone runner (no pytest needed) ──────────────────────────────────────
if __name__ == "__main__":
    test_classes = [
        TestGroundTruthFractions,
        TestEdgeCases,
        TestInverseConsistency,
    ]

    n_pass = 0
    n_fail = 0
    failures: list[str] = []

    for cls in test_classes:
        obj = cls()
        methods = [m for m in dir(cls) if m.startswith("test_")]
        for method_name in sorted(methods):
            method = getattr(obj, method_name)
            try:
                method()
                print(f"  PASS  {cls.__name__}.{method_name}")
                n_pass += 1
            except Exception as e:
                msg = f"  FAIL  {cls.__name__}.{method_name}: {e}"
                print(msg)
                failures.append(msg)
                n_fail += 1

    print(f"\n{'='*60}")
    print(f"Results: {n_pass} passed, {n_fail} failed")

    if n_fail == 0:
        # Also print the GT-fixture verification table for the report
        print("\nGround-truth fixture verification:")
        for dec, expected in GT_FIXTURES:
            result = decimal_to_fraction(dec)
            status = "✓" if result == expected else "✗ GOT " + result
            print(f"  {dec:>10} -> {expected:<12} {status}")
    else:
        print("\nFailing tests:")
        for f in failures:
            print(f)
        print("\nPaste this back to Claude for review before continuing.")
        sys.exit(1)
