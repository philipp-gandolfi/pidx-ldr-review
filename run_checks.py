"""Check synthetic examples against the official locally supplied PIDX schema."""

import argparse
import json
from pathlib import Path

from pidx_check import check


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--schema", required=True, type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    expected = json.loads((root / "evidence/results.json").read_text())
    failures = []
    for case in expected:
        path = root / "fixtures" / (case["case"] + ".xml")
        previous = None
        if "reversal" in case["case"]:
            previous = root / "fixtures/normal.xml"
        result = check(path, args.schema, previous)
        xsd = next(item["status"] for item in result["findings"] if item["rule"] == "XSD")
        matched = result["status"] == case["expected"] and xsd == case["xsd"]
        print(case["case"], "expected=" + case["expected"],
              "actual=" + result["status"], "XSD=" + xsd,
              "PASS" if matched else "FAIL")
        if not matched:
            failures.append(case["case"])
    print(f"{len(expected) - len(failures)}/{len(expected)} cases matched expectations")
    return bool(failures)


if __name__ == "__main__":
    raise SystemExit(main())
