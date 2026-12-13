# Author: Nawin Yanpirat
# Compact (bus-aggregated) form of the Route 5 passenger-assignment MILP. Solver: HiGHS (pip install highspy numpy scipy).
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('OUT', os.path.join(HERE, 'results'))
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)
import sys, json, collections
from compact_model import load
def timetable(B, offset, T=480, tau=20):
    cyc = 2 * tau
    cei = []; t2 = []
    for j in range(B):
        s = offset + round(j * cyc / B)
        t = s
        while t <= T: cei.append(t); t += cyc
        t = s + tau
        while t <= T: t2.append(t); t += cyc
        # buses that start at T2 side so that T2 also has early departures: mirror
        t = s - tau
        if t >= 0: t2.append(t)
        t = s - cyc
        while t >= 0: cei.append(t); t -= cyc
        t = s - cyc - tau
        while t >= 0: t2.append(t); t -= cyc
    return sorted(set(cei)), sorted(set(t2))
def carry(arr, deps, c=20, wmax=30, last=460, renege=True):
    q = collections.deque(); i = 0; waits = []; lost = 0; n = len(arr)
    for t in deps:
        if t > last: break
        while i < n and arr[i] <= t: q.append(arr[i]); i += 1
        while q and t - q[0] > wmax:
            q.popleft(); lost += 1
        k = 0
        while q and k < c:
            waits.append(t - q.popleft()); k += 1
    lost += len(q) + (n - i)
    return waits, lost
if __name__ == '__main__':
    d, cei, t2 = load(sys.argv[1])
    for B in (5, 6, 7, 8, 9):
        best = None
        for off in range(40):
            dc, dt = timetable(B, off)
            wc, lc = carry(cei, dc); wt, lt = carry(t2, dt)
            w = wc + wt
            key = (lc + lt, sum(x * x for x in w))
            if best is None or key < best[0]:
                best = (key, off, lc, lt, 2 * sum(w) / len(w), 2 * max(w), len([t for t in dc if t <= 460]) + len([t for t in dt if t <= 460]))
        print('B', B, 'best offset', best[1], 'lost CEI', best[2], 'lost T2', best[3], 'carried', 1500 - best[2] - best[3], 'obj', best[0][1], 'avg %.1f max %d trips %d' % (best[4], best[5], best[6]))
