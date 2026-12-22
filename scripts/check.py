#!/usr/bin/env python3
"""Static checks for the droid-stack plugin. Run from anywhere: python3 scripts/check.py"""
import json
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

SHIPPED = ("skills", "agents", "docs", "core", "hooks", "README.md")
EXEMPT = ("skills/droid-mode/scripts/watch-pr/", "skills/statechart/scripts/")

FORBIDDEN = [
    (r"poteto", "upstream persona name"),
    (r"\bpstack\b", "upstream plugin name"),
    (r"\bCursor\b|\.cursor\b|cursor-team-kit|cursor\.(com|sh)", "Cursor reference"),
    (r"\bgeneralPurpose\b|\bAskQuestion\b|`Task`|\bTask (tool|subagent|call)", "Cursor tool name"),
    (r"readonly: (true|false)|environment: \"|cloud_base_branch|run_in_background|file_attachments", "Cursor Agent field"),
    (r"claude-(opus|fable|sonnet|haiku)-\d|-fast\b|\bgemini\b|\bgrok-|\bgpt-\d", "Cursor model slug"),
    (r"\bBugbot\b|\bbugbot\b|\borigin pr\b|Project worker|/visualize|/orchestrate|create-skill|Automations?\b", "Cursor-only feature"),
    (r"\b[aA] Agent\b", "article before Agent"),
]
PRINCIPLES = sorted(f[:-3] for f in os.listdir("skills/droid-mode/principles") if f.endswith(".md"))
FORBIDDEN.append((r"\*\*(principle-)?(" + "|".join(PRINCIPLES) + r")\*\*", "principle named without a link to its file"))


def shipped_files():
    for top in SHIPPED:
        if os.path.isfile(top):
            yield top
            continue
        for root, dirs, files in os.walk(top):
            dirs[:] = [d for d in dirs if d != "node_modules"]
            for f in files:
                yield os.path.join(root, f)


def text(path):
    try:
        return open(path, encoding="utf-8").read()
    except UnicodeDecodeError:
        return None


problems = []

for path in shipped_files():
    if path.startswith(EXEMPT) or path == "README.md" or not path.endswith((".md", ".json", ".sh")):
        continue
    body = text(path)
    for n, line in enumerate(body.splitlines(), 1):
        for pattern, why in FORBIDDEN:
            if re.search(pattern, line):
                problems.append(f"{path}:{n}: {why}: {line.strip()[:120]}")

LINK = re.compile(r"\]\(([^)\s]+)\)")
for path in shipped_files():
    if not path.endswith(".md"):
        continue
    for n, line in enumerate(text(path).splitlines(), 1):
        for href in LINK.findall(line):
            target = re.sub(r"[#?].*", "", href)
            if not target or re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I) or target.startswith("$"):
                continue
            if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(path), target))):
                problems.append(f"{path}:{n}: broken link {href}")

for path in shipped_files():
    if not path.endswith((".md", ".json")):
        continue
    for n, line in enumerate(text(path).splitlines(), 1):
        for target in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([\w./-]+)", line):
            if not os.path.exists(target):
                problems.append(f"{path}:{n}: no such plugin file {target}")

for name in sorted(os.listdir("skills")):
    skill = f"skills/{name}/SKILL.md"
    if not os.path.isfile(skill):
        problems.append(f"skills/{name}: no SKILL.md")
        continue
    body = text(skill)
    fm = re.match(r"\A---\n(.*?)\n---\n", body, re.S)
    if not fm:
        problems.append(f"{skill}: no frontmatter")
        continue
    got = re.search(r"^name:\s*(.+)$", fm.group(1), re.M)
    if not got or got.group(1).strip().strip("'\"") != name:
        problems.append(f"{skill}: frontmatter name is not {name}")
    if not re.match(r"^[a-z0-9]+(-[a-z0-9]+)*$", name) or len(name) > 64:
        problems.append(f"{skill}: folder name is not lowercase-hyphenated, at most 64 characters")
    if not re.search(r"^description:", fm.group(1), re.M):
        problems.append(f"{skill}: no description")
    if name == "droid-mode" and len(body[fm.end():].encode()) > 13_800:
        problems.append(f"{skill}: over 13,800 bytes, about 4,900 tokens. Compaction keeps only a skill's first 5,000")
    if body.count("\n") > 500:
        problems.append(f"{skill}: over 500 lines")

