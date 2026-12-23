"""Run one acceptance stage under a resource bound (RLT-RL-002 Amendment 002 §5): a wall-clock limit and a limit on the
anonymous resident memory (RssAnon) of any single process of the stage. File-backed pages, such as Lean's memory-mapped
Mathlib files, are page cache and are not counted. The stage is stopped on breach and recorded TIMEOUT or OOM.
    python3 -I rbound.py WALL_S RSS_MIB RESULT.json -- COMMAND ...      (exit: the command's, or 124 TIMEOUT, 137 OOM)
RB_AS_MIB, if set, also caps the address space of every process of the stage (RLIMIT_AS): a process that would grow past it
gets an allocation failure in place of the stage being stopped. Used for stages without Lean, whose address-space
reservations are far larger than its memory use."""
import json, os, resource, signal, subprocess, sys, time


def tree(pid):
    kids = {}
    for d in os.listdir("/proc"):
        if d.isdigit():
            try: kids.setdefault(int(open(f"/proc/{d}/stat").read().rsplit(")", 1)[1].split()[1]), []).append(int(d))
            except (OSError, IndexError, ValueError): pass
    out, todo = [], [pid]
    while todo:
        p = todo.pop(); out.append(p); todo += kids.get(p, [])
    return out


def rss_mib(p):
    try:
        for l in open(f"/proc/{p}/status"):
            if l.startswith("RssAnon:"): return int(l.split()[1]) / 1024
    except OSError: pass
    return 0.0


wall, cap, res, cmd = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3], sys.argv[5:]
AS = int(os.environ.get("RB_AS_MIB", "0")) * 1024 * 1024   # optional address-space cap, inherited by every process of the stage


def limit():
    if AS: resource.setrlimit(resource.RLIMIT_AS, (AS, AS))


t0 = time.time(); p = subprocess.Popen(cmd, start_new_session=True, preexec_fn=limit); peak, status = 0.0, None
while p.poll() is None:
    m = max((rss_mib(q) for q in tree(p.pid)), default=0.0); peak = max(peak, m)
    if m > cap: status = "OOM"
    elif time.time() - t0 > wall: status = "TIMEOUT"
    if status:
        os.killpg(p.pid, signal.SIGKILL); p.wait(); break
    time.sleep(0.5)
code = {"OOM": 137, "TIMEOUT": 124}.get(status, p.returncode)
json.dump(dict(command=cmd, status=status or ("EXIT_0" if code == 0 else f"EXIT_{code}"), exit=code, wall_s=round(time.time() - t0, 1),
               peak_process_rss_anon_mib=round(peak, 1), wall_limit_s=wall, rss_limit_mib=cap, address_space_cap_mib=AS // 1048576 or None), open(res, "w"))
sys.exit(code)
