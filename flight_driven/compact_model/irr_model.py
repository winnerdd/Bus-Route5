# Author: Nawin Yanpirat
# Compact (bus-aggregated) form of the Route 5 passenger-assignment MILP. Solver: HiGHS (pip install highspy numpy scipy).
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('OUT', os.path.join(HERE, 'results'))
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)
import numpy as np
from scipy.optimize import brentq
def irr(cf):
    f = lambda r: sum(c / (1 + r) ** i for i, c in enumerate(cf))
    try: return brentq(f, -0.9, 5.0)
    except ValueError: return float('nan')
def model(buses=5, drivers=None, ridership=582500, fare=25.0, price=5.8e6, tax_mode='nocredit', km=300, subsidy_capex=0.0, verbose=False):
    if drivers is None: drivers = 2 * buses + 2
    R = ridership * fare
    labor = (35000 + 20000 + 22000 * drivers) * 12
    rent = 20000 * 12
    charging = 3 * km * 365 * buses
    maint = 800 * 365 * buses
    ins = 7000 * buses
    C = labor + rent + charging + maint + ins
    I = price * buses - subsidy_capex
    D = price * buses / 5 if subsidy_capex == 0 else I / 5
    loan = 0.7 * I; eq = 0.3 * I; r = 0.07; n = 5
    pmt = loan * r / (1 - (1 + r) ** -n)
    bal = loan; S = 0.2 * price * buses; theta = 0.2
    cfe = [-eq]; cfp = [-I]; loss_e = 0.0; loss_p = 0.0
    for y in range(1, 8):
        dep = D if y <= 5 else 0.0
        intr = bal * r if y <= 5 else 0.0
        prin = pmt - intr if y <= 5 else 0.0
        bal -= prin
        ti = R - C - dep - intr
        tp = R - C - dep
        sal = S if y == 7 else 0.0
        if tax_mode == 'credit':
            tax_e = theta * ti; tax_p = theta * tp; g = theta * sal
        elif tax_mode == 'nocredit':
            tax_e = theta * max(ti, 0); tax_p = theta * max(tp, 0); g = theta * sal
        elif tax_mode == 'carry':
            base = ti + sal - loss_e
            if base < 0: loss_e = -base; tax_e = 0
            else: loss_e = 0; tax_e = theta * base
            base = tp + sal - loss_p
            if base < 0: loss_p = -base; tax_p = 0
            else: loss_p = 0; tax_p = theta * base
            g = 0.0
        e = ti - tax_e + dep - prin + sal - g
        p = tp - tax_p + dep + sal - g
        cfe.append(e); cfp.append(p)
        if verbose: print(y, round(ti / 1e6, 3), round(e / 1e6, 3), round(p / 1e6, 3))
    return dict(R=R / 1e6, C=C / 1e6, ebitda=(R - C) / 1e6, I=I / 1e6, eq=eq / 1e6, irr_e=irr(cfe) * 100, irr_p=irr(cfp) * 100, cfe=[round(x / 1e6, 3) for x in cfe], cfp=[round(x / 1e6, 3) for x in cfp],
                npv_e=sum(c / 1.12 ** i for i, c in enumerate(cfe)) / 1e6, npv_p=sum(c / 1.12 ** i for i, c in enumerate(cfp)) / 1e6)
if __name__ == '__main__':
    for tm in ('nocredit', 'credit', 'carry'):
        a = model(5, tax_mode=tm); b = model(7, tax_mode=tm); c = model(7, fare=30, tax_mode=tm)
        print(tm, '5 buses: %.1f / %.1f' % (a['irr_e'], a['irr_p']), '| 7 buses: %.1f / %.1f' % (b['irr_e'], b['irr_p']), '| 7 buses 30 THB: %.1f / %.1f' % (c['irr_e'], c['irr_p']), '| NPV5 %.1f %.1f' % (a['npv_e'], a['npv_p']))
    print(model(5)['cfe']); print(model(5, ridership=547500)['irr_e'])
