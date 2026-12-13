# Author: Nawin Yanpirat
# Compact (bus-aggregated) form of the Route 5 passenger-assignment MILP. Solver: HiGHS (pip install highspy numpy scipy).
"""Independent check of a timetable: bus-by-bus feasibility and FCFS boarding."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('OUT', os.path.join(HERE, 'results'))
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)
import collections
def decompose(dep_cei, dep_t2, B, tau=20, T=480):
    """Assign departures to individual buses. Returns list of itineraries or None."""
    events = sorted([(t, 'C') for t in dep_cei] + [(t, 'T') for t in dep_t2])
    for n0 in range(B + 1):
        buses = [{'loc': 'C', 'free': 0, 'trips': []} for _ in range(n0)] + [{'loc': 'T', 'free': 0, 'trips': []} for _ in range(B - n0)]
        ok = True
        for t, term in events:
            cand = [b for b in buses if b['loc'] == term and b['free'] <= t]
            if not cand: ok = False; break
            b = min(cand, key=lambda b: b['free'])
            b['trips'].append((t, term)); b['loc'] = 'T' if term == 'C' else 'C'; b['free'] = t + tau
        if ok: return n0, buses
    return None
def fcfs(arr, unserved, deps, c=20, wmax=30, last_board=460):
    """arr: sorted arrival periods; unserved: Counter arrival period -> number not served. Returns waits or raises."""
    q = collections.Counter(arr)
    for a, u in unserved.items():
        q[a] -= u; assert q[a] >= 0
    queue = collections.deque(); waits = []; loads = {}
    ts = sorted(q); i = 0
    for t in sorted(deps):
        assert len(set(deps)) == len(deps), 'two departures in one period'
        while i < len(ts) and ts[i] <= t:
            queue.extend([ts[i]] * q[ts[i]]); i += 1
        n = 0
        while queue and n < c and t <= last_board:
            a = queue.popleft(); w = t - a
            if w > wmax: raise AssertionError(f'wait {w} > wmax for arrival {a} at dep {t}')
            waits.append(w); n += 1
        loads[t] = n
    rest = len(queue) + sum(q[ts[j]] for j in range(i, len(ts)))
    if rest: raise AssertionError(f'{rest} passengers left without a bus')
    return waits, loads
def verify(dep_cei, dep_t2, cei, t2, unserved_c, unserved_t, B):
    dec = decompose(dep_cei, dep_t2, B)
    assert dec is not None, 'bus itineraries infeasible'
    wc, lc = fcfs(cei, unserved_c, dep_cei); wt, lt = fcfs(t2, unserved_t, dep_t2)
    w = wc + wt
    return dict(buses_ok=True, n0_cei=dec[0], served=len(w), obj=sum(x * x for x in w), avg_wait_min=2 * sum(w) / len(w), max_wait_min=2 * max(w),
                pax_trips=sum(1 for v in lc.values() if v) + sum(1 for v in lt.values() if v), trips=len(dep_cei) + len(dep_t2),
                itineraries=dec[1], loads_c=lc, loads_t=lt, waits_c=wc, waits_t=wt)
