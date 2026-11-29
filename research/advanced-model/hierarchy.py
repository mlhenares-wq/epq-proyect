"""Hierarchical Bayesian model of disruption across many chokepoints (panel 1950-2026).

For chokepoint c in year t (state s = 1 if disrupted):
    P(s_t = 1 | s_{t-1} = 0) = logistic(a + u_c + b * war_ct)        onset
    P(s_t = 1 | s_{t-1} = 1) = logistic(g + d * war_ct)              persistence
    u_c ~ Normal(0, sigma^2)   (partial pooling: each strait borrows strength from the others)
Priors: a, g ~ N(0, 3^2); b, d ~ N(0, 2^2); log sigma ~ N(0, 1).
Sampled with a random-walk Metropolis algorithm. A rolling-origin back-test refits the model on
years before t and scores its forecast for year t (Brier score).
"""
import numpy as np

# Armed conflict involving a littoral state of the chokepoint (or fighting at sea there), by year.
# Coded from the UCDP/PRIO armed-conflict record and standard histories (est.; check before citing).
WAR = {
    "Hormuz": list(range(1980, 1989)) + [1990, 1991, 2003, 2025, 2026],
    "Bab el-Mandeb": list(range(1962, 1971)) + [1994] + list(range(1998, 2001)) + list(range(2015, 2027)),
    "Suez": [1956] + list(range(1967, 1971)) + [1973] + list(range(2023, 2027)),
    "Malacca": list(range(1963, 1967)) + list(range(1976, 2006)),
    "Singapore": list(range(1963, 1967)),
    "Panama": [1989],
    "Turkish Straits": [1974] + list(range(2022, 2027)),
    "Gibraltar": [],
    "Dover": [],
    "Danish Straits": [],
    "Taiwan": [1954, 1955, 1958],
    "Lombok/Sunda": list(range(1975, 2000)),
}


def logistic(x):
    return 1 / (1 + np.exp(-x))


def build_panel(disrupted, start=1950, end=2026):
    """disrupted: dict chokepoint -> set of years disrupted. Returns arrays for the transitions."""
    names = list(WAR)
    rows = []
    for ci, c in enumerate(names):
        d = disrupted.get(c, set()); w = set(WAR[c])
        for t in range(start + 1, end + 1):
            rows.append((ci, t, int((t - 1) in d), int(t in d), int(t in w)))
    a = np.array(rows)
    return names, dict(c=a[:, 0], t=a[:, 1], prev=a[:, 2], y=a[:, 3], war=a[:, 4])


def loglik(theta, P, nC):
    a, b, g, d, ls = theta[:5]; u = theta[5:5 + nC]
    on = P["prev"] == 0
    p = np.where(on, logistic(a + u[P["c"]] + b * P["war"]), logistic(g + d * P["war"]))
    p = np.clip(p, 1e-9, 1 - 1e-9)
    ll = np.sum(P["y"] * np.log(p) + (1 - P["y"]) * np.log(1 - p))
    sig = np.exp(ls)
    lp = (-0.5 * (a / 3) ** 2 - 0.5 * (g / 3) ** 2 - 0.5 * (b / 2) ** 2 - 0.5 * (d / 2) ** 2
          - 0.5 * ls ** 2 - nC * ls - 0.5 * np.sum((u / sig) ** 2))
    return ll + lp


def fit(P, nC, iters=12000, burn=4000, seed=0):
    rng = np.random.default_rng(seed)
    th = np.zeros(5 + nC); th[0] = -4; th[2] = 1.5
    cur = loglik(th, P, nC); keep = []
    step = np.full(5 + nC, 0.25)
    acc = 0
    for i in range(iters):
        prop = th + rng.normal(0, step)
        new = loglik(prop, P, nC)
        if np.log(rng.uniform()) < new - cur:
            th, cur = prop, new; acc += 1
        if i >= burn and i % 4 == 0:
            keep.append(th.copy())
    return np.array(keep), acc / iters


def predict(samples, ci, prev, war):
    a, b, g, d = samples[:, 0], samples[:, 1], samples[:, 2], samples[:, 3]
    u = samples[:, 5 + ci]
    return logistic(a + u + b * war) if prev == 0 else logistic(g + d * war)


def rolling_backtest(disrupted, first=1980, last=2026, iters=6000):
    """Refit on years < t, forecast year t for every chokepoint; compare with two simpler forecasts."""
    names, Pall = build_panel(disrupted)
    nC = len(names)
    rec = []
    for t in range(first, last + 1):
        m = Pall["t"] < t
        P = {k: v[m] for k, v in Pall.items()}
        S, _ = fit(P, nC, iters=iters, burn=2000, seed=t)
        # climatology: overall share of disrupted chokepoint-years before t
        clim = P["y"].mean()
        for ci, c in enumerate(names):
            j = np.where((Pall["t"] == t) & (Pall["c"] == ci))[0][0]
            prev, war, y = Pall["prev"][j], Pall["war"][j], Pall["y"][j]
            p_h = float(predict(S, ci, prev, war).mean())
            # simple per-chokepoint Markov chain without covariates (Beta(1,1))
            mc = (P["c"] == ci) & (P["prev"] == prev)
            p_m = (P["y"][mc].sum() + 1) / (mc.sum() + 2)
            rec.append(dict(year=t, chokepoint=c, y=int(y), p_hier=p_h, p_markov=float(p_m), p_clim=float(clim)))
    br = {k: float(np.mean([(r[k] - r["y"]) ** 2 for r in rec])) for k in ("p_hier", "p_markov", "p_clim")}
    onset = [r for r in rec if r["y"] == 1]
    return rec, br
