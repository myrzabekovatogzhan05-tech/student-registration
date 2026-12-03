"""Quality Gate: тест, coverage, flake8, bandit нәтижелерін тексереді.

Бір шарт орындалмаса, процесс 1 кодымен аяқталады да, pipeline Deploy-ға өтпейді.
Қолдану:
  python scripts/quality_gate.py --reports reports --min-coverage 85
"""
import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def read_tests(path):
    root = ET.parse(path).getroot()
    suite = root if root.tag == "testsuite" else root.find("testsuite")
    total = int(suite.get("tests", 0))
    bad = int(suite.get("failures", 0)) + int(suite.get("errors", 0))
    return total, bad


def read_coverage(path):
    return float(json.loads(Path(path).read_text(encoding="utf-8"))["totals"]["percent_covered"])


def read_flake8(path):
    lines = [ln for ln in Path(path).read_text(encoding="utf-8").splitlines() if ln.strip()]
    return len(lines)


def read_bandit(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    severity = {"HIGH": 0, "MEDIUM": 0, "LOW": 0}
    for item in data.get("results", []):
        severity[item["issue_severity"]] += 1
    return severity


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reports", default="reports")
    ap.add_argument("--min-coverage", type=float, default=85.0)
    opts = ap.parse_args()
    rep = Path(opts.reports)

    total, bad = read_tests(rep / "junit.xml")
    coverage = read_coverage(rep / "coverage.json")
    style = read_flake8(rep / "flake8.txt")
    sec = read_bandit(rep / "bandit.json")

    rules = [
        ("Тесттер: сәтсіз саны = 0", f"{bad} / {total}", bad == 0 and total > 0),
        (f"Coverage >= {opts.min_coverage:g}%", f"{coverage:.1f}%", coverage >= opts.min_coverage),
        ("flake8: ескертулер саны = 0", str(style), style == 0),
        ("bandit: HIGH/MEDIUM осалдық = 0", f"H={sec['HIGH']} M={sec['MEDIUM']}",
         sec["HIGH"] == 0 and sec["MEDIUM"] == 0),
    ]
    print("QUALITY GATE")
    print("-" * 64)
    for title, value, ok in rules:
        print(f"{'PASS' if ok else 'FAIL'}  {title:<36} {value}")
    print("-" * 64)
    passed = all(ok for _, _, ok in rules)
    print("Нәтиже:", "PASSED" if passed else "FAILED")
    (rep / "quality_gate.json").write_text(json.dumps(
        {"passed": passed, "rules": [{"rule": t, "value": v, "ok": ok} for t, v, ok in rules]},
        ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
