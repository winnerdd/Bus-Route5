# Author: Nawin Yanpirat
# Compact (bus-aggregated) form of the Route 5 passenger-assignment MILP. Solver: HiGHS (pip install highspy numpy scipy).
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('OUT', os.path.join(HERE, 'results'))
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)
import sys, json, collections
from compact_model import *
from fixed_headway import timetable, carry
d, cei, t2 = load(sys.argv[1])
for B in (5, 6, 7):
    res = []
    for off in range(40):
        dc, dt = timetable(B, off)
        wc, lc = carry(cei, dc); wt, lt = carry(t2, dt)
        res.append((lc + lt, off, dc, dt, lc, lt, sum(x * x for x in wc + wt)))
    m = min(r[0] for r in res)
    best = None
    for lost, off, dc, dt, lc, lt, fobj in res:
        if lost != m: continue
        h, V = build(cei, t2, B, wmax=30, allow_unserved=True, mode='wait', served_min=1500 - lost)
        for t in range(481):
            h.changeColBounds(V['y'][t], 1.0 if t in dc else 0.0, 1.0 if t in dc else 0.0)
            h.changeColBounds(V['y2'][t], 1.0 if t in dt else 0.0, 1.0 if t in dt else 0.0)
        # bus-count variables are irrelevant for a given timetable: free them
        for t in range(481):
            h.changeColBounds(V['n'][t], 0.0, 1000.0); h.changeColBounds(V['n2'][t], 0.0, 1000.0)
        st, obj, bd, gap, el = solve(h, 120)
        out = extract(h, V, cei, t2); s = summarize(out, cei, t2)
        trips = len([t for t in dc if t <= 460]) + len([t for t in dt if t <= 460])
        if best is None or obj < best[0]: best = (obj, off, lost, s['avg_wait_min'], s['max_wait_min'], trips, fobj, st)
    print('B', B, 'max carried', 1500 - m, 'best offset', best[1], 'min sq-wait obj %.0f' % best[0], 'avg %.1f' % best[3], 'max', best[4], 'trips', best[5], '| FCFS-reneging obj', best[6], best[7], flush=True)
