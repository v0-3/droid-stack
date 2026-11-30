#!/usr/bin/env python3
"""Static checks for the merged skillset. Exit 1 on any failure. Stdlib only.

  - every skills/<name>/SKILL.md has frontmatter with name == folder and a description
  - every relative markdown link in skills/, agents/, docs/ and the root docs resolves
  - every "the **name** skill" and `../name/SKILL.md` reference resolves to a skill here
  - no file names a skill or setup command that the merged set does not ship
"""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
names = {d.name for d in SKILLS.iterdir() if (d / "SKILL.md").exists()}
fails = []
BUILTIN = {"create-skill"}  # ships with Cursor, not with this plugin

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
    r"/setup-pstack\b(?! and)": "use /setup-team-stack",
    r"setup-matt-pocock-skills`?(?! left| and|\.)": "use /setup-team-stack",
    r"`cursor-team-kit` plugin \(|from the `cursor-team-kit` plugin|from `cursor-team-kit`": "deslop, control-ui, control-cli are bundled",
    r"/implement\b|implement-spec": "implementation is /poteto-mode",
    r"/pstack:|\bpstack:(poteto-agent|comment-sicko)": "the plugin prefix is team-stack:",
    r"docs/guide/": "the pstack guide is not vendored",
}
ALLOW_GONE = {"skills/setup-team-stack/SKILL.md", "skills/setup-team-stack/references/install.md",
              "skills/setup-team-stack/references/project-files.md", "skills/poteto-help/SKILL.md"}
docs = [p for d in ("skills", "agents", "docs") for p in (ROOT / d).rglob("*.md")]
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
    if rel.startswith(("skills/", "agents/", "docs/")) and rel not in ALLOW_GONE:
        for pat, fix in GONE.items():
            if re.search(pat, text):
                fails.append(f"{rel}: matches /{pat}/ ({fix})")

for f in fails:
    print("FAIL", f)
print(f"checked {len(names)} skills and {len(docs)} markdown files: {'OK' if not fails else str(len(fails)) + ' failures'}")
sys.exit(1 if fails else 0)
