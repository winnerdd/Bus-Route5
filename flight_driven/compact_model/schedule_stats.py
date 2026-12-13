# Author: Nawin Yanpirat
"""Statistics of saved schedules in the definitions used for Tables 1-3 of the paper
(trips with passengers, layovers, average idle per layover, empty trips).
usage: schedule_stats.py results/<tag>.json [...]"""
import json, sys
TAU = 20
def stats(r):
    lc = {int(k): v for k, v in r['loads_cei'].items()}; lt = {int(k): v for k, v in r['loads_t2'].items()}
    lay = 0; idle = 0; dead = 0; used = 0
    for it in r['itineraries']:
        trips = [(t, term, (lc if term == 'C' else lt).get(t, 0)) for t, term in it]
        pax_idx = [i for i, x in enumerate(trips) if x[2] > 0]
        if not pax_idx: continue
        used += 1
        seg = trips[pax_idx[0]:pax_idx[-1] + 1]
        dead += sum(1 for x in seg if x[2] == 0)
        for a, b in zip(seg, seg[1:]):
            lay += 1; idle += (b[0] - (a[0] + TAU)) * 2
    pc = sum(1 for v in lc.values() if v); pt = sum(1 for v in lt.values() if v)
    return dict(buses=r['B'], status=r['status'], objective=r['squared_wait_objective'], bound=round(r['bound'], 1), gap_pct=round(100 * r['gap'], 2), time_s=round(r['time_s']),
                avg_wait_min=round(r['avg_wait_min'], 3), max_wait_min=r['max_wait_min'], trips_with_pax=pc + pt, trips_cei=pc, trips_t2=pt,
                layovers=lay, avg_idle_per_layover_min=round(idle / lay, 3) if lay else 0, deadhead_trips=dead, buses_used=used)
if __name__ == '__main__':
    for f in sys.argv[1:]:
        r = json.load(open(f)); print(f.split('/')[-1], stats(r))
