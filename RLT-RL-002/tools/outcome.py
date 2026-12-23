"""RLT-RL-002 Amendment 002 §1: run one protocol under a resource bound and classify the run into exactly one of
TIMEOUT, OOM, CRASH, DETECTED, OTHER, PASS (first matching rule)."""
import os, re, resource, signal, subprocess, tempfile, time

CAP = 4 * 1024 ** 3                          # RLIMIT_AS per protocol process
FAIL_LINE = re.compile(r"\bFAIL\b")            # the same test as 002A's mutate.py
SUMMARY = re.compile(r"(\d+)\s*/\s*(\d+) structural checks passed")
TRACEBACK = re.compile(r"^Traceback \(most recent call last\):", re.M)


def _limit():
    resource.setrlimit(resource.RLIMIT_AS, (CAP, CAP)); os.setsid()


def run(argv, cwd, timeout, env=None):
    """Returns dict(exit, signal, wall_s, peak_rss_kib, timed_out, stdout, stderr)."""
    with tempfile.TemporaryFile() as o, tempfile.TemporaryFile() as e:
        t = time.time(); p = subprocess.Popen(argv, cwd=cwd, env=env, stdout=o, stderr=e, stdin=subprocess.DEVNULL, preexec_fn=_limit)
        timed_out = False
        while True:
            pid, status, ru = os.wait4(p.pid, os.WNOHANG)
            if pid: break
            if time.time() - t > timeout:
                timed_out = True; os.killpg(p.pid, signal.SIGKILL); pid, status, ru = os.wait4(p.pid, 0); break
            time.sleep(0.02)
        p.returncode = 0                     # reaped here, not by Popen
        wall = round(time.time() - t, 1); o.seek(0); e.seek(0)
        code = os.waitstatus_to_exitcode(status)
        return dict(exit=code if code >= 0 else None, signal=signal.Signals(-code).name if code < 0 else None, wall_s=wall,
                    peak_rss_kib=ru.ru_maxrss, timed_out=timed_out, stdout=o.read().decode("utf-8", "replace"), stderr=e.read().decode("utf-8", "replace"))


def fail_lines(out): return sorted({l.strip() for l in out.splitlines() if FAIL_LINE.search(l)})


def classify(r, baseline_fails=(), baseline_summary=None):
    """r from run(); baseline_* from the unmutated run of the same protocol."""
    new = [l for l in fail_lines(r["stdout"]) if l not in set(baseline_fails)]
    m = SUMMARY.search(r["stdout"]); summary = (m.group(1), m.group(2)) if m else None
    changed = summary is not None and baseline_summary is not None and tuple(summary) != tuple(baseline_summary)
    tb = TRACEBACK.search(r["stderr"]) is not None
    last = (r["stderr"].strip().splitlines() or [""])[-1][:200] if tb else ""
    if r["timed_out"]: cls = "TIMEOUT"
    elif "MemoryError" in last or r["signal"] == "SIGKILL" or r["peak_rss_kib"] * 1024 >= 0.9 * CAP: cls = "OOM"
    elif tb: cls = "CRASH"
    elif new or changed: cls = "DETECTED"
    elif r["exit"] not in (0, None): cls = "OTHER"
    else: cls = "PASS"
    return dict(cls=cls, exit=r["exit"], signal=r["signal"], wall_s=r["wall_s"], peak_rss_mib=round(r["peak_rss_kib"] / 1024, 1),
                new_fail_lines=new[:5], summary=summary, exception=last or None)
