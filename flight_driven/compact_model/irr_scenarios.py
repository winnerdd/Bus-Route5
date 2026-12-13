# Author: Nawin Yanpirat
# Compact (bus-aggregated) form of the Route 5 passenger-assignment MILP. Solver: HiGHS (pip install highspy numpy scipy).
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('OUT', os.path.join(HERE, 'results'))
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)
import sys; from irr_model import model
seeds = [87, 81, 90, 94, 102, 72, 72, 101, 92, 87]
print('mean unserved 10 draws', sum(seeds) / 10, 'min', min(seeds), 'max', max(seeds))
for name, b, u in (('5 buses paper instance', 5, 119), ('5 buses mean of 10 draws', 5, sum(seeds) / 10), ('5 buses best draw', 5, 72), ('5 buses worst other draw', 5, 102), ('6 buses', 6, 36), ('7 buses', 7, 0)):
    rid = 400000 * (1 - u / 1000) + 182500
    m = model(b, ridership=rid, tax_mode='credit')
    print('%-28s ridership %.0f revenue %.3f cost %.3f | equity IRR %.1f project IRR %.1f | NPV12 eq %.1f proj %.1f | CF eq %s' % (name, rid, m['R'], m['C'], m['irr_e'], m['irr_p'], m['npv_e'], m['npv_p'], m['cfe']))
# fixed headway 5 buses 1360 carried (140 lost at CEI)
m = model(5, ridership=400000 * (1 - 140 / 1000) + 182500, tax_mode='credit'); print('fixed headway 5 buses: %.1f / %.1f' % (m['irr_e'], m['irr_p']))
# fare sensitivity for 5-bus flight-driven and 7-bus
for fare in (20, 22.5, 25, 27.5, 30):
    a = model(5, ridership=534900, fare=fare, tax_mode='credit'); b = model(7, ridership=582500, fare=fare, tax_mode='credit'); c = model(6, ridership=568100, fare=fare, tax_mode='credit')
    print('fare %.1f: 5 buses %.1f/%.1f | 6 buses %.1f/%.1f | 7 buses %.1f/%.1f' % (fare, a['irr_e'], a['irr_p'], c['irr_e'], c['irr_p'], b['irr_e'], b['irr_p']))
print('extra cost per bus per year (M THB):', (2 * 22000 * 12 + 3 * 300 * 365 + 800 * 365 + 7000) / 1e6)
print('fare revenue of bus 6 and 7 (M THB/yr):', (568100 - 534900) * 25 / 1e6, (582500 - 568100) * 25 / 1e6)
