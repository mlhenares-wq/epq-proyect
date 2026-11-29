"""Chokepoint Integrated Risk Model (CIRM).

Risk = probability of disruption x economic loss if disrupted, with loss built from five channels
(oil supply, rerouting delay, freight, insurance, lost trade and ships) and expressed as a share
of world GDP so that eras can be compared. Uncertainty is propagated by Monte Carlo simulation.
"""
import numpy as np
from params import GLOBAL, PERIODS, OUTLOOK, HISTORY, HISTORY_START, COUNTRIES

RNG = np.random.default_rng(2026)


# ---------------------------------------------------------------- sampling
def draw(spec, n, rng=RNG):
    if spec is None:
        return np.zeros(n)
    kind = spec[0]
    if kind == "const":
        return np.full(n, float(spec[1]))
    if kind == "uni":
        return rng.uniform(spec[1], spec[2], n)
    if kind == "tri":
        lo, mode, hi = spec[1:]
        if hi == lo:
            return np.full(n, float(lo))
        return rng.triangular(lo, mode, hi, n)
    if kind == "logu":
        return np.exp(rng.uniform(np.log(spec[1]), np.log(spec[2]), n))
    raise ValueError(spec)


def sample_period(p, n, rng=RNG):
    s = {k: draw(v, n, rng) for k, v in GLOBAL.items()}
    for k, v in p.items():
        if isinstance(v, tuple):
            s[k] = draw(v, n, rng)
    return s


# ---------------------------------------------------------------- hazard (likelihood)
def hazard_posterior(attacks, transits, a0=0.5, b0=1000.0, rng=RNG):
    """Gamma-Poisson posterior for the attack rate per transit (Jeffreys-like weak prior).
    attacks and transits may be arrays of draws (input uncertainty); returns posterior draws."""
    return rng.gamma(a0 + attacks, 1.0 / (b0 + transits))


def markov_posterior(chokepoint, n=20000, rng=RNG, end=2026):
    """Two-state Markov chain fitted to the disruption history with Beta(1,1) priors.
    Returns draws of onset probability p01 and persistence p11."""
    years = set(HISTORY[chokepoint])
    n01 = n00 = n11 = n10 = 0
    for y in range(HISTORY_START, end):
        a, b = y in years, (y + 1) in years
        if not a and b: n01 += 1
        elif not a and not b: n00 += 1
        elif a and b: n11 += 1
        else: n10 += 1
    p01 = rng.beta(1 + n01, 1 + n00, n)
    p11 = rng.beta(1 + n11, 1 + n10, n)
    counts = dict(onsets=n01, calm=n00, persist=n11, ends=n10)
    return p01, p11, counts


# ---------------------------------------------------------------- loss channels
def losses(s, closure=None):
    """Annual economic loss in a disrupted year, by channel, as % of world GDP (arrays)."""
    gdp = s["gdp"]
    # 1. oil supply channel: net shortfall after bypass pipelines, spare capacity and stock releases
    gross = s["F"] * s["lost"]
    net = np.maximum(0.0, gross - s["bypass"] - s["spare"] - s["stocks"])
    dP = np.minimum(3.0, (net / s["oil"]) / (s["eps_d"] + s["eps_s"]))      # fractional price rise
    oil = s["eta"] * (dP * 100.0) * s["dur"]                                  # % of world GDP
    # 2. rerouting delay and 3. freight on diverted/affected trade (US$ tn)
    delay = s["V"] * s["divert"] * s["days"] * s["c_day"] * s["dur"]
    freight = s["V"] * s["freight_share"] * s["frise"] * s["dur"]
    # tanker freight on the oil that still flows
    oil_value = s["F"] * (1 - s["lost"]) * 365 * s["p0"] * (1 + dP) / 1e6     # US$ tn a year
    tfreight = oil_value * s["oil_freight_share"] * s["tfrise"] * s["dur"]
    # 4. insurance: war-risk premium x hull value x transits (or a cost per trip for piracy listings)
    if "trip_cost" in s:
        insur = s["trip_cost"] * s["transits"] * s["applic"] * s["listed_share"] / 1e12
    else:
        insur = s["premium"] / 100 * s["hull"] * 1e6 * s["transits"] * s["applic"] * s["dur"] / 1e12
    # 5. lost non-oil trade (value added) and lost ships / theft
    lost_trade = s["Vnon"] * s["lost"] * s["va"] * s["dur"]
    ships = s["lost_ships"] * s["hull"] * 1e6 / 1e12
    theft = s.get("theft", 0) * s.get("attacks_eff", 0) / 1e12
    # 6. LNG: share of world LNG through the strait lost -> LNG price rise -> deadweight loss on LNG trade
    lng = 0.0
    if "lng_share" in s:
        dPg = np.minimum(2.0, s["lng_share"] * s["lost"] / s["eps_g"])
        lng = s["dw"] * s["lng_trade"] * dPg * s["dur"]
    # 7. lives: seafarers killed a year x value of a statistical life (US$ million)
    lives = s.get("deaths", 0) * s["vsl"] * 1e6 / 1e12
    out = dict(oil=oil, delay=delay / gdp * 100, freight=(freight + tfreight) / gdp * 100,
               insurance=insur / gdp * 100, lost_trade=lost_trade / gdp * 100,
               ships_theft=(ships + theft) / gdp * 100, lng=lng / gdp * 100, lives=lives / gdp * 100)
    if closure is not None:   # Malacca closure scenario adds a rerouting loss
        cdelay = closure["V"] * closure["divert"] * closure["days"] * s["c_day"] * closure["dur"]
        cfreight = closure["V"] * s["freight_share"] * closure["frise"] * closure["dur"]
        out["closure"] = (cdelay + cfreight) / gdp * 100
    total = sum(out.values())
    return total, out, dP


