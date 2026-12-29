"""RLT-RL-004B axis-cell runner (registration §12 limits). usage: python3 -I -B run4b.py PLANDIR OUTDIR [--quick]
Each run is its own process: RLIMIT_CPU 120 s, RLIMIT_AS 2 GiB, wall watchdog 300 s. Within a series, cells run in
increasing order and a method (or oracle) stops after its first TIMEOUT or OOM: later cells are recorded STOPPED.
NOT_APPLICABLE jobs are written as records, never run. An existing OUTDIR/runs.jsonl is resumed by exact key."""
import argparse, json, os, queue, resource, signal, subprocess, sys, tempfile, threading, time
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
B4 = os.path.dirname(HERE); ROOT = os.path.dirname(B4)
CHILD = os.path.join(HERE, 'child4b.py')
CPU_S, AS_BYTES, WALL_S, BUDGET_S = 120, 2 * 1024 ** 3, 300, 6 * 3600
STOPS = ('TIMEOUT', 'OOM')


def limits():
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_S, CPU_S + 5))
    resource.setrlimit(resource.RLIMIT_AS, (AS_BYTES, AS_BYTES))


def key(j): return '%s|%s|%s' % (j['cell'], j['method'], j['mode'])


def build_o3(out):
    sys.path.insert(0, HERE); import load4b as L
    src = L.a4_path('tools/o3.c'); b = os.path.join(out, 'o3')
    subprocess.run(['gcc', '-O2', '-o', b, src, '-lgmp'], check=True)
    return b


def run_one(job, cell, o3bin, tmp):
    j = dict(job); j['cell'] = cell; j['o3_binary'] = o3bin
    path = os.path.join(tmp, 'job-%d-%d.json' % (os.getpid(), threading.get_ident()))
    json.dump(j, open(path, 'w'))
    t0 = time.perf_counter()
    p = subprocess.Popen([sys.executable, '-I', '-B', CHILD, path], stdout=subprocess.PIPE, stderr=subprocess.PIPE, preexec_fn=limits)
    try:
        out, err = p.communicate(timeout=WALL_S); rc = p.returncode
        if rc == 0 and out.strip(): rec = json.loads(out.strip().splitlines()[-1])
        elif rc in (-signal.SIGXCPU, -signal.SIGKILL) and b'MemoryError' not in err:
            rec = {'status': 'TIMEOUT', 'reason': 'cpu limit %d s (signal %d)' % (CPU_S, -rc)}
        elif b'MemoryError' in err: rec = {'status': 'OOM', 'reason': 'MemoryError (exit %d)' % rc}
        else: rec = {'status': 'ERROR', 'reason': 'exit %d: %s' % (rc, err[-300:].decode(errors='replace'))}
    except subprocess.TimeoutExpired:
        p.kill(); p.communicate(); rec = {'status': 'TIMEOUT', 'reason': 'wall limit %d s' % WALL_S}
    rec['runner_wall_s'] = round(time.perf_counter() - t0, 3)
    rec.update(cell=job['cell'], method=job['method'], mode=job['mode'], kind=job['kind'])
    return rec


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('plan'); ap.add_argument('out'); ap.add_argument('--quick', action='store_true')
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    cells = {}
    for ln in open(os.path.join(a.plan, 'inputs.jsonl')):
        c = json.loads(ln); cells[c['id']] = c
    jobs = []
    for k in json.load(open(os.path.join(a.plan, 'roster.json')))['jobs']:
        cid, m, mode = k.split('|')
        kind = 'O-3' if m == 'O-3' else 'method'
        jobs.append({'cell': cid, 'method': m, 'mode': mode, 'kind': kind})
    if a.quick: jobs = [j for j in jobs if cells[j['cell']]['quick']]
    o3bin = build_o3(a.out)
    runs = os.path.join(a.out, 'runs.jsonl'); done = {}
    if os.path.exists(runs):
        for ln in open(runs):
            r = json.loads(ln); done[key(r)] = r
    series = {}
    for j in jobs:
        c = cells[j['cell']]; series.setdefault((c['series'], j['method'], j['mode']), []).append(j)
    q = queue.Queue()
    for s in sorted(series, key=lambda s: (-max(len(cells[j['cell']]['req']) * cells[j['cell']]['M'] for j in series[s]), s)):
        q.put(sorted(series[s], key=lambda j: (cells[j['cell']]['sorder'], cells[j['cell']]['order'])))
    t_start = time.monotonic(); lock = threading.Lock(); f = open(runs, 'a'); tmp = tempfile.mkdtemp(prefix='rlt004b-')
    count = [len(done), len(jobs)]
    def worker():
        while True:
            try: ser = q.get_nowait()
            except queue.Empty: return
            stopped = None
            for j in ser:
                k = key(j)
                if k in done: rec = done[k]
                elif j['mode'].startswith('NOT_APPLICABLE'):
                    rec = {'status': 'NOT_APPLICABLE', 'cell': j['cell'], 'method': j['method'], 'mode': j['mode'], 'kind': j['kind']}
                elif stopped:
                    rec = {'status': 'STOPPED', 'reason': 'series stopped after %s: %s' % stopped, 'cell': j['cell'], 'method': j['method'], 'mode': j['mode'], 'kind': j['kind']}
                elif time.monotonic() - t_start > BUDGET_S:
                    rec = {'status': 'STOPPED', 'reason': 'developer runtime budget reached', 'cell': j['cell'], 'method': j['method'], 'mode': j['mode'], 'kind': j['kind']}
                else:
                    rec = run_one(j, cells[j['cell']], o3bin, tmp)
                if k not in done:
                    with lock:
                        f.write(json.dumps(rec, sort_keys=True) + '\n'); f.flush(); count[0] += 1
                        sys.stderr.write('[%d/%d] %s %s %s\n' % (count[0], count[1], k, rec['status'], rec.get('runner_wall_s', ''))); sys.stderr.flush()
                if rec['status'] in STOPS and not stopped: stopped = (j['cell'], rec['status'])
    th = [threading.Thread(target=worker) for _ in range(2)]
    for t in th: t.start()
    for t in th: t.join()
    f.close()


if __name__ == '__main__':
    main()
