"""Notification: pipeline қорытындысын GitHub Job Summary-ге (және консольге) жазады.

Аргумент: --status success|failure. GitHub-та GITHUB_STEP_SUMMARY, GITHUB_REPOSITORY,
GITHUB_SHA, GITHUB_RUN_ID айнымалылары автоматты беріледі. Нақты хабарландыру
(e-mail) GitHub-тың өзінен келеді; Slack/Telegram webhook қосу үшін workflow-дағы
жабық (comment) қадамды қараңыз.
"""
import argparse
import os
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--status", required=True)
    opts = ap.parse_args()
    repo = os.environ.get("GITHUB_REPOSITORY", "local/student-registration")
    sha = os.environ.get("GITHUB_SHA", "local")[:7]
    run = os.environ.get("GITHUB_RUN_ID", "0")
    icon = "OK" if opts.status == "success" else "FAILED"
    text = (f"## CI/CD нәтижесі: {icon}\n\n"
            f"- Репозиторий: {repo}\n- Commit: {sha}\n- Run: {run}\n- Статус: {opts.status}\n")
    print(text)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with Path(summary).open("a", encoding="utf-8") as handle:
            handle.write(text)


if __name__ == "__main__":
    main()
