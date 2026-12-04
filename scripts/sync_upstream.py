#!/usr/bin/env python3
"""Rebuild the vendored part of droid-stack from the pinned upstream commits.

    python3 scripts/sync_upstream.py                 clone the pinned commits, rebuild, check
    python3 scripts/sync_upstream.py --cursor-plugins DIR --mattpocock DIR --agent-skills DIR
                                                     use local checkouts instead of cloning
    python3 scripts/sync_upstream.py --record        after reviewing an "UPSTREAM CHANGED" line,
                                                     record the new upstream hash for adapted files
    python3 scripts/sync_upstream.py --make-patch FILE [FILE ...]
                                                     save your edits to copied files as patches/FILE.diff,
                                                     then stop. Run a plain sync afterwards to confirm they apply

To upgrade: change a "sha" in upstream.lock.json, run this script, redo each edit it names under
PATCH FAILED and save it with --make-patch, review each UPSTREAM CHANGED line, then run again
with --record.

What it does, in order:
  1. Deletes every file the last run wrote (vendored.manifest.json). Local files are never deleted.
  2. Copies the paths in upstream.lock.json "copy" from the pinned commits.
  3. Rewrites Cursor names to Claude Code names in every markdown file copied from pstack
     (scripts/claude_code_names.py).
  4. Applies patches/**/*.diff with `git apply`, one diff per changed file. A diff whose context
     moved upstream is reported by file and the rest still apply.
  5. Reports adapted local files whose upstream source changed since they were adapted.
  6. Runs scripts/check.py.
Stdlib only. Safe to re-run.
"""
import argparse, difflib, hashlib, json, shutil, subprocess, sys, tempfile
from pathlib import Path

from claude_code_names import rewrite

ROOT = Path(__file__).resolve().parent.parent
LOCK = ROOT / "upstream.lock.json"
MANIFEST = ROOT / "vendored.manifest.json"
PATCHES = ROOT / "patches"


def sha256(paths):
    h = hashlib.sha256()
    for p in paths:
        h.update(Path(p).read_bytes())
    return h.hexdigest()


def run(*cmd, cwd=None):
    subprocess.run(cmd, cwd=cwd, check=True)


def checkout(repo, sha, cache):
    dest = cache / hashlib.sha1(repo.encode()).hexdigest()[:12]
    if not dest.exists():
        run("git", "clone", "--quiet", "--filter=blob:none", "--no-checkout", repo, str(dest))
    run("git", "fetch", "--quiet", "origin", sha, cwd=dest)
    run("git", "checkout", "--quiet", sha, cwd=dest)
    return dest


def skill_names():
    return {d.name for d in (ROOT / "skills").iterdir() if (d / "SKILL.md").exists()}


