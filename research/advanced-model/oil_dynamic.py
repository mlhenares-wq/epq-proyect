"""Month-by-month oil-market simulation of a chokepoint disruption.

Each month the model works out:
  gross loss  = flow x share lost that month
  offsets     = bypass pipelines (ramping up), emergency stock releases (on a schedule),
                spare capacity outside the region, and commercial inventory draws
  price       = P0 x exp( net shortfall / (Q x (demand elasticity + supply elasticity)) ) x threat premium
Elasticities grow over time, because people and firms adjust more after a few months
(short-run ~0.05-0.35 for demand; longer-run larger).
"""
import numpy as np


def simulate(F, lost_path, Q, P0, bypass_max, bypass_tau, spare, stock_total_mb, stock_start, stock_months,
             inv_buffer_mbd, eps_d0, eps_d12, eps_s0, eps_s12, threat_prem=0.0, threat_decay=3.0):
    months = len(lost_path)
    out = []
    for m in range(months):
        t = m + 0.5
        bypass = bypass_max * (1 - np.exp(-t / bypass_tau))
        stocks = stock_total_mb / (stock_months * 30.4) if stock_start <= m < stock_start + stock_months else 0.0
        inv = inv_buffer_mbd * np.exp(-t / 2.0)            # commercial stocks cushion the first months
        gross = F * lost_path[m]
        net = max(0.0, gross - bypass - spare - stocks - inv)
        w = 1 - np.exp(-t / 6.0)
        eps = (eps_d0 + (eps_d12 - eps_d0) * w) + (eps_s0 + (eps_s12 - eps_s0) * w)
        prem = threat_prem * np.exp(-m / threat_decay)
        price = P0 * np.exp(net / Q / eps) * (1 + prem)
        out.append(dict(month=m, gross=gross, bypass=bypass, stocks=stocks, inventory=inv, net=net, price=price))
    return out


def fit_2026(observed, base):
    """Grid-search the two least-known parameters (bypass ramp time, longer-run demand elasticity)
    to match observed monthly Brent prices; returns the best fit and its error."""
    best = None
    for tau in (0.5, 1, 1.5, 2, 3, 4):
        for e12 in (0.15, 0.2, 0.25, 0.3, 0.35, 0.45, 0.6):
            sim = simulate(**{**base, "bypass_tau": tau, "eps_d12": e12})
            n = min(len(observed), len(sim))
            err = np.sqrt(np.mean([(np.log(sim[i]["price"]) - np.log(observed[i])) ** 2 for i in range(n)]))
            if best is None or err < best[0]:
                best = (err, tau, e12, sim)
    return best


def simulate_stock(F, lost_path, Q, P0, bypass_max, bypass_tau, spare, release_path, S0, draw_frac,
                   eps_d0, eps_d12, eps_s0, eps_s12, phi):
    """v2: commercial inventories are a finite stock S (million barrels) that the market draws on.
    Each month firms draw a fraction of the remaining shortfall from S (never more than S holds).
    As S runs down, a scarcity premium exp(phi x (1 - S/S0)) appears: the storage-economics result that
    prices become far more sensitive when buffers are thin (convenience yield)."""
    S = S0
    out = []
    for m, lost in enumerate(lost_path):
        t = m + 0.5
        bypass = bypass_max * (1 - np.exp(-t / bypass_tau))
        rel = release_path[m] if m < len(release_path) else 0.0          # mb/d from government stocks
        gap = max(0.0, F * lost - bypass - spare - rel)
        draw = min(draw_frac * gap, S / 30.4)                              # mb/d drawn from commercial stock
        S -= draw * 30.4
        net = gap - draw
        w = 1 - np.exp(-t / 6.0)
        eps = (eps_d0 + (eps_d12 - eps_d0) * w) + (eps_s0 + (eps_s12 - eps_s0) * w)
        price = P0 * np.exp(net / Q / eps) * np.exp(phi * (1 - S / S0))
        out.append(dict(month=m, gap=gap, release=rel, draw=draw, stock=S, net=net, price=price))
    return out
