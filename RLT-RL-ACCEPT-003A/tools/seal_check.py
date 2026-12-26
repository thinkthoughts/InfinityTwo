#!/usr/bin/env python3
"""Correction 002: portable seal verification against the files git tracks at each folder's sealing commit.

usage: seal_check.py REPO FOLDER=REF [FOLDER=REF ...] [--skip-identity FOLDER]
Prints a JSON report; the last line is SEAL=SAME or SEAL=DIFFERENT.
--skip-identity exists only for negative control ST-7, which must alter a manifest copy.
"""
import hashlib, json, os, subprocess, sys
from pathlib import Path, PurePosixPath

args = sys.argv[1:]
skip = set()
while "--skip-identity" in args:
    i = args.index("--skip-identity"); skip.add(args[i + 1]); del args[i:i + 2]
REPO = Path(args[0]).resolve()
SPECS = [a.split("=", 1) for a in args[1:]]


def git(*a, binary=False):
    p = subprocess.run(["git", "-C", str(REPO), *a], capture_output=True)
    if p.returncode:
        raise RuntimeError(f"git {' '.join(a)}: {p.stderr.decode(errors='replace').strip()}")
    return p.stdout if binary else p.stdout.decode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def generated(rel):
    """The registered generated pattern: CPython bytecode caches."""
    parts = PurePosixPath(rel).parts
    return "__pycache__" in parts and rel.endswith(".pyc")


report, ok = {}, True
for folder, ref in SPECS:
    f = {"ref": ref, "problems": []}
    def bad(kind, what):
        f["problems"].append({"kind": kind, "path": what})
    try:
        full = git("rev-parse", "--verify", ref + "^{commit}").strip()
        tracked = {l[len(folder) + 1:] for l in git("ls-tree", "-r", "--name-only", full, "--", folder).splitlines() if l}
    except RuntimeError as e:
        f["problems"].append({"kind": "git", "path": str(e)}); report[folder] = f; ok = False; continue
    f["ref_commit"] = full
    mpath = REPO / folder / "SHA256SUMS"
    if not mpath.is_file():
        bad("manifest missing", f"{folder}/SHA256SUMS"); report[folder] = f; ok = False; continue
    mbytes = mpath.read_bytes()
    if "SHA256SUMS" not in tracked:
        bad("manifest not tracked at REF", f"{folder}/SHA256SUMS")
    elif folder not in skip and mbytes != git("cat-file", "blob", f"{full}:{folder}/SHA256SUMS", binary=True):
        bad("manifest differs from REF", f"{folder}/SHA256SUMS")
    entries = {}
    for n, line in enumerate(mbytes.decode("utf-8", errors="replace").splitlines(), 1):
        if not line.strip():
            continue
        h, _, p = line.partition("  ")
        rel = p[2:] if p.startswith("./") else p
        if len(h) != 64 or not rel or rel in entries:
            bad("malformed or repeated manifest line", f"line {n}"); continue
        entries[rel] = h
    verified, excluded = 0, []
    for rel, h in sorted(entries.items()):
        disk = REPO / folder / rel
        if rel in tracked:
            if not disk.is_file():
                bad("missing", rel); continue
            if sha(disk.read_bytes()) != h:
                bad("altered (checkout differs from manifest)", rel); continue
            if sha(git("cat-file", "blob", f"{full}:{folder}/{rel}", binary=True)) != h:
                bad("altered (REF blob differs from manifest)", rel); continue
            verified += 1
        elif generated(rel):
            excluded.append({"path": rel, "present": disk.is_file()})
        else:
            bad("untracked entry outside the registered generated pattern", rel)
    for rel in sorted(tracked - {"SHA256SUMS"} - set(entries)):
        bad("tracked at REF, absent from manifest", rel)
    present_generated = []
    for root, dirs, files in os.walk(REPO / folder):
        for name in files:
            rel = (Path(root) / name).relative_to(REPO / folder).as_posix()
            if rel in tracked:
                continue
            if generated(rel):
                present_generated.append(rel)
            else:
                bad("stray file (untracked, not generated)", rel)
    f.update({"manifest_entries": len(entries), "tracked_files": len(tracked - {"SHA256SUMS"}), "verified": verified,
              "excluded_generated": excluded, "generated_present_unread": sorted(present_generated)})
    f["result"] = "SAME" if not f["problems"] else "DIFFERENT"
    ok &= not f["problems"]
    report[folder] = f
print(json.dumps(report, indent=1))
print("SEAL=" + ("SAME" if ok else "DIFFERENT"))
