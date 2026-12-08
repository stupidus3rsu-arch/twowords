import argparse
import datetime
import shutil
import subprocess
import time
from pathlib import Path


DEFAULT_INTERVAL_SECONDS = 180
REPOSITORY_ROOT = Path(__file__).resolve().parent

PROMPT = (
    "Research this repository before proposing a change. Inspect its actual source files, tests, "
    "documentation, and recent Git history; do not assume files or features exist. "
    "Use fleet mode to delegate independent, read-only research to subagents. Ask them to report "
    "evidence and candidate improvements without editing files. As the main agent, verify their "
    "findings, choose at most ONE small, high-value change, implement it, and run the most relevant "
    "available checks. Prefer improving existing app behavior; do not invent product requirements, "
    "create placeholders, or add planning/changelog files just to satisfy an assumed workflow. "
    "If the repository lacks enough app code or evidence for a responsible change, make no edits "
    "and explain what is missing. Never commit or push changes."
)


def positive_seconds(value: str) -> int:
    seconds = int(value)
    if seconds <= 0:
        raise argparse.ArgumentTypeError("interval must be a positive number of seconds")
    return seconds


def run_iteration(copilot_executable: str) -> int:
    print(f"\n--- New iteration: {datetime.datetime.now().astimezone().isoformat()} ---", flush=True)
    command = [
        copilot_executable,
        "--fleet",
        "--prompt",
        PROMPT,
        "--allow-tool=write",
        "--allow-tool=shell(npm:*)",
        "--allow-tool=shell(npx:*)",
        "--allow-tool=shell(node:*)",
        "--allow-tool=shell(python:*)",
        "--allow-tool=shell(python3:*)",
        "--allow-tool=shell(pytest:*)",
        "--allow-tool=shell(make:*)",
        "--deny-tool=shell(git commit)",
        "--deny-tool=shell(git push)",
        "--deny-tool=shell(git reset)",
        "--deny-tool=shell(git checkout)",
    ]
    result = subprocess.run(command, cwd=REPOSITORY_ROOT, check=False)
    if result.returncode:
        print(f"Copilot exited with status {result.returncode}.", flush=True)
    return result.returncode


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Research and make one evidence-based repository improvement per Copilot fleet run."
    )
    parser.add_argument(
        "--once",
        action="store_true",
        help="run one improvement cycle and exit instead of looping",
    )
    parser.add_argument(
        "--interval",
        type=positive_seconds,
        default=DEFAULT_INTERVAL_SECONDS,
        metavar="SECONDS",
        help=f"pause between cycles (default: {DEFAULT_INTERVAL_SECONDS})",
    )
    args = parser.parse_args()

    copilot_executable = shutil.which("copilot")
    if copilot_executable is None:
        parser.error("GitHub Copilot CLI ('copilot') is not installed or not on PATH")

    print(
        f"[{datetime.datetime.now().astimezone().isoformat()}] "
        f"Starting repository improvement loop in {REPOSITORY_ROOT}.",
        flush=True,
    )
    try:
        while True:
            run_iteration(copilot_executable)
            if args.once:
                break
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\nStopped by user.", flush=True)


if __name__ == "__main__":
    main()
