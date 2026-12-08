import subprocess
import time
import datetime

BRANCH = "ai-auto-dev"
SLEEP_SECONDS = 180  # Wait 3 minutes between iterations to control API usage

PROMPT = (
    "Read CLAUDE.md, ROADMAP.md, and DEVLOG.md. "
    "In every iteration, research the current state of this twowords repository: inspect relevant code, "
    "tests, documentation, and recent history before selecting work. Use only research sources actually "
    "available to you, and never present assumptions as verified facts. "
    "Pick ONE unchecked task from ROADMAP.md, or identify and add ONE evidence-based, high-value "
    "repository improvement when all listed tasks are complete. Do not finish with research or planning "
    "alone: implement the selected improvement in this repository and verify it. "
    "Implement the changes cleanly in the codebase (including index.html or game scripts). "
    "Follow existing architecture, naming, and visual style. For character movement, combat, shaders, "
    "visual effects, or HUD work, first inspect the relevant code and rendering/UI setup. "
    "Use stylized anime action-MMORPG principles: stepped combat timing where appropriate, clear "
    "anticipation and impact, decoupled animation and gameplay state, buffered/cancelable combat "
    "transitions, and server-authoritative hit validation when the project supports networking. "
    "Design the HUD as a context-adaptive modular system: keep the world visually dominant, group "
    "essential combat information near the lower center, and progressively reveal or fade secondary "
    "widgets by combat and interaction context. Support glanceable indicators with optional detailed "
    "tooltips or panels, movable/resizable layouts where the existing architecture allows, readable "
    "controller focus and targets, and styling consistent with the game. Keep peripheral areas sparse. "
    "Do not invent research claims or add placeholders. When establishing a reusable animation, shader, "
    "combat, or HUD standard, record a concise rule in .claude/rules/anime-mmorpg-animation.md. "
    "Verify there are no syntax or runtime errors. "
    "Check off the task in ROADMAP.md and append a 3-line summary to DEVLOG.md."
)

def run(cmd):
    return subprocess.run(cmd, shell=True, text=True, capture_output=True)

def main():
    run(f"git checkout -B {BRANCH}")
    print(f"[{datetime.datetime.now()}] Starting local autonomous loop on branch '{BRANCH}'...")

    while True:
        print(f"\n--- New Iteration: {datetime.datetime.now()} ---")
        # Sync with any changes the GitHub cloud agent made
        run(f"git pull origin {BRANCH} --rebase")

        # Run Claude Code headlessly
        result = run(f'claude -p "{PROMPT}" --allowedTools "Edit,Write,Bash,Read"')
        print(result.stdout or result.stderr)

        # Commit and push if files changed
        status = run("git status --porcelain").stdout.strip()
        if status:
            run("git add .")
            run('git commit -m "chore(ai-local): autonomous game & framework improvement"')
            run(f"git push -u origin {BRANCH}")
            print("Changes committed and pushed to GitHub.")
        else:
            print("No file changes detected in this pass.")

        time.sleep(SLEEP_SECONDS)

if __name__ == "__main__":
    main()
