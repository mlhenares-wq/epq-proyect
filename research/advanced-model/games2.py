"""Coercion game v2: actor parameters are built from observable indicators, and the weights that turn
indicators into payoffs are FITTED to past episodes. Leave-one-out cross-validation then predicts
each episode with weights fitted only on the others, which makes the test genuinely out of sample.

Observable indicators (0-1), coded from data available before each episode:
  conflict   : 0 = peace, 0.5 = low-intensity conflict or crisis, 1 = the actor is at war
  cap        : physical capacity to close the route (1 = a littoral state's navy/missiles/mines able to
               halt traffic; 0.3 = missiles/drones able to hit ships but not hold the route; 0 = small boats)
  dep        : the actor's own dependence on the route = share of its exports passing through it,
               discounted if those exports are already blocked by war or blockade
  stake      : the coalition's stake = the route's share of world oil and seaborne trade (scaled 0-1)
  resist     : how costly enforcement is for outsiders (great-power backing, terrain, missile threat)
  loot       : direct financial gain from attacks (ransoms, theft) relative to local income
"""
import itertools
import numpy as np

EPIS = [
    # name,                         actual,  conflict cap  dep   stake resist loot  notes on the indicators
    ("Egypt, Suez 1956",             "close",  1.0, 1.0, 0.30, 0.6, 0.8, 0.0),   # tolls ~ main revenue; USSR/US opposed invasion
    ("Egypt, Suez 1967",             "close",  1.0, 1.0, 0.20, 0.4, 0.9, 0.0),   # Six-Day War; Israel on east bank
    ("Iran, Tanker War 1984-88",     "harass", 1.0, 0.6, 0.90, 0.5, 0.4, 0.0),   # Iran's oil exported via Kharg/Hormuz
    ("Iraq, Tanker War 1984-88",     "harass", 1.0, 0.3, 0.20, 0.5, 0.3, 0.0),   # Iraq exported by pipeline; air strikes on tankers
    ("Iran, Gulf tankers 2019",      "harass", 0.5, 0.8, 0.60, 0.9, 0.5, 0.0),   # sanctions cut but not ended exports
    ("Iran, Hormuz 2026",            "close",  1.0, 0.8, 0.10, 0.9, 0.9, 0.0),   # at war; own exports already disrupted
    ("Houthis, Red Sea 2023-24",     "harass", 1.0, 0.3, 0.00, 0.6, 0.7, 0.0),
    ("Houthis after 2025 US truce",  "none",   0.5, 0.3, 0.00, 0.6, 0.7, 0.0),
    ("Pirates, Malacca 2000",        "harass", 0.5, 0.0, 0.00, 0.8, 0.2, 0.8),
    ("Pirates, Malacca 2008",        "none",   0.0, 0.0, 0.00, 0.8, 0.1, 0.3),
    ("Pirates, Somalia 2009",        "harass", 1.0, 0.0, 0.00, 0.6, 0.3, 1.0),
    ("Robbers, Singapore St. 2025",  "harass", 0.0, 0.0, 0.00, 0.8, 0.1, 0.5),
    ("Robbers, Singapore St. 2026",  "none",   0.0, 0.0, 0.00, 0.8, 0.1, 0.2),
    ("Panama, 1989 US invasion",     "none",   1.0, 0.2, 0.90, 0.3, 0.1, 0.0),   # canal kept open
    ("China, Taiwan exercises 2022", "none",   0.5, 1.0, 0.70, 0.9, 0.9, 0.0),   # drills, no closure
]
ACTIONS = ("none", "harass", "close")


def utilities(x, w):
    conflict, cap, dep, stake, resist, loot = x
    wG, wD, wE, wL = w
    p_enf = np.clip(stake * (1 - resist), 0, 1)          # coalition enforces if stakes high and resistance low
    U_h = wG * conflict + wL * loot - 0.3 * wD * dep - wE * p_enf * 0.6
    U_c = wG * conflict * cap * 1.5 - wD * dep - wE * p_enf - (1 - cap) * 1.0
    return np.array([0.0, U_h, U_c])


def probs(x, w, temp=0.15):
    U = utilities(x, w)
    e = np.exp((U - U.max()) / temp)
    return e / e.sum()                                      # quantal-response (logit) equilibrium choice


def loglik(eps, w):
    return sum(np.log(probs(e[2:], w)[ACTIONS.index(e[1])] + 1e-9) for e in eps)


GRID = [np.array(w) for w in itertools.product((0.25, 0.5, 0.75, 1.0, 1.5), repeat=4)]


def fit(eps):
    return max(GRID, key=lambda w: loglik(eps, w))


def loo():
    rows = []
    for i, e in enumerate(EPIS):
        w = fit(EPIS[:i] + EPIS[i + 1:])
        p = probs(e[2:], w)
        rows.append(dict(episode=e[0], actual=e[1], predicted=ACTIONS[int(p.argmax())],
                         p_actual=float(p[ACTIONS.index(e[1])]), weights=w.tolist()))
    acc = np.mean([r["predicted"] == r["actual"] for r in rows])
    logscore = np.mean([np.log(r["p_actual"]) for r in rows])
    base = np.log(1 / 3)
    return rows, float(acc), float(logscore), float(base)


def forecast_2027():
    """Actors' choices for 2027 under current indicators (fitted on all episodes)."""
    w = fit(EPIS)
    cases = {
        "Iran, Hormuz 2027 (war continues)": (1.0, 0.8, 0.10, 0.9, 0.9, 0.0),
        "Iran, Hormuz 2027 (ceasefire)": (0.5, 0.8, 0.60, 0.9, 0.9, 0.0),
        "Houthis, Red Sea 2027": (1.0, 0.3, 0.00, 0.6, 0.7, 0.0),
        "Robbers, Singapore/Malacca 2027": (0.0, 0.0, 0.00, 0.8, 0.1, 0.3),
    }
    return {k: dict(zip(ACTIONS, probs(v, w).round(3).tolist())) for k, v in cases.items()}, w.tolist()
