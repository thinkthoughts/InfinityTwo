"""N-8: the regression tests must fail on the upstream Scripts, and for the registered reasons (AH-5).

    python3 -I reject.py TESTS_FILE UPSTREAM_SCRIPTS"""
import os, re, subprocess, sys
from pathlib import Path
WANT = {"test_negative_stage_is_refused", "test_wave_stages_of_unequal_length_are_refused", "test_advection_counts_of_unequal_length_are_refused",
        "test_every_name_of_an_import_statement_is_read", "test_appendix_e_recounts_the_path_weights", "test_an_edit_that_changes_nothing_is_not_a_detected_fault"}
tests = Path(sys.argv[1]).resolve()                                             # unittest imports a file only from a directory above it
p = subprocess.run([sys.executable, "-m", "unittest", f"{tests.parent.name}/{tests.name}"], cwd=tests.parents[1], env={**os.environ, "INFINITYTWO_SCRIPTS": str(Path(sys.argv[2]).resolve())}, capture_output=True, text=True); t = p.stdout + p.stderr
failed, errors, ran = set(re.findall(r"^FAIL: (\w+)", t, re.M)), re.findall(r"^ERROR: (.*)", t, re.M), re.findall(r"^Ran (\d+) tests?", t, re.M)
ok = p.returncode == 1 and failed == WANT and not errors and ran == ["8"]
print(t if not ok else "", f"exit {p.returncode}, ran {ran}, failed {sorted(failed)}, errors {errors}: {'as registered' if ok else 'NOT as registered'}"); sys.exit(0 if ok else 1)
