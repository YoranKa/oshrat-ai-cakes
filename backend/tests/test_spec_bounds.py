"""Out-of-range values must be refused, not silently stored.

Fast and free — no server, no model calls:

    python tests/test_spec_bounds.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

for stream in (sys.stdout, sys.stderr):
    if hasattr(stream, "reconfigure"):
        stream.reconfigure(encoding="utf-8", errors="replace")

from schemas.cake import (  # noqa: E402
    CakeSpecification,
    describe_rejections,
    merge_specification,
)

RESULTS: list[tuple[str, bool, str]] = []


def check(name: str, passed: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(passed), detail))
    print(f"  [{'PASS' if passed else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))


def main() -> int:
    print("\n[bounds] out-of-range values are refused")

    # guests: ge=1 le=1000
    spec, rejected = merge_specification(CakeSpecification(), {"guests": 500000})
    check("absurd guest count is not stored", spec.guests is None, str(spec.guests))
    check("absurd guest count is reported", "guests" in rejected, str(rejected))

    # layers: ge=1 le=10
    spec, rejected = merge_specification(CakeSpecification(), {"layers": 97})
    check("absurd layer count is not stored", spec.layers is None, str(spec.layers))
    check("absurd layer count is reported", "layers" in rejected, str(rejected))

    # Both at once, the exact phrasing from the E2E run.
    spec, rejected = merge_specification(CakeSpecification(), {"guests": 500000, "layers": 97})
    check("both rejected together", set(rejected) == {"guests", "layers"}, str(sorted(rejected)))

    # A previously good value must survive a later bad one.
    good, _ = merge_specification(CakeSpecification(), {"guests": 25, "layers": 2})
    spec, rejected = merge_specification(good, {"guests": 999999})
    check("previous good value is kept when the new one is refused",
          spec.guests == 25, str(spec.guests))
    check("unrelated fields untouched by a rejection", spec.layers == 2, str(spec.layers))

    # Boundaries themselves are legal.
    for field, value in (("guests", 1), ("guests", 1000), ("layers", 1), ("layers", 10)):
        spec, rejected = merge_specification(CakeSpecification(), {field: value})
        check(f"boundary {field}={value} accepted",
              getattr(spec, field) == value and not rejected, str(rejected))

    # Just outside the boundary is refused.
    for field, value in (("guests", 0), ("guests", 1001), ("layers", 0), ("layers", 11)):
        spec, rejected = merge_specification(CakeSpecification(), {field: value})
        check(f"boundary {field}={value} refused",
              getattr(spec, field) is None and field in rejected, str(rejected))

    # Normal values still merge, and nothing is reported.
    spec, rejected = merge_specification(
        CakeSpecification(),
        {"occasion": "birthday", "guests": 20, "layers": 2, "colors": ["pink"]},
    )
    check("valid update merges cleanly",
          spec.guests == 20 and spec.layers == 2 and not rejected, str(rejected))

    # Nulls mean "no change" and must never count as a rejection.
    base, _ = merge_specification(CakeSpecification(), {"guests": 30})
    spec, rejected = merge_specification(base, {"guests": None, "flavor": "chocolate"})
    check("null update leaves the field alone",
          spec.guests == 30 and spec.flavor == "chocolate" and not rejected, str(rejected))

    # The message shown to the customer.
    hebrew = describe_rejections({"guests": 500000, "layers": 97}, "he")
    check("Hebrew notice names both fields and the legal range",
          "1000" in hebrew and "10" in hebrew and "אורחים" in hebrew, hebrew)

    english = describe_rejections({"guests": 500000}, "en")
    check("English notice states the range", "1 and 1000" in english, english)

    check("no notice when nothing was rejected", describe_rejections({}, "he") == "", "")

    passed = [r for r in RESULTS if r[1]]
    failed = [r for r in RESULTS if not r[1]]
    print("\n" + "=" * 60)
    print(f"PASSED {len(passed)}   FAILED {len(failed)}")
    for name, _, detail in failed:
        print(f"  - {name}: {detail}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
