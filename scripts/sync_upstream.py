#!/usr/bin/env python3
"""Rebuild the vendored part of team-stack from the pinned upstream commits.

    python3 scripts/sync_upstream.py                 clone the pinned commits, rebuild, check
    python3 scripts/sync_upstream.py --cursor-plugins DIR --mattpocock DIR
                                                     use local checkouts instead of cloning
    python3 scripts/sync_upstream.py --record        after reviewing an "UPSTREAM CHANGED" line,
                                                     record the new upstream hash for adapted files
    python3 scripts/sync_upstream.py --make-patch NAME FILE [FILE ...]
                                                     write patches/NAME.diff from your edits to copied files,
                                                     then stop. Run a plain sync afterwards to confirm it applies

To upgrade: change a "sha" in upstream.lock.json, run this script, fix any patch that no
longer applies, review each UPSTREAM CHANGED line, then run again with --record.

What it does, in order:
  1. Deletes every file the last run wrote (vendored.manifest.json). Local files are never listed there.
  2. Copies the paths in upstream.lock.json "copy" from the pinned commits.
  3. Applies patches/*.diff with `git apply`. A patch whose context moved upstream fails loudly.
  4. Reports adapted local files whose upstream source changed since they were adapted.
  5. Runs scripts/check.py.
Stdlib only. Safe to re-run.
"""
import argparse, difflib, hashlib, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCK = ROOT / "upstream.lock.json"
MANIFEST = ROOT / "vendored.manifest.json"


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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cursor-plugins", help="local checkout of github.com/cursor/plugins")
    ap.add_argument("--mattpocock", help="local checkout of github.com/mattpocock/skills")
    ap.add_argument("--record", action="store_true", help="record current upstream hashes for adapted files")
    ap.add_argument("--make-patch", nargs="+", metavar=("NAME", "FILE"), help="write patches/NAME.diff for edited copied files")
    args = ap.parse_args()

    lock = json.loads(LOCK.read_text())
    local_checkouts = {"https://github.com/cursor/plugins": args.cursor_plugins,
                       "https://github.com/mattpocock/skills": args.mattpocock}
    cache = Path(tempfile.gettempdir()) / "team-stack-upstream"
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
        name, files = args.make_patch[0], args.make_patch[1:]
        out = []
        for rel in files:
            rel = Path(rel).as_posix()
            before = []
            for rule in lock["copy"]:
                a, to = src[rule["source"]] / rule["from"], rule["to"]
                cand = a if rel == to else a / Path(rel).relative_to(to) if rel.startswith(to + "/") else None
                if cand and cand.is_file():
                    before = cand.read_text().splitlines(keepends=True)
            after = (ROOT / rel).read_text().splitlines(keepends=True)
            fromfile = f"a/{rel}" if before else "/dev/null"
            out += difflib.unified_diff(before, after, fromfile, f"b/{rel}")
        (ROOT / "patches" / f"{name}.diff").write_text("".join(out))
        print(f"wrote patches/{name}.diff for {len(files)} files")
        return

    # 1. Remove what the last run wrote.
    if MANIFEST.exists():
        for rel in json.loads(MANIFEST.read_text()):
            (ROOT / rel).unlink(missing_ok=True)

    # 2. Copy.
    local = {Path(p) for p in lock["local"]}
    written = []

    def copy_file(a, rel):
        if any(rel == l or l in rel.parents for l in local):
            return
        dest = ROOT / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(a, dest)
        written.append(rel.as_posix())

    for rule in lock["copy"]:
        a, to = src[rule["source"]] / rule["from"], Path(rule["to"])
        if not a.exists():
            sys.exit(f"upstream path is gone: {rule['source']}:{rule['from']}")
        if a.is_file():
            copy_file(a, to)
            continue
        for f in sorted(p for p in a.rglob("*") if p.is_file()):
            sub = f.relative_to(a)
            if sub.parts[0] in rule.get("exclude", []) or f.name == ".DS_Store":
                continue
            copy_file(f, to / sub)

    # 3. Patch.
    for patch in sorted((ROOT / "patches").glob("*.diff")):
        r = subprocess.run(["git", "apply", "--whitespace=nowarn", str(patch)], cwd=ROOT, capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit(f"PATCH FAILED {patch.name}: upstream changed the text it edits.\n{r.stderr}")
        written += re.findall(r"^\+\+\+ b/(\S+)", patch.read_text(), flags=re.M)
    for rel in sorted(set(written)):
        if not (ROOT / rel).exists():
            written.remove(rel)
    MANIFEST.write_text(json.dumps(sorted(set(written)), indent=0) + "\n")

    # 4. Drift on adapted files.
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

    print(f"vendored {len(set(written))} files, {len(list((ROOT / 'patches').glob('*.diff')))} patches applied, {drift} adapted files to review")
    sys.exit(subprocess.run([sys.executable, str(ROOT / "scripts" / "check.py")]).returncode)


if __name__ == "__main__":
    main()