def renamed(source, rel):
    return source == "pstack" and rel.endswith(".md")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cursor-plugins", help="local checkout of github.com/cursor/plugins")
    ap.add_argument("--mattpocock", help="local checkout of github.com/mattpocock/skills")
    ap.add_argument("--agent-skills", help="local checkout of github.com/addyosmani/agent-skills")
    ap.add_argument("--record", action="store_true", help="record current upstream hashes for adapted files")
    ap.add_argument("--make-patch", nargs="+", metavar="FILE", help="save edits to copied files under patches/")
    args = ap.parse_args()

    lock = json.loads(LOCK.read_text())
    local = {Path(p) for p in lock["local"]}
    is_local = lambda rel: any(Path(rel) == l or l in Path(rel).parents for l in local)
    local_checkouts = {"https://github.com/cursor/plugins": args.cursor_plugins,
                       "https://github.com/mattpocock/skills": args.mattpocock,
                       "https://github.com/addyosmani/agent-skills": args.agent_skills}
    cache = Path(tempfile.gettempdir()) / "droid-stack-upstream"
    cache.mkdir(exist_ok=True)
    src = {}
    for name, s in lock["sources"].items():
        given = local_checkouts.get(s["repo"])
        if given:
            base = Path(given).resolve()
            head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=base, capture_output=True, text=True).stdout.strip()
            if head != s["sha"]:
                sys.exit(f"{base} is at {head[:12]}, but upstream.lock.json pins {name} to {s['sha'][:12]}")
        else:
            base = checkout(s["repo"], s["sha"], cache)
        src[name] = base / s["root"]

    if args.make_patch:
        names = skill_names()
        for rel in args.make_patch:
            rel = Path(rel).as_posix()
            found = None
            for rule in lock["copy"]:
                a, to = src[rule["source"]] / rule["from"], rule["to"]
                cand = a if rel == to else a / Path(rel).relative_to(to) if rel.startswith(to + "/") else None
                if cand and cand.is_file():
                    found = (rule["source"], cand)
            if not found or is_local(rel):
                sys.exit(f"{rel} is not copied from upstream. A file of your own goes under \"local\" in upstream.lock.json.")
            before = found[1].read_text()
            if renamed(found[0], rel):
                before = rewrite(rel, before, names)
            after = (ROOT / rel).read_text()
            out = PATCHES / f"{rel}.diff"
            if before == after:
                out.unlink(missing_ok=True)
                print(f"{rel}: same as upstream, no patch")
                continue
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text("".join(difflib.unified_diff(
                before.splitlines(keepends=True), after.splitlines(keepends=True), f"a/{rel}", f"b/{rel}")))
            print(f"wrote {out.relative_to(ROOT)}")
        return

    # 1. Remove what the last run wrote.
    if MANIFEST.exists():
        for rel in json.loads(MANIFEST.read_text()):
            if not is_local(rel):
                (ROOT / rel).unlink(missing_ok=True)

    # 2. Copy.
    written, to_rename = [], []
    for rule in lock["copy"]:
        a, to = src[rule["source"]] / rule["from"], Path(rule["to"])
        if not a.exists():
            sys.exit(f"upstream path is gone: {rule['source']}:{rule['from']}")
        files = [(a, to)] if a.is_file() else [
            (f, to / f.relative_to(a)) for f in sorted(p for p in a.rglob("*") if p.is_file())
            if f.relative_to(a).parts[0] not in rule.get("exclude", []) and f.name != ".DS_Store"]
        for f, rel in files:
            if is_local(rel):
                continue
            dest = ROOT / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dest)
            written.append(rel.as_posix())
            if renamed(rule["source"], rel.as_posix()):
                to_rename.append(rel.as_posix())

    # 3. Claude Code names.
    names, renamed_in = skill_names(), 0
    for rel in to_rename:
        p = ROOT / rel
        before = p.read_text()
        after = rewrite(rel, before, names)
        if after != before:
            p.write_text(after)
            renamed_in += 1

    # 4. Patch.
    patches = sorted(PATCHES.rglob("*.diff"))
    failed = []
    for patch in patches:
        r = subprocess.run(["git", "apply", "--whitespace=nowarn", str(patch)], cwd=ROOT, capture_output=True, text=True)
        if r.returncode != 0:
            failed.append(patch.relative_to(PATCHES).as_posix()[:-len(".diff")])
    MANIFEST.write_text(json.dumps(sorted(set(written)), indent=0) + "\n")
    for top in ("skills", "agents", "docs", "licenses", "patches"):  # a dropped skill leaves empty folders behind
        if (ROOT / top).is_dir():
            for d in sorted((p for p in (ROOT / top).rglob("*") if p.is_dir()), reverse=True):
                if not any(d.iterdir()):
                    d.rmdir()
            if not any((ROOT / top).iterdir()):
                (ROOT / top).rmdir()

    # 5. Drift on adapted files.
    drift = 0
    for item in lock["adapted"]:
        now = sha256(src[item["source"]] / f for f in item["from"])
        if args.record:
            item["sha256"] = now
        elif item.get("sha256") != now:
            drift += 1
            print(f"UPSTREAM CHANGED {item['path']}  <- {item['source']}: {', '.join(item['from'])}")
    if args.record:
        LOCK.write_text(json.dumps(lock, indent=2) + "\n")

    print(f"vendored {len(set(written))} files, Claude Code names written into {renamed_in}, "
          f"{len(patches) - len(failed)} of {len(patches)} patches applied, {drift} adapted files to review")
    for rel in failed:
        print(f"PATCH FAILED {rel}: upstream changed the text this patch edits. "
              f"The file is the plain upstream copy. Redo the edit, then run --make-patch {rel}")
    code = subprocess.run([sys.executable, str(ROOT / "scripts" / "check.py")]).returncode
    sys.exit(1 if failed else code)


if __name__ == "__main__":
    main()
