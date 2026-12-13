# Author: Nawin Yanpirat
# Compact (bus-aggregated) form of the Route 5 passenger-assignment MILP. Solver: HiGHS (pip install highspy numpy scipy).
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('OUT', os.path.join(HERE, 'results'))
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)
import sys, json, time
from compact_model import *
p = sys.argv[1]; B = int(sys.argv[2]); tl = float(sys.argv[3]); stage2 = (len(sys.argv) > 4 and sys.argv[4] == '2')
d, cei, t2 = load(p)
h, V = build(cei, t2, B, wmax=d['w_max'], allow_unserved=True, mode='unserved')
st, obj, bd, gap, el = solve(h, tl)
print(f'B={B} stage1 {st} min unserved={obj} bound={bd} time={el:.1f}', flush=True)
out = extract(h, V, cei, t2); s = summarize(out, cei, t2); print('  ', s, flush=True)
if stage2:
    import math
    U = int(round(obj))
    h2, V2 = build(cei, t2, B, wmax=d['w_max'], allow_unserved=True, mode='wait', served_min=len(cei) + len(t2) - U)
    st, obj2, bd2, gap2, el2 = solve(h2, tl)
    print(f'B={B} stage2 {st} obj={obj2} bound={bd2} gap={gap2} time={el2:.1f}', flush=True)
    if obj2 < 1e20:
        out = extract(h2, V2, cei, t2); s = summarize(out, cei, t2); print('  ', s)
        json.dump({'B': B, 'summary': s, 'dep_cei': out['dep_cei'], 'dep_t2': out['dep_t2'],
                   'unserved': {f'{k[0]}_{k[1]}': v for k, v in out['unserved'].items()},
                   'waits_cei': out['waits']['C'], 'waits_t2': out['waits']['T'], 'status': st, 'obj': obj2, 'bound': bd2},
                  open(os.path.join(OUT, f'spill_B{B}.json'), 'w'))
