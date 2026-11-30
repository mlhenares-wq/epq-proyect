"""Game-theory modules of the CIRM.

1. Coercion game (sequential, solved by backward induction): a disrupter chooses
   none / harass / close; a coalition then chooses whether to enforce.
2. Inspection game (simultaneous, mixed strategies): patrols against pirates.
3. Route-choice equilibrium: shipowners choose to transit or divert.
"""
import numpy as np

RNG = np.random.default_rng(7)

# ------------------------------------------------------------------ 1. coercion game
# Actor parameters on 0-1 scales, set from structural facts known BEFORE each episode
# (dependence on the route, military capability, what the actor wanted), not from the outcome.
#   G_h, G_c : political or financial gain from harassment / closure
#   cap_c    : capability to close the route physically
#   D        : the actor's own dependence on the route (its own trade through it)
#   B, C     : the coalition's benefit from reopening and its cost of enforcing (war risk)
#   K_h, K_c : cost to the actor if the coalition enforces
EPISODES = [
    # name,                       actual,   G_h  G_c  cap  D    B    C    K_h  K_c
    ("Egypt, Suez 1956",           "close",  0.3, 0.8, 1.0, 0.4, 0.7, 0.8, 0.3, 0.6),
    ("Egypt, Suez 1967",           "close",  0.3, 0.7, 1.0, 0.3, 0.5, 0.9, 0.3, 0.5),
    ("Iran, Tanker War 1984-88",   "harass", 0.5, 0.7, 0.6, 0.9, 0.7, 0.3, 0.3, 0.9),
    ("Iran, Gulf tankers 2019",    "harass", 0.4, 0.6, 0.7, 0.7, 0.7, 0.5, 0.2, 0.9),
    ("Iran, Hormuz 2026",          "close",  0.4, 0.9, 0.8, 0.1, 0.8, 0.9, 0.2, 0.4),
    ("Houthis, Red Sea 2023-24",   "harass", 0.8, 0.6, 0.2, 0.0, 0.6, 0.6, 0.3, 0.7),
    ("Houthis after 2025 US truce", "none",  0.3, 0.4, 0.2, 0.0, 0.7, 0.4, 0.8, 0.9),
    ("Pirates, Malacca 2000",      "harass", 0.5, 0.0, 0.0, 0.0, 0.3, 0.6, 0.3, 0.9),
    ("Pirates, Malacca 2008",      "none",   0.2, 0.0, 0.0, 0.0, 0.6, 0.2, 0.6, 0.9),
    ("Pirates, Somalia 2009",      "harass", 0.8, 0.0, 0.0, 0.0, 0.6, 0.5, 0.3, 0.9),
    ("Robbers, Singapore St. 2025", "harass", 0.3, 0.0, 0.0, 0.0, 0.4, 0.5, 0.2, 0.9),
    ("Robbers, Singapore St. 2026", "none",   0.2, 0.0, 0.0, 0.0, 0.7, 0.2, 0.7, 0.9),
]
ACTIONS = ("none", "harass", "close")


def coercion_game(G_h, G_c, cap, D, B, C, K_h, K_c, n=20000, noise=0.15, rng=RNG):
    """Backward induction with uncertainty: each parameter is perturbed by +/- noise.
    Coalition enforces after an action if its benefit from reopening exceeds its cost
    (closure raises the benefit; harassment gives half the benefit).
    The actor then picks the action with the highest expected payoff.
    Returns the probability of each action and the coalition's enforcement probability."""
    def j(x):
        return np.clip(x + rng.uniform(-noise, noise, n), 0, 1)
    G_h, G_c, cap, D, B, C, K_h, K_c = map(j, (G_h, G_c, cap, D, B, C, K_h, K_c))
    enf_close = (B > C).astype(float)
    enf_harass = (0.5 * B > 0.5 * C * 0.6).astype(float)     # harassment is cheaper to contest
    U = np.vstack([
        np.zeros(n),
        G_h - 0.2 * D - enf_harass * K_h,
        cap * G_c - D - enf_close * K_c - (1 - cap) * 0.5,  # failed closure attempts are costly
    ])
    choice = U.argmax(axis=0)
    probs = {a: float(np.mean(choice == i)) for i, a in enumerate(ACTIONS)}
    return probs, float(enf_close.mean())


def backtest_coercion():
    rows, hits = [], 0
    for name, actual, *par in EPISODES:
        probs, p_enf = coercion_game(*par)
        pred = max(probs, key=probs.get)
        hits += pred == actual
        rows.append(dict(episode=name, actual=actual, predicted=pred,
                         p_actual=probs[actual], probs=probs, p_enforce=p_enf))
    brier = np.mean([sum((r["probs"][a] - (a == r["actual"])) ** 2 for a in ACTIONS) for r in rows])
    return rows, hits / len(rows), float(brier)


# ------------------------------------------------------------------ 2. inspection game
def inspection_equilibrium(g, f, c, b, L):
    """Pirate gains g from attacking, pays fine/punishment f if caught; patrol costs c,
    catching a pirate is worth b to the coalition, an unpunished attack costs it L.
    Mixed-strategy Nash equilibrium:
        patrol probability   i* = g / (g + f)      (makes the pirate indifferent)
        attack probability   v* = c / (b + L)      (makes the coalition indifferent)
    Note the classic paradox: harsher punishment f lowers patrolling, not attacks;
    attacks fall only if patrolling gets cheaper (c) or catching pays more (b)."""
    i = g / (g + f)
    v = min(1.0, c / (b + L))
    return i, v


def inspection_scenarios():
    base = dict(g=1.0, f=1.0, c=0.6, b=0.4, L=1.0)
    out = {"Baseline (weak cooperation, 2000)": inspection_equilibrium(**base)}
    out["Harsher punishment only (f x3)"] = inspection_equilibrium(**{**base, "f": 3.0})
    out["Information sharing (c -40%)"] = inspection_equilibrium(**{**base, "c": 0.36})
    out["Joint patrols + arrests (b x2.5)"] = inspection_equilibrium(**{**base, "b": 1.0})
    out["Both (ReCAAP + patrols)"] = inspection_equilibrium(**{**base, "c": 0.36, "b": 1.0})
    return out


# ------------------------------------------------------------------ 3. route-choice equilibrium
def divert_share(h, lga, premium_pct, days, rho, n=50000, rng=RNG):
    """Share of shipowners who divert. Each ship compares the expected cost of transiting
    (premium + attack probability x loss given attack x risk/crew-safety weight rho)
    with the cost of the detour (days x daily cost). Ship and cargo values are spread
    log-normally, so the answer is a share, not all-or-nothing."""
    hull = np.exp(rng.normal(np.log(60e6), 0.5, n))
    cargo = np.exp(rng.normal(np.log(300e6), 1.0, n))
    daily = 50_000 + cargo * 0.0005                         # running cost + cargo time cost per day
    transit_cost = premium_pct / 100 * hull + h * lga * (hull + cargo) * (1 + rho)
    detour_cost = days * daily
    return float(np.mean(transit_cost > detour_cost))


def calibrate_rho(target=0.5, h=0.0076, lga=0.3, premium=1.0, days=12):
    """Find the crew-safety / risk-aversion weight that reproduces the Red Sea diversion."""
    lo, hi = 0.0, 200.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if divert_share(h, lga, premium, days, mid) < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2
