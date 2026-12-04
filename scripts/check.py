#!/usr/bin/env python3
"""Static checks for the merged skillset. Exit 1 on any failure. Stdlib only.

  - every skills/<name>/SKILL.md has frontmatter with name == folder and a description
  - every relative markdown link in skills/, agents/ and the root docs resolves
  - every "the **name** skill" and `../name/SKILL.md` reference resolves to a skill here
  - no file names a skill or setup command that the merged set does not ship
  - no file under skills/ or agents/ still uses a Cursor name (scripts/claude_code_names.py LEFTOVER)
  - no file under skills/ or agents/ still uses pstack's poteto names (scripts/claude_code_names.py RENAMES)
  - every link to the upstream repository names the commit pinned in upstream.lock.json
  - every skill command in skills/droid-help/ carries the plugin prefix
  - .claude-plugin/plugin.json sets the only version, as MAJOR.MINOR.PATCH, and raises it above
    origin/main's whenever skills/, agents/ or .claude-plugin/ changed, because installs update
    only when the version changes
"""
import json, re, subprocess, sys
from pathlib import Path

from claude_code_names import HELP, LEFTOVER, PLUGIN, PSTACK, RENAMES, typed_command

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
names = {d.name for d in SKILLS.iterdir() if (d / "SKILL.md").exists()}
fails = []
BUILTIN = set()  # skills the harness ships, which a file here may name

for n in sorted(names):
    text = (SKILLS / n / "SKILL.md").read_text()
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    if not m:
        fails.append(f"skills/{n}/SKILL.md: no frontmatter")
        continue
    fm = m.group(1)
    name = re.search(r"^name:\s*[\"']?([^\"'\n]+?)[\"']?\s*$", fm, re.M)
    if not name or name.group(1) != n:
        fails.append(f"skills/{n}/SKILL.md: name is {name.group(1) if name else None!r}, folder is {n!r}")
    if not re.search(r"^description:\s*\S", fm, re.M):
        fails.append(f"skills/{n}/SKILL.md: no description")

GONE = {
    r"/setup-pstack\b(?! and)": "use /setup-droid-stack",
    r"setup-matt-pocock-skills`?(?! left| and|\.)": "use /setup-droid-stack",
    r"`cursor-team-kit` plugin \(|from the `cursor-team-kit` plugin|from `cursor-team-kit`": "deslop, control-ui, control-cli are bundled",
    r"/implement\b|implement-spec": "implementation is /droid-mode",
    r"/pstack:|\bpstack:(droid-agent|comment-sicko)": "the plugin prefix is droid-stack:",
    r"\]\((?:\.\./)+docs/guide/": "the pstack guide is not vendored",
    r"\b(make-bot-ui|ketchup-video|automate-me)\b|/statechart\b|formal-verification-skill": "this skill was dropped from the set",
    r"Custom Mode|/add-plugin": "Cursor-only wording, and this set targets Claude Code",
    r"\bcreate-skill\b": "Cursor built-in, absent in Claude Code",
    re.escape(PSTACK["repo"].split("//")[1]) + rf"/(?:blob|tree)/(?!{PSTACK['sha']}/)": "link the commit pinned in upstream.lock.json",
}
ALLOW_GONE = {"skills/setup-droid-stack/SKILL.md", "skills/setup-droid-stack/references/install.md",
              "skills/setup-droid-stack/references/project-files.md"}
