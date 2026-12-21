"""S02. Look for the author's comment, verbatim, in every commit after BASE: files, paths and messages.

    python3 -I quotation.py REPO BASE           exit 0: absent
    python3 -I quotation.py --make < comment    writes the shingle digests (the comment itself is never stored)

The comment is represented by SHA-256 digests of each run of five words, lower case, punctuation ignored."""
import hashlib, re, subprocess, sys
from pathlib import Path
F = Path(__file__).resolve().parents[1] / "quotation-shingles.txt"; N = 5
def shingles(t):
    w = re.findall(r"[a-z0-9]+", t.lower()); return {hashlib.sha256(" ".join(w[i:i + N]).encode()).hexdigest()[:24]: i for i in range(len(w) - N + 1)}
def main():
    if sys.argv[1] == "--make": F.write_text("\n".join(sorted(shingles(sys.stdin.read()))) + "\n"); return 0
    git = lambda *a: subprocess.run(["git", "-C", sys.argv[1], *a], capture_output=True, check=True).stdout
    bad = set(F.read_text().split()); hits = []; commits = git("rev-list", f"{sys.argv[2]}..HEAD").decode().split(); seen = set()
    assert bad and commits
    for c in commits:
        if bad & shingles(git("log", "-1", "--format=%B%an%ae", c).decode()).keys(): hits.append(f"{c} message")
        for l in git("ls-tree", "-r", c).decode().splitlines():
            blob, path = l.split()[2], l.split("\t")[1]
            if blob in seen: continue
            seen.add(blob); b = git("cat-file", "blob", blob)
            if b[:2] == b"\x1f\x8b": import gzip; b = gzip.decompress(b)
            if bad & shingles(b.decode(errors="ignore")).keys(): hits.append(f"{c} {path}")
    print(f"{len(commits)} commits, {len(seen)} files, {len(bad)} digests; found in: {hits or 'none'}"); return bool(hits)
sys.exit(main())