def hook(event, intensity):
    env = {**os.environ, "CLAUDE_PLUGIN_OPTION_INTENSITY": intensity}
    return subprocess.run(["sh", "hooks/droid-core.sh", event], capture_output=True, text=True, env=env)


for event in ("SessionStart", "SubagentStart"):
    for intensity in ("full", "ultra"):
        run = hook(event, intensity)
        try:
            context = json.loads(run.stdout)["hookSpecificOutput"]["additionalContext"]
        except (json.JSONDecodeError, KeyError) as error:
            problems.append(f"hooks/droid-core.sh {event} {intensity}: bad output ({error}): {run.stdout[:80]!r}")
            continue
        expected = {
            "# droid core": True,
            "## Your report": event == "SubagentStart",
            "## Ultra": intensity == "ultra",
        }
        for heading, wanted in expected.items():
            if (heading in context) != wanted:
                problems.append(f"hooks/droid-core.sh {event} {intensity}: {heading!r} {'missing' if wanted else 'unexpected'}")
    if hook(event, "off").stdout:
        problems.append(f"hooks/droid-core.sh {event} off: printed context")
    if hook(event, "loud").returncode == 0:
        problems.append(f"hooks/droid-core.sh {event} with an unknown intensity: exited 0")

for event, path, heading in (
    ("SubagentStart", "skills/droid-mode/worker.md", "# Worker rules"),
    ("SessionStart", "skills/droid-mode/fork.md", "worker.md before anything else"),
):
    run = subprocess.run(["sh", "hooks/emit-context.sh", event, path], capture_output=True, text=True)
    try:
        output = json.loads(run.stdout)["hookSpecificOutput"]
    except (json.JSONDecodeError, KeyError) as error:
        problems.append(f"hooks/emit-context.sh {path}: bad output ({error}): {run.stdout[:80]!r}")
        continue
    if output["hookEventName"] != event or heading not in output["additionalContext"]:
        problems.append(f"hooks/emit-context.sh {path}: {heading!r} missing for {event}")
if subprocess.run(["sh", "hooks/emit-context.sh", "SessionStart", "no-such-file"], capture_output=True).returncode == 0:
    problems.append("hooks/emit-context.sh with a missing file: exited 0")

with tempfile.TemporaryDirectory() as data:

    def droid_mode(event, hook_input):
        env = {**os.environ, "CLAUDE_PLUGIN_DATA": data}
        return subprocess.run(["sh", "hooks/droid-mode.sh", event], input=hook_input, capture_output=True, text=True, env=env)

    typed = json.dumps({"session_id": "a-1", "prompt": '/droid-stack:droid-mode fix {"session_id":"b-2"}'})
    before = droid_mode("SubagentStart", '{"session_id":"a-1"}')
    on = droid_mode("UserPromptExpansion", typed)
    if before.returncode or before.stdout or on.returncode or on.stdout:
        problems.append("hooks/droid-mode.sh: printed or failed before droid-mode was typed, or while recording it")
    for session, wanted in (("a-1", True), ("b-2", False)):
        run = droid_mode("SubagentStart", json.dumps({"session_id": session, "agent_type": "Explore"}))
        if run.returncode or ("# Worker rules" in run.stdout) != wanted:
            problems.append(f"hooks/droid-mode.sh SubagentStart {session}: worker rules {'missing' if wanted else 'unexpected'}")
    for event, hook_input in (("UserPromptExpansion", "{}"), ("SubagentStart", '{"session_id":"../a-1"}'), ("Stop", typed)):
        if droid_mode(event, hook_input).returncode == 0:
            problems.append(f"hooks/droid-mode.sh {event} {hook_input[:24]}: exited 0")

for problem in problems:
    print(f"FAIL {problem}")

if subprocess.run(["claude", "plugin", "validate", "--strict", "."], capture_output=True, text=True).returncode != 0:
    print("FAIL claude plugin validate --strict . (run it for details)")
    problems.append("validate")

if problems:
    sys.exit(1)
print("ok")
