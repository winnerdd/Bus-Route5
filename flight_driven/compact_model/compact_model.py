# Author: Nawin Yanpirat
# Compact (bus-aggregated) form of the Route 5 passenger-assignment MILP. Solver: HiGHS (pip install highspy numpy scipy).
"""Aggregated bus-flow formulation of the passenger-assignment MILP (identical buses).
y[t], y2[t] in {0,1}: a bus departs CEI / T2 at period t (L=0: one departure per terminal per period)
n[t], n2[t]: buses available at CEI / T2 at period t
f[a,t]: passengers who arrived in period a and board the departure at t (continuous; transportation structure)
u[a]: unserved passengers of arrival period a (only if allow_unserved)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('OUT', os.path.join(HERE, 'results'))
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)
import json, sys, collections, time
import highspy, numpy as np

def load(p):
    d = json.load(open(p))
    cei = sorted(d['arrivals']['CEI'].values())
    other = [k for k in d['arrivals'] if k != 'CEI'][0]
    t2 = sorted(d['arrivals'][other].values())
    return d, cei, t2

def build(cei, t2, B, T=480, tau=20, c=20, wmax=30, last_board=None, allow_unserved=False,
          mode='wait', served_min=None, served_min_each=None, deadhead_pen=0.0):
    """mode: 'wait' = min sum squared waits ; 'unserved' = min number unserved"""
    if last_board is None: last_board = T - tau
    h = highspy.Highs()
    inf = highspy.kHighsInf
    cols = []  # (lb, ub, cost, integer)
    def add(lb, ub, cost=0.0, integer=False):
        cols.append((lb, ub, cost, integer)); return len(cols) - 1
    y = [add(0, 1, deadhead_pen, True) for t in range(T + 1)]
    y2 = [add(0, 1, deadhead_pen, True) for t in range(T + 1)]
    n = [add(0, B, 0, True) for t in range(T + 1)]
    n2 = [add(0, B, 0, True) for t in range(T + 1)]
    rows = []  # (lb, ub, {col: coef})
    # start: n[0] + n2[0] = B
    rows.append((B, B, {n[0]: 1, n2[0]: 1}))
    for t in range(1, T + 1):
        r = {n[t]: 1, n[t-1]: -1, y[t-1]: 1}
        if t >= tau: r[y2[t - tau]] = -1
        rows.append((0, 0, r))
        r = {n2[t]: 1, n2[t-1]: -1, y2[t-1]: 1}
        if t >= tau: r[y[t - tau]] = -1
        rows.append((0, 0, r))
    for t in range(T + 1):
        rows.append((-inf, 0, {y[t]: 1, n[t]: -1}))
        rows.append((-inf, 0, {y2[t]: 1, n2[t]: -1}))
    fvars = {}
    uvars = {}
    for term, arr, yy in (('C', cei, y), ('T', t2, y2)):
        q = collections.Counter(arr)
        cap = collections.defaultdict(dict)
        for a in sorted(q):
            r = {}
            for t in range(a, min(a + wmax, last_board) + 1):
                cost = float((t - a) ** 2) if mode == 'wait' else 0.0
                v = add(0, q[a], cost, False)
                fvars[(term, a, t)] = v
                r[v] = 1
                cap[t][v] = 1
            if allow_unserved:
                ucost = 1.0 if mode == 'unserved' else 0.0
                uv = add(0, q[a], ucost, False); uvars[(term, a)] = uv; r[uv] = 1
            rows.append((q[a], q[a], r))
        for t, r in cap.items():
            r = dict(r); r[yy[t]] = -c
            rows.append((-inf, 0, r))
    if allow_unserved and served_min is not None:
        tot = len(cei) + len(t2)
        rows.append((-inf, tot - served_min, {v: 1 for v in uvars.values()}))
    if allow_unserved and served_min_each is not None:
        for term, tot_t in (('C', len(cei)), ('T', len(t2))):
            rows.append((-inf, tot_t - served_min_each[term], {v: 1 for k, v in uvars.items() if k[0] == term}))
    # load into HiGHS
    lp = highspy.HighsLp()
    nc = len(cols); nr = len(rows)
    lp.num_col_ = nc; lp.num_row_ = nr
    lp.col_cost_ = np.array([cst for (_, _, cst, _) in cols], dtype=float)
    lp.col_lower_ = np.array([lb for (lb, _, _, _) in cols], dtype=float)
    lp.col_upper_ = np.array([ub for (_, ub, _, _) in cols], dtype=float)
    lp.row_lower_ = np.array([lb for (lb, _, _) in rows], dtype=float)
    lp.row_upper_ = np.array([ub for (_, ub, _) in rows], dtype=float)
    start = [0]; idx = []; val = []
    for (_, _, r) in rows:
        for k, v in r.items(): idx.append(k); val.append(float(v))
        start.append(len(idx))
    lp.a_matrix_.format_ = highspy.MatrixFormat.kRowwise
    lp.a_matrix_.start_ = np.array(start, dtype=np.int32)
    lp.a_matrix_.index_ = np.array(idx, dtype=np.int32)
    lp.a_matrix_.value_ = np.array(val, dtype=float)
    lp.integrality_ = [highspy.HighsVarType.kInteger if integer else highspy.HighsVarType.kContinuous for (_, _, _, integer) in cols]
    h.passModel(lp)
    return h, dict(y=y, y2=y2, n=n, n2=n2, f=fvars, u=uvars)

def solve(h, time_limit=600, gap=0.0, threads=None, log=False):
    import os
    if threads is None: threads = int(os.environ.get("HTHREADS", "4"))
    h.setOptionValue('output_flag', log)
    h.setOptionValue('time_limit', float(time_limit))
    h.setOptionValue('mip_rel_gap', float(gap))
    h.setOptionValue('threads', threads)
    if os.environ.get('HSEED'): h.setOptionValue('random_seed', int(os.environ['HSEED']))
    t0 = time.time(); h.run(); el = time.time() - t0
    info = h.getInfo(); st = h.modelStatusToString(h.getModelStatus())
    return st, info.objective_function_value, info.mip_dual_bound, info.mip_gap, el

def extract(h, V, cei, t2):
    sol = np.array(h.getSolution().col_value)
    out = {}
    out['dep_cei'] = [t for t, v in enumerate(V['y']) if sol[v] > 0.5]
    out['dep_t2'] = [t for t, v in enumerate(V['y2']) if sol[v] > 0.5]
    waits = {'C': [], 'T': []}; load_ = {'C': collections.Counter(), 'T': collections.Counter()}
    for (term, a, t), v in V['f'].items():
        k = int(round(sol[v]))
        if k > 0:
            waits[term] += [t - a] * k; load_[term][t] += k
    out['waits'] = waits; out['load'] = load_
    out['unserved'] = {k: int(round(sol[v])) for k, v in V['u'].items() if sol[v] > 0.5}
    out['n0'] = (int(round(sol[V['n'][0]])), int(round(sol[V['n2'][0]])))
    return out

def summarize(out, cei, t2):
    w = out['waits']['C'] + out['waits']['T']
    served = len(w); tot = len(cei) + len(t2)
    uC = sum(v for k, v in out['unserved'].items() if k[0] == 'C'); uT = sum(v for k, v in out['unserved'].items() if k[0] == 'T')
    tripsC = len(out['dep_cei']); tripsT = len(out['dep_t2'])
    paxtripsC = sum(1 for t in out['dep_cei'] if out['load']['C'][t] > 0); paxtripsT = sum(1 for t in out['dep_t2'] if out['load']['T'][t] > 0)
    return dict(served=served, total=tot, unserved_cei=uC, unserved_t2=uT, obj=sum(x * x for x in w),
                avg_wait_min=2 * sum(w) / max(1, served), max_wait_min=2 * max(w) if w else 0,
                trips=tripsC + tripsT, pax_trips=paxtripsC + paxtripsT, deadhead=tripsC + tripsT - paxtripsC - paxtripsT)

if __name__ == '__main__':
    p = sys.argv[1]; B = int(sys.argv[2]); tl = float(sys.argv[3]) if len(sys.argv) > 3 else 600
    d, cei, t2 = load(p)
    h, V = build(cei, t2, B, wmax=d['w_max'])
    st, obj, bd, gap, el = solve(h, tl, log=('-v' in sys.argv))
    print(p.split('/')[-1], 'B', B, st, 'obj', obj, 'bound', bd, 'gap', gap, 'time %.1f' % el)
    if obj < 1e20:
        out = extract(h, V, cei, t2); print(summarize(out, cei, t2))
