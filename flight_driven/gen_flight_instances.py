# Author: Nawin Yanpirat
# Generates the flight-driven demand instances (seed 2026) used in the paper.
import json, random, math
# Representative weekday schedule at CEI (local time), compiled from public flight trackers on 2026-12-10.
ARR = ["07:55","08:20","09:30","09:40","09:50","10:05","10:45","11:55","13:10","14:00",
       "14:50","14:55","15:40","16:00","16:55","18:20","18:45","19:25","19:35","19:55"]
DEP = ["08:30","08:55","09:55","10:10","10:15","10:30","11:10","11:15","12:35","13:25","14:00",
       "14:25","14:40","15:30","16:10","16:35","17:40","18:55","19:15","20:00","20:05","20:30"]
def m(s): h,mm=map(int,s.split(':')); return h*60+mm-6*60   # minutes after 06:00
def gen(n_cei, n_t2, seed, egress=(10,40), access=(110,170)):
    rng = random.Random(seed)
    cei=[]; t2=[]
    for k in range(n_cei):
        f = rng.randrange(len(ARR))
        t = m(ARR[f]) + rng.uniform(*egress)
        cei.append(max(0, int(t//2)))
    for k in range(n_t2):
        f = rng.randrange(len(DEP))
        t = m(DEP[f]) - rng.uniform(*access)
        t2.append(max(0, int(t//2)))
    return sorted(cei), sorted(t2)
def write_instances(n_cei=1000, n_t2=500, seed=2026, fleets=range(5, 10), outdir='.'):
    """Write tc_flight_<CEI>_<T2>_60_<buses>.json in the same format as 16_hours_case/ (w_max = 30 periods = 60 min)."""
    import os
    cei, t2 = gen(n_cei, n_t2, seed)
    for b in fleets:
        d = {"T": "0:480", "L": 1, "tau": 20, "c_max": 20, "w_max": 30, "B": list(range(1, b + 1)),
             "arrivals": {"CEI": {str(i + 1): p for i, p in enumerate(cei)},
                          "T2": {str(i + 1): p for i, p in enumerate(t2)}}}
        with open(os.path.join(outdir, 'tc_flight_%d_%d_60_%d.json' % (n_cei, n_t2, b)), 'w') as f:
            json.dump(d, f)
if __name__ == '__main__':
    import os, collections
    here = os.path.dirname(os.path.abspath(__file__))
    write_instances(outdir=here)
    cei, t2 = gen(1000, 500, 2026)
    hc = collections.Counter((p * 2) // 60 + 6 for p in cei); ht = collections.Counter((p * 2) // 60 + 6 for p in t2)
    print('hour  CEI  T2')
    for h in range(6, 22): print('%4d %4d %4d' % (h, hc.get(h, 0), ht.get(h, 0)))