def period_sample(key, n=20000, rng=RNG, counterfactual=False, override=None):
    p = dict(PERIODS[key])
    if override:
        p.update(override)
    s = sample_period(p, n, rng)
    s["attacks_eff"] = s.get("attacks", np.zeros(n))
    if counterfactual:                       # switch off the multilateral mechanisms
        c = p.get("coop", {})
        if c.get("stocks") == "zero":
            s["stocks"] = np.zeros(n)
        if "escort_lost" in c:
            s["lost"] = np.minimum(1.0, s["lost"] + draw(c["escort_lost"], n, rng))
        if "premium_backstop" in c:
            s["premium"] = s["premium"] * draw(c["premium_backstop"], n, rng)
        if "escort_divert" in c:
            s["divert"] = np.minimum(1.0, s["divert"] + draw(c["escort_divert"], n, rng))
        if "escort_sink" in c:
            s["lost_ships"] = s["lost_ships"] * draw(c["escort_sink"], n, rng)
        if "strike_premium" in c:            # no strikes -> lower premium
            s["premium"] = s["premium"] / draw(c["strike_premium"], n, rng)
        if "relist" in c:
            s["listed_share"] = draw(c["relist"], n, rng)
        if "attack_mult" in c:
            s["attacks_eff"] = s["attacks_eff"] * draw(c["attack_mult"], n, rng)
    return p, s


# ---------------------------------------------------------------- scoring
def score(x_pct):
    """0-100 score on a log scale: 0.0000001% of world GDP (about US$0.1m today) -> 0, 1% -> 100."""
    return np.clip((np.log10(np.maximum(x_pct, 1e-12)) + 7.0) / 7.0, 0, 1) * 100


def band(sc):
    return ("Very low" if sc < 20 else "Low" if sc < 40 else "Moderate" if sc < 60
            else "High" if sc < 80 else "Very high")


def summarise(x):
    return dict(median=float(np.median(x)), p05=float(np.percentile(x, 5)),
                p95=float(np.percentile(x, 95)), mean=float(np.mean(x)))


def risk_score(loss_pct):
    """Composite score: 75% expected loss, 25% tail (CVaR at 95%)."""
    tail = np.mean(np.sort(loss_pct)[int(0.95 * len(loss_pct)):])
    return 0.75 * score(np.mean(loss_pct)) + 0.25 * score(tail), float(tail)


# ---------------------------------------------------------------- variance-based sensitivity (Sobol)
def sobol(key, names, n=4096, rng=RNG):
    """First-order and total Sobol indices (Saltelli 2010 / Jansen estimators) of the annual loss."""
    p = PERIODS[key]
    A = sample_period(p, n, rng); B = sample_period(p, n, rng)
    for X in (A, B):
        X["attacks_eff"] = X.get("attacks", np.zeros(n))
    fA = losses(A)[0]; fB = losses(B)[0]
    var = np.var(np.concatenate([fA, fB]))
    res = {}
    for k in names:
        ABk = {kk: (B[kk] if kk == k else A[kk]) for kk in A}
        fABk = losses(ABk)[0]
        S1 = np.mean(fB * (fABk - fA)) / var
        ST = 0.5 * np.mean((fA - fABk) ** 2) / var
        res[k] = (float(S1), float(ST))
    return res


# ---------------------------------------------------------------- country split
def country_split(total_pct, gdp_tn, kind):
    """Distribute a world loss to countries. Oil shocks by net imports and physical exposure;
    trade shocks by share of the route's trade. Returns % of each country's own GDP."""
    rows = {}
    if kind == "Hormuz":
        w = {c: max(v[1], 0) * 0.6 + v[2] * 10 * 0.4 for c, v in COUNTRIES.items()}
    elif kind == "Malacca":
        w = {c: max(v[1], 0) * 0.5 + v[3] * 10 * 0.5 for c, v in COUNTRIES.items()}
    else:
        w = {c: v[4] for c, v in COUNTRIES.items()}
    tot_w = sum(w.values())
    world_loss_tn = total_pct / 100 * gdp_tn
    for c, v in COUNTRIES.items():
        share = w[c] / tot_w
        rows[c] = dict(share=share, loss_tn=world_loss_tn * share,
                       pct_own_gdp=world_loss_tn * share / v[0] * 100)
    return rows
