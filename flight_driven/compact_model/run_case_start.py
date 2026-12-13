# Author: Nawin Yanpirat
"""Like run_case.py, but starts HiGHS from the departures of a saved solution in the old result format
(the 'assignments' list with t / terminal). usage: run_case_start.py <instance.json> <B> <time_limit> <tag> <old_result.json>"""
import os, sys, json, collections
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('OUT', os.path.join(HERE, 'results')); os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)
import numpy as np
from compact_model import *
from verify import verify, decompose, fcfs
p = sys.argv[1]; B = int(sys.argv[2]); tl = float(sys.argv[3]); tag = sys.argv[4]; old = json.load(open(sys.argv[5]))
EPS = 0.001
d, cei, t2 = load(p)
dc = sorted({a['t'] for a in old['assignments'] if a['terminal'] == 'CEI'}); dt = sorted({a['t'] for a in old['assignments'] if a['terminal'] != 'CEI'})
v0 = verify(dc, dt, cei, t2, collections.Counter(), collections.Counter(), B)
print('start solution: obj', v0['obj'], 'trips', v0['trips'], flush=True)
h, V = build(cei, t2, B, wmax=d['w_max'], deadhead_pen=EPS)
# full start vector: y, y2, n, n2 from the timetable; f from first-come, first-served boarding
ncol = h.getNumCol(); x = np.zeros(ncol)
for t in dc: x[V['y'][t]] = 1
for t in dt: x[V['y2'][t]] = 1
n0 = v0['n0_cei']; n = n0; n2 = B - n0
for t in range(481):
    if t >= 1:
        n = n - (1 if (t - 1) in dc else 0) + (1 if (t - 20) in dt else 0)
        n2 = n2 - (1 if (t - 1) in dt else 0) + (1 if (t - 20) in dc else 0)
    x[V['n'][t]] = n; x[V['n2'][t]] = n2
for term, arr, deps in (('C', cei, dc), ('T', t2, dt)):
    q = collections.deque(); i = 0
    for t in deps:
        while i < len(arr) and arr[i] <= t: q.append(arr[i]); i += 1
        k = 0
        while q and k < 20 and t <= 460:
            a = q.popleft(); x[V['f'][(term, a, t)]] += 1; k += 1
sol = highspy.HighsSolution(); sol.col_value = list(x)
print('setSolution:', h.setSolution(sol), flush=True)
h.setOptionValue('log_file', os.path.join(OUT, f'{tag}.highs.log')); h.setOptionValue('log_to_console', False)
st, obj, bd, gap, el = solve(h, tl, log=True)
print(tag, 'B', B, st, 'obj', obj, 'bound', bd, 'gap', gap, 'time %.1f' % el, flush=True)
out = extract(h, V, cei, t2)
v = verify(out['dep_cei'], out['dep_t2'], cei, t2, collections.Counter(), collections.Counter(), B)
print('  verify: buses_ok', v['buses_ok'], 'served', v['served'], 'obj', v['obj'], 'avg %.3f' % v['avg_wait_min'], 'max', v['max_wait_min'], 'trips', v['trips'], 'pax_trips', v['pax_trips'], flush=True)
json.dump({'instance': p.split('/')[-1], 'B': B, 'status': st, 'objective_with_eps': obj, 'bound': bd, 'gap': gap, 'time_s': el,
           'squared_wait_objective': v['obj'], 'served': v['served'], 'unserved_cei': {}, 'unserved_t2': {},
           'avg_wait_min': v['avg_wait_min'], 'max_wait_min': v['max_wait_min'], 'trips': v['trips'], 'pax_trips': v['pax_trips'],
           'dep_cei': out['dep_cei'], 'dep_t2': out['dep_t2'], 'loads_cei': v['loads_c'], 'loads_t2': v['loads_t'],
           'waits_cei': v['waits_c'], 'waits_t2': v['waits_t'], 'itineraries': [b['trips'] for b in v['itineraries']], 'buses_start_at_cei': v['n0_cei'],
           'warm_start_from': os.path.basename(sys.argv[5]), 'warm_start_objective': v0['obj']}, open(os.path.join(OUT, f'{tag}.json'), 'w'))
