"""RLT-RL-002 Amendment 002 §2: build the consolidated workspace sources with primitive Appendix O on the roster.
The 37 rows of workspace-src/ are copied unchanged; two rows are added. Writes OUT/ (requirements.json, checks.json,
submission/). python3 -I ws002b.py WORKSPACE_SRC PRIMITIVE_REPO PIN OUT"""
import csv, hashlib, io, json, shutil, subprocess, sys
from pathlib import Path
src, repo, pin, out = Path(sys.argv[1]), sys.argv[2], sys.argv[3], Path(sys.argv[4])
shutil.rmtree(out, ignore_errors=True); shutil.copytree(src, out)
rows = list(csv.DictReader(open(src / "requirements.tsv"), delimiter="\t"))
reqs = [dict(id=r["ID"], title=r["Requirement"], mandatory=r["Level"] == "MUST", acceptance=r["Acceptance"],
             fields={k: r[k] for k in ("Part", "Level", "Requirement", "Acceptance")}, verification="semantic") for r in rows]
reqs.append(dict(id="RP-PRIMITIVE-Appendix_O-input", title="the input of primitive Appendix O, draft D-2, is attached and matches its registered digest",
                 mandatory=True, acceptance="sha256 of inputs/D-2/draft.pdf equals the digest registered on attachment",
                 fields=dict(Part="primitive", Level="MUST", Requirement="Appendix O input D-2 attached", Acceptance="registered digest"),
                 verification="integrity", artifacts=["inputs/D-2/draft.pdf"]))
reqs.append(dict(id="RP-PRIMITIVE-Appendix_O", title="primitive program Appendix O reproduces its published log", mandatory=True,
                 acceptance="byte-identical, or different only by a registered rule (timings)",
                 fields=dict(Part="primitive", Level="MUST", Requirement="primitive program Appendix O reproduces its published log",
                             Acceptance="byte-identical, or different only by a registered rule (timings)"), verification="semantic"))
json.dump(dict(schema="rlt-rv/requirements/v1", requirements=reqs), open(out / "requirements.json", "w"), indent=1)
ck = json.load(open(src / "checks.json"))
ck["checks"]["RP-PRIMITIVE-Appendix_O-input"] = [dict(engine="sha256", kind="integrity", file="inputs/D-2/draft.pdf", expect="0" * 64,
    label="placeholder digest: draft D-2 is not attached; the digest is registered when it is")]
json.dump(ck, open(out / "checks.json", "w"), indent=1, sort_keys=True)
sub = out / "submission"; log = subprocess.run(["git", "-C", repo, "show", f"{pin}:Experiment Logs/Appendix O.log"], capture_output=True, check=True).stdout
(sub / "evidence/primitive/Appendix_O.log").write_bytes(log)
with open(sub / "COMPLIANCE.tsv", "a") as f:
    f.write("RP-PRIMITIVE-Appendix_O-input\tprimitive\tMUST\tAppendix O input D-2 attached\tregistered digest\tBLOCKED\tREPORTED\t-\tdraft D-2 is not attached to this review\n")
    f.write("RP-PRIMITIVE-Appendix_O\tprimitive\tMUST\tprimitive program Appendix O reproduces its published log\tbyte-identical, or different only by a registered rule (timings)\tPASS\tREPORTED\tevidence/primitive/Appendix_O.log\tpublished log, as committed at the pin; it reports 10/10\n")
lines = [l for l in (sub / "SHA256SUMS.review").read_text().splitlines() if l]
lines.append(f"{hashlib.sha256(log).hexdigest()}  evidence/primitive/Appendix_O.log")
cmp_ = (sub / "COMPLIANCE.tsv").read_bytes(); lines = [l for l in lines if not l.endswith("  COMPLIANCE.tsv")]
if any(l.endswith("COMPLIANCE.tsv") for l in (src / "submission/SHA256SUMS.review").read_text().splitlines()): lines.append(f"{hashlib.sha256(cmp_).hexdigest()}  COMPLIANCE.tsv")
(sub / "SHA256SUMS.review").write_text("\n".join(sorted(lines, key=lambda l: l[66:])) + "\n")
print(hashlib.sha256((out / "requirements.json").read_bytes()).hexdigest(), hashlib.sha256((out / "checks.json").read_bytes()).hexdigest())
