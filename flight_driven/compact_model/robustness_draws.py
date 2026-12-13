# Author: Nawin Yanpirat
# Compact (bus-aggregated) form of the Route 5 passenger-assignment MILP. Solver: HiGHS (pip install highspy numpy scipy).
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('OUT', os.path.join(HERE, 'results'))
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)
import sys, json, importlib.util
from compact_model import *
spec = importlib.util.spec_from_file_location('gen', os.path.join(HERE, '..', 'gen_flight_instances.py')); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
B = int(sys.argv[1]); seeds = [int(s) for s in sys.argv[2].split(',')]; tl = float(sys.argv[3])
if 2026 in seeds:
    d, cei0, t20 = load(os.path.join(HERE, '..', 'tc_flight_1000_500_60_7.json'))
    c, t = g.gen(1000, 500, 2026); print('generator reproduces instance:', c == cei0, t == t20, flush=True)
for s in seeds:
    cei, t2 = g.gen(1000, 500, s)
    h, V = build(cei, t2, B, wmax=30, allow_unserved=True, mode='unserved')
    st, obj, bd, gap, el = solve(h, tl)
    out = extract(h, V, cei, t2); sm = summarize(out, cei, t2)
    print(json.dumps({'seed': s, 'B': B, 'status': st, 'unserved': obj, 'bound': bd, 'time': round(el, 1), 'u_cei': sm['unserved_cei'], 'u_t2': sm['unserved_t2']}), flush=True)