docs = [p for d in ("skills", "agents") for p in (ROOT / d).rglob("*.md")]
docs += [p for p in ROOT.glob("*.md")]
for p in docs:
    rel = p.relative_to(ROOT).as_posix()
    if "/scripts/test/" in rel or "/references/feature-map-example/" in rel or "/evals/" in rel:
        continue
    text = p.read_text(errors="replace")
    prose = re.sub(r"```.*?```", "", text, flags=re.S)
    for href in re.findall(r"\]\(([^)\s]+)\)", prose):
        target = href.split("#")[0].split("?")[0]
        if not target or re.match(r"[a-z][a-z0-9+.-]*:", target, re.I) or target.startswith("<"):
            continue
        if not (p.parent / target).exists():
            fails.append(f"{rel}: broken link {href}")
    if rel.startswith("skills/"):
        for ref in re.findall(r"the \*\*([a-z0-9-]+)\*\* (?:principle )?skill", prose):
            if ref not in names and f"principle-{ref}" not in names and ref not in BUILTIN:
                fails.append(f"{rel}: names skill **{ref}**, which is not here")
        for ref in re.findall(r"\.\./([a-z0-9-]+)/SKILL\.md", prose):
            if ref not in names:
                fails.append(f"{rel}: points at ../{ref}/SKILL.md, which is not here")
    if rel.startswith(("skills/", "agents/")) and rel not in ALLOW_GONE:
        for pat, fix in GONE.items():
            if re.search(pat, text):
                fails.append(f"{rel}: matches /{pat}/ ({fix})")
    if rel.startswith(HELP):
        for cmd in sorted(set(typed_command(names).findall(text))):
            fails.append(f"{rel}: `/{cmd}` is a command the user types. Write `/{PLUGIN}:{cmd}`")

# Cursor names. pstack is written for Cursor, and nothing here maps its names at run time, so
# none may survive the sync.
leftover = re.compile("|".join(f"(?:{p})" for p in LEFTOVER), re.M)
old_name = re.compile("|".join(p for p, _ in RENAMES))
ALLOW_OLD_NAME = {"skills/setup-droid-stack/scripts/doctor.sh",  # these look for pstack installed beside this set
                  "skills/setup-droid-stack/references/install.md"}
scanned = 0
for p in sorted(q for d in ("skills", "agents") for q in (ROOT / d).rglob("*") if q.is_file()):
    rel = p.relative_to(ROOT).as_posix()
    if p.suffix not in (".md", ".sh", ".py", ".ts", ".js", ".json", ".txt", ".yaml", ".yml", ""):
        continue
    try:
        lines = p.read_text().splitlines()
    except UnicodeDecodeError:
        continue
    scanned += 1
    for i, line in enumerate(lines, 1):
        m = leftover.search(line)
        if m:
            fails.append(f"{rel}:{i}: Cursor name {m.group(0)!r}. Add a rule to scripts/claude_code_names.py or patch the file")
        m = rel not in ALLOW_OLD_NAME and old_name.search(line)
        if m:
            fails.append(f"{rel}:{i}: pstack name {m.group(0)!r}. This set says droid. Add a rule to RENAMES in scripts/claude_code_names.py or patch the file")

SEMVER = re.compile(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)")
version = json.loads((ROOT / ".claude-plugin/plugin.json").read_text()).get("version")
if not isinstance(version, str) or not SEMVER.fullmatch(version):
    fails.append(f".claude-plugin/plugin.json: version is {version!r}. Write it as MAJOR.MINOR.PATCH")
for entry in json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())["plugins"]:
    if "version" in entry:
        fails.append(f".claude-plugin/marketplace.json: {entry['name']} sets a version. Set it only in plugin.json")

RELEASED = "origin/main"
SHIPPED = ["skills", "agents", ".claude-plugin"]
git = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)
if git("rev-parse", "--verify", "--quiet", RELEASED).returncode != 0:
    print(f"note: no {RELEASED} ref, so the version was not compared with the last release")
else:
    diff = git("diff", "--quiet", RELEASED, "--", *SHIPPED)
    if diff.returncode not in (0, 1):
        fails.append(f"git diff against {RELEASED} failed: {diff.stderr.strip()}")
    untracked = git("ls-files", "--others", "--exclude-standard", "--", *SHIPPED).stdout.strip()
    released = git("show", f"{RELEASED}:.claude-plugin/plugin.json")
    old = json.loads(released.stdout).get("version") if released.returncode == 0 else None
    if (diff.returncode == 1 or untracked) and old and SEMVER.fullmatch(old) and SEMVER.fullmatch(version or ""):
        if tuple(map(int, version.split("."))) <= tuple(map(int, old.split("."))):
            fails.append(f".claude-plugin/plugin.json: {', '.join(SHIPPED)} changed since {RELEASED}, but version {version} "
                         f"is not above the released {old}. Raise it, or installs never get the change")

for f in fails:
    print("FAIL", f)
print(f"checked {len(names)} skills, {len(docs)} markdown files, and {scanned} files for Cursor names: {'OK' if not fails else str(len(fails)) + ' failures'}")
sys.exit(1 if fails else 0)
