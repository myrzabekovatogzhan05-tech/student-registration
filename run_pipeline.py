"""Жергілікті pipeline: .github/workflows/ci.yml этаптарын (Build -> Test || Analysis -> Quality Gate
-> Deploy -> Notify) дәл сол командалармен компьютерде орындайды.

GitHub Actions сияқты: commit/тегті таза қалтаға шығарады (checkout), әр этаптың logын сақтайды,
алдыңғы этап құласа, келесілері SKIPPED болады.

  python run_pipeline.py --ref HEAD --label run-1
Нәтиже: out/<label>/ (логтар, pipeline.json, artifacts/)
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = sys.executable
MIN_COVERAGE = os.environ.get("MIN_COVERAGE", "85")

STAGES = {
    "build": {"needs": [], "cmds": [
        [PY, "-m", "pip", "install", "-q", "-r", "requirements-dev.txt"],
        [PY, "-m", "compileall", "-q", "student_registration"],
        [PY, "-m", "build", "-q"],
    ]},
    "test": {"needs": ["build"], "cmds": [
        [PY, "-m", "pytest", "--junitxml=reports/junit.xml", "--cov=student_registration", "--cov-branch",
         "--cov-report=json:reports/coverage.json", "--cov-report=xml:reports/coverage.xml",
         "--cov-report=html:reports/htmlcov", "--cov-report=term-missing"],
    ]},
    "analysis": {"needs": ["build"], "cmds": [
        [PY, "-m", "flake8", "student_registration", "tests", "scripts", "--output-file=reports/flake8.txt"],
        [PY, "-m", "bandit", "-r", "student_registration", "-f", "json", "-o", "reports/bandit.json"],
    ], "always_cmds": [1]},
    "quality-gate": {"needs": ["test", "analysis"], "cmds": [
        [PY, "scripts/quality_gate.py", "--reports", "reports", "--min-coverage", MIN_COVERAGE],
    ]},
    "deploy": {"needs": ["quality-gate"], "cmds": []},
}


def run_stage(name, spec, work, logdir, results):
    if any(results.get(n, {}).get("status") != "success" for n in spec["needs"]):
        results[name] = {"status": "skipped", "seconds": 0}
        print(f"[{name:<13}] SKIPPED (алдыңғы этап сәтсіз)")
        return
    start = time.time()
    status = "success"
    chunks = []
    for index, cmd in enumerate(spec["cmds"]):
        if status == "failure" and index not in spec.get("always_cmds", []):
            continue
        shown = " ".join(Path(c).name if c == PY else c for c in cmd)
        chunks.append(f"$ {shown}\n")
        proc = subprocess.run(cmd, cwd=work, capture_output=True, text=True, encoding="utf-8", errors="replace")
        chunks.append(proc.stdout + proc.stderr)
        if proc.returncode != 0:
            status = "failure"
            chunks.append(f"\nExit code: {proc.returncode}\n")
    if name == "deploy" and status == "success":
        target = logdir / "deploy_staging"
        shutil.copytree(work / "dist", target, dirs_exist_ok=True)
        chunks.append(f"Deploy (имитация): {[p.name for p in target.iterdir()]} -> staging\n")
    (logdir / f"{name}.log").write_text("".join(chunks), encoding="utf-8")
    results[name] = {"status": status, "seconds": round(time.time() - start, 1)}
    print(f"[{name:<13}] {status.upper()} ({results[name]['seconds']} s)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", default="HEAD", help="git commit/тег")
    ap.add_argument("--label", required=True)
    opts = ap.parse_args()

    logdir = ROOT / "out" / opts.label
    if logdir.exists():
        shutil.rmtree(logdir, ignore_errors=True)
    logdir.mkdir(parents=True)
    sha = subprocess.run(["git", "rev-parse", "--short", opts.ref], cwd=ROOT, capture_output=True,
                         text=True, check=True).stdout.strip()
    msg = subprocess.run(["git", "log", "-1", "--format=%s", opts.ref], cwd=ROOT, capture_output=True,
                         text=True, check=True).stdout.strip()
    print(f"Pipeline {opts.label}: commit {sha} - {msg}")

    work = Path(tempfile.mkdtemp(prefix="ci_"))
    archive = subprocess.run(["git", "archive", opts.ref], cwd=ROOT, capture_output=True, check=True).stdout
    subprocess.run(["tar", "-x", "-C", str(work)], input=archive, check=True)
    (work / "reports").mkdir()

    results = {}
    for name, spec in STAGES.items():
        run_stage(name, spec, work, logdir, results)
    failed = any(r["status"] == "failure" for r in results.values())
    notify_status = "failure" if failed else "success"
    subprocess.run([PY, "scripts/notify.py", "--status", notify_status], cwd=work, capture_output=True)

    art = logdir / "artifacts"
    for folder in ("reports", "dist"):
        if (work / folder).exists():
            shutil.copytree(work / folder, art / folder, dirs_exist_ok=True)
    (logdir / "pipeline.json").write_text(json.dumps(
        {"label": opts.label, "commit": sha, "message": msg, "result": notify_status, "stages": results},
        ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Қорытынды: {notify_status.upper()}  ->  out/{opts.label}/")
    shutil.rmtree(work, ignore_errors=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
