#!/usr/bin/env python3
"""Static checks for the droid-stack plugin. Run from anywhere: python3 scripts/check.py"""
import os
import re
import subprocess
import sys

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
    if path.startswith(EXEMPT) or not path.endswith((".md", ".json", ".sh")):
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
    if body.count("\n") > 500:
        problems.append(f"{skill}: over 500 lines")

for problem in problems:
    print(f"FAIL {problem}")

if subprocess.run(["claude", "plugin", "validate", "--strict", "."], capture_output=True, text=True).returncode != 0:
    print("FAIL claude plugin validate --strict . (run it for details)")
    problems.append("validate")

if problems:
    sys.exit(1)
print("ok")
