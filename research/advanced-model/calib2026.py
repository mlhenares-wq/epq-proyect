"""Calibrate the month-by-month oil model on what actually happened in 2026 (March-October).

Inputs, all from data/monthly_2026.csv:
  observed Brent (EIA monthly spot averages): Mar 103, Apr 117, May 107, Jun 85, Jul 84, Aug 91, Sep 114, Oct 124
  share of Hormuz oil lost each month = 1 - transits / pre-war transits (Jan-Feb average ~1,850 a month)
  Red Sea add-on from July: the Houthi blockade put part of the Saudi Yanbu rerouted barrels at risk
  IEA release: 400 mb agreed on 11 March, ~330 mb delivered by mid-October (so spread over ~7 months)
"""
import itertools
import numpy as np
import oil_dynamic as od

MONTHS = ["Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct"]
BRENT = [103, 117, 107, 85, 84, 91, 114, 124]
TRANSITS = [86, 149, 98, 321, 261, 36, 504, 650]           # October: midpoint of 550 and 750
PRE = (1746 + 1958) / 2
LOST = [1 - t / PRE for t in TRANSITS]
# Red Sea blockade (from July): share of the East-West pipeline's ~5 mb/d exposed, as extra lost Hormuz-equivalent
RED = [0, 0, 0, 0, 0.05, 0.10, 0.12, 0.12]

OLD_BASE = dict(F=20.0, Q=104.0, P0=71.4, bypass_max=6.5, bypass_tau=1.5, spare=1.0,
            stock_total_mb=330.0, stock_start=0, stock_months=7, inv_buffer_mbd=4.0,
            eps_d0=0.05, eps_d12=0.25, eps_s0=0.03, eps_s12=0.10, threat_prem=0.0, threat_decay=3.0)


REL = [330 / 7 / 30.4] * 7          # government stocks: ~330 mb over March-September (mb/d)
OBS_DRAW = 462                      # world observed stocks fell ~462 mb from the start of the war to October
GRID = list(itertools.product((0.5, 1, 2, 3),                 # bypass ramp time (months)
                              (0.2, 0.3, 0.45, 0.6, 0.8),     # longer-run demand elasticity
                              (400, 600, 800, 1000),          # usable commercial inventory (mb)
                              (0.2, 0.4, 0.6, 0.8, 0.95),     # share of the gap firms fill from stocks
                              (0.0, 0.25, 0.5, 0.75, 1.0)))   # scarcity-premium strength


def run(g, lost=None):
    tau, e12, S0, df, phi = g
    lost = lost or [min(1.0, a + b) for a, b in zip(LOST, RED)]
    return od.simulate_stock(F=20.0, lost_path=lost, Q=104.0, P0=71.4, bypass_max=6.5, bypass_tau=tau, spare=1.0,
                             release_path=REL, S0=S0, draw_frac=df, eps_d0=0.05, eps_d12=e12, eps_s0=0.03,
                             eps_s12=0.10, phi=phi)


def price_err(sim, idx):
    return float(np.sqrt(np.mean([(np.log(sim[i]["price"]) - np.log(BRENT[i])) ** 2 for i in idx])))


def total_draw(sim):
    return sum(s["draw"] * 30.4 for s in sim) + sum(REL) * 30.4


def fit(stock_weight=1.0):
    """Minimise price error plus (optionally) the miss on the observed 462 mb stock draw."""
    obj = lambda g: price_err(run(g), range(8)) + stock_weight * abs(total_draw(run(g)) - OBS_DRAW) / OBS_DRAW
    g = min(GRID, key=obj)
    sim = run(g)
    naive = float(np.sqrt(np.mean([(np.log(BRENT[0]) - np.log(o)) ** 2 for o in BRENT])))
    return dict(rmse_log=price_err(sim, range(8)), rmse_naive_flat=naive, stock_draw_model=round(total_draw(sim)),
                stock_draw_observed=OBS_DRAW,
                params=dict(zip(("bypass_tau", "eps_d12", "S0", "draw_frac", "phi"), g)),
                path=[dict(month=m, observed=o, model=round(s["price"], 1), lost_share=round(l, 2),
                           net_mbd=round(s["net"], 2), stock_left=round(s["stock"])) for m, o, s, l in
                      zip(MONTHS, BRENT, sim, LOST)])


def holdout(stock_weight=1.0):
    """Fit on March-June only, then forecast July-October (out of sample). The stock target is not used
    here, because the 462 mb figure is only known in October."""
    g = min(GRID, key=lambda g: price_err(run(g), range(4)))
    sim = run(g)
    naive = float(np.sqrt(np.mean([(np.log(BRENT[3]) - np.log(BRENT[i])) ** 2 for i in range(4, 8)])))
    return dict(rmse_out=price_err(sim, range(4, 8)), rmse_naive_last=naive,
                forecast=[dict(month=MONTHS[i], observed=BRENT[i], model=round(sim[i]["price"], 1)) for i in range(4, 8)])


if __name__ == "__main__":
    import json
    print(json.dumps(fit(0.0), indent=0)); print(json.dumps(fit(1.0), indent=0)); print(json.dumps(holdout(), indent=0))
