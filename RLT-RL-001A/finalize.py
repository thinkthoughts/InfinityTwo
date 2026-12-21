"""Decide, seal, archive, verify; only then report (AH-4).

    python3 -I finalize.py OUT_DIR REPOSITORY

PASS needs every registered stage exactly once, in order, with status PASS; a manifest of every evidence file that checks out; and
an archive that, read back, holds exactly the sealed files with the sealed bytes. The verdict is written outside the archive, to
OUT_DIR.receipt.txt, because the archive cannot vouch for itself. Exit 0 PASS, 3 INCOMPLETE, 1 FAIL."""
import hashlib, os, platform, subprocess, sys, tarfile
from pathlib import Path

STAGES = ["S01-SOURCE", "S02-BASELINE", "S03-PATCH-SCOPE", "S04-CANDIDATE", "S05-FAULT-CLASSES", "S06-PROBES", "S07-CONTROLS", "S08-TESTS", "S09-TESTS-REJECT", "S10-COMPARATORS",
          "S11-LEAN-TOOLCHAIN", "S12-LEAN", "S13-REPLAY", "S14-HARDENING"]
BAD, OPEN = {"FAIL", "ERROR"}, {"TIMEOUT", "UNSUPPORTED", "NOT_RUN"}
SOURCES = ("upstream", "patched", "rlt-rv", "lean-4.37.0-rc1-linux")           # pinned inputs that anyone can fetch again; not evidence
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()


def judge_stages(text):
    rows = [l.split("\t") for l in text.splitlines()]; problems = []
    if any(len(r) != 3 for r in rows): return "FAIL", ["malformed stage row"]
    if [r[0] for r in rows] != STAGES: problems.append(f"stages recorded: {[r[0] for r in rows]}; registered: {STAGES}")
    st = [r[1] for r in rows]; problems += [f"unknown status {s}" for s in st if s not in BAD | OPEN | {"PASS"}]
    if problems or BAD & set(st): return "FAIL", problems + [f"{r[0]} {r[1]}" for r in rows if r[1] in BAD]
    return ("INCOMPLETE", [f"{r[0]} {r[1]}" for r in rows if r[1] in OPEN]) if OPEN & set(st) else ("PASS", [])


def evidence_files(out):
    files = []
    for top, dirs, names in os.walk(out):
        t = Path(top)
        if t == out: dirs[:] = [d for d in dirs if d not in SOURCES]
        for n in dirs + names:
            p = t / n
            if p.is_symlink() or not (p.is_dir() or p.is_file()): raise OSError(f"{p.relative_to(out)} is not a regular file")
        files += [str((t / n).relative_to(out)) for n in names]
    return sorted(f for f in files if f != "SHA256SUMS")


def seal(out):
    files = evidence_files(out); m = {f: sha(out / f) for f in files}
    (out / "SHA256SUMS").write_text("".join(f"{d}  {f}\n" for f, d in m.items()))
    back = dict(reversed(l.split("  ", 1)) for l in (out / "SHA256SUMS").read_text().splitlines())
    if back != m or evidence_files(out) != files or any(sha(out / f) != d for f, d in back.items()): raise OSError("the manifest does not check out")
    return {**m, "SHA256SUMS": sha(out / "SHA256SUMS")}


def archive(out, m):
    final = Path(f"{out}.tar.gz"); part = Path(f"{out}.part.tar.gz")
    if os.path.lexists(final) or os.path.lexists(part): raise OSError(f"{final.name} or {part.name} already exists")
    p = subprocess.run(["tar", "-czf", str(part), "--no-recursion", "-C", str(out), "--null", "-T", "-"], input="\0".join(m).encode() + b"\0", capture_output=True)
    try:
        if p.returncode: raise OSError(f"tar exit {p.returncode}: {p.stderr.decode(errors='replace')[-200:]}")
        got = {}
        with tarfile.open(part, "r:gz") as t:
            for e in t:
                if not e.isreg() or e.name in got: raise OSError(f"archive member {e.name} is repeated or not a regular file")
                got[e.name] = hashlib.sha256(t.extractfile(e).read()).hexdigest()
        if got != m: raise OSError(f"the archive differs from the manifest: {sorted(set(got.items()) ^ set(m.items()))[:3]}")
        d = sha(part); os.rename(part, final)
        if sha(final) != d: raise OSError("the archive changed when renamed")
        return final, d
    except BaseException:
        if part.is_file(): part.unlink()
        raise


def main():
    out, root = Path(sys.argv[1]).resolve(), sys.argv[2]; info = []
    try:
        verdict, why = judge_stages((out / "stages.tsv").read_text()); info += why
        commit = subprocess.run(["git", "-C", root, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        (out / "result.txt").write_text(f"stages {verdict}\ncommit {commit}\nhost {platform.platform()}\npython {platform.python_version()}\nThe final verdict is in the receipt beside the archive, written after the archive is verified.\n")
        m = seal(out); final, d = archive(out, m); info += [f"commit {commit}", f"sealed files {len(m) - 1}", f"manifest sha256 {m['SHA256SUMS']}", f"archive {final.name}", f"archive sha256 {d}", "seal VERIFIED", "archive VERIFIED"]
    except (OSError, ValueError, tarfile.TarError, EOFError) as e:                 # zlib errors surface as tarfile.ReadError or OSError
        verdict = "FAIL"; info.append(f"seal or archive FAILED: {type(e).__name__}: {e}")
    except Exception as e: verdict = "FAIL"; info.append(f"finalization FAILED: {type(e).__name__}: {e}")
    try: Path(f"{out}.receipt.txt").write_text("\n".join([f"RL_ACCEPTANCE={verdict}", *info]) + "\n")
    except OSError as e: verdict = "FAIL"; info.append(f"receipt FAILED: {e}")
    print("\n".join(info)); print(f"RL_ACCEPTANCE={verdict}"); return {"PASS": 0, "INCOMPLETE": 3}.get(verdict, 1)


if __name__ == "__main__":
    sys.exit(main())
