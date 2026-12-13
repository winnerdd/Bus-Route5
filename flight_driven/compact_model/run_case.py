# Author: Nawin Yanpirat
# Compact (bus-aggregated) form of the Route 5 passenger-assignment MILP. Solver: HiGHS (pip install highspy numpy scipy).
"""Solve one case with the compact model, verify it independently, save everything.
usage: run_case.py <instance.json> <B> <time_limit> <tag> [--unserved U]   (U = known minimum number of unserved passengers)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('OUT', os.path.join(HERE, 'results'))
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)
import sys, json, collections
from compact_model import *
from verify import verify
p = sys.argv[1]; B = int(sys.argv[2]); tl = float(sys.argv[3]); tag = sys.argv[4]
U = int(sys.argv[sys.argv.index('--unserved') + 1]) if '--unserved' in sys.argv else None
EPS = 0.001   # tiny cost per departure: among schedules with the same squared waits, prefer fewer trips
d, cei, t2 = load(p)
if U is None:
    h, V = build(cei, t2, B, wmax=d['w_max'], deadhead_pen=EPS)
else:
    h, V = build(cei, t2, B, wmax=d['w_max'], allow_unserved=True, mode='wait', served_min=len(cei) + len(t2) - U, deadhead_pen=EPS)
h.setOptionValue('log_file', os.path.join(OUT, f'{tag}.highs.log')); h.setOptionValue('log_to_console', False)
st, obj, bd, gap, el = solve(h, tl, log=True)
print(tag, 'B', B, st, 'obj', obj, 'bound', bd, 'gap', gap, 'time %.1f' % el, flush=True)
out = extract(h, V, cei, t2); s = summarize(out, cei, t2); print('  solver:', s, flush=True)
uc = collections.Counter({k[1]: v for k, v in out['unserved'].items() if k[0] == 'C'}); ut = collections.Counter({k[1]: v for k, v in out['unserved'].items() if k[0] == 'T'})
v = verify(out['dep_cei'], out['dep_t2'], cei, t2, uc, ut, B)
print('  verify: buses_ok', v['buses_ok'], 'served', v['served'], 'obj', v['obj'], 'avg %.3f' % v['avg_wait_min'], 'max', v['max_wait_min'], 'trips', v['trips'], 'pax_trips', v['pax_trips'], flush=True)
json.dump({'instance': p.split('/')[-1], 'B': B, 'status': st, 'objective_with_eps': obj, 'bound': bd, 'gap': gap, 'time_s': el,
           'squared_wait_objective': v['obj'], 'served': v['served'], 'unserved_cei': dict(uc), 'unserved_t2': dict(ut),
           'avg_wait_min': v['avg_wait_min'], 'max_wait_min': v['max_wait_min'], 'trips': v['trips'], 'pax_trips': v['pax_trips'],
           'dep_cei': out['dep_cei'], 'dep_t2': out['dep_t2'], 'loads_cei': v['loads_c'], 'loads_t2': v['loads_t'],
           'waits_cei': v['waits_c'], 'waits_t2': v['waits_t'],
           'itineraries': [b['trips'] for b in v['itineraries']], 'buses_start_at_cei': v['n0_cei']}, open(os.path.join(OUT, f'{tag}.json'), 'w'))
