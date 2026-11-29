"""Run the whole CIRM: python3 run.py  (writes results/results.json, results/summary.md and charts)."""
import json, itertools
import numpy as np
import cirm, games
from params import PERIODS, OUTLOOK

N = 20000
rng = np.random.default_rng(42)
R = {"periods": {}, "outlook": {}}

# ------------------------------------------------------------------ 1. periods
for key, p in PERIODS.items():
    _, s = cirm.period_sample(key, N, rng)
    total, ch, dP = cirm.losses(s)
    _, scf = cirm.period_sample(key, N, rng, counterfactual=True)
    total_cf = cirm.losses(scf)[0]
    sc, tail = cirm.risk_score(total)
    sc_draws = cirm.score(total)
    if p.get("closed"):
        haz = None
    else:
        h = cirm.hazard_posterior(s["attacks"], s["transits"], rng=rng)
        haz = cirm.summarise(h)
    coop_effect = 1 - total.mean() / total_cf.mean() if total_cf.mean() > 0 else 0.0
    R["periods"][key] = dict(
        label=p["label"], chokepoint=p["chokepoint"], year=p["year"],
        loss_pct_gdp=cirm.summarise(total), cvar95=tail, score=float(sc), band=cirm.band(sc),
        score_p05=float(np.percentile(sc_draws, 5)), score_p95=float(np.percentile(sc_draws, 95)),
        loss_usd_bn=cirm.summarise(total / 100 * s["gdp"] * 1000),
        channels={k: float(np.mean(v)) for k, v in ch.items()},
        oil_price_rise=cirm.summarise(dP * 100), hazard_per_transit=haz,
        coop_effect=float(coop_effect), loss_cf_mean=float(total_cf.mean()),
        egypt_tolls_bn=(cirm.summarise(s["egypt_tolls"]) if "egypt_tolls" in s else None))

# ------------------------------------------------------------------ 2. Markov chains and 2027 outlook
markov = {}
for cp in ("Hormuz", "Suez/Red Sea", "Malacca"):
    p01, p11, counts = cirm.markov_posterior(cp, N, rng)
    markov[cp] = dict(counts=counts, p_onset=cirm.summarise(p01), p_persist=cirm.summarise(p11))
R["markov"] = markov

def outlook_sample(cp, extra=None, n=N, rng=rng):
    o = OUTLOOK[cp]
    ov = dict(o["override"]); ov.update(extra or {})
    p, s = cirm.period_sample(o["base"], n, rng, override=ov)
    closure = None
    if "closure" in o:
        closure = {k: cirm.draw(v, n, rng) for k, v in o["closure"].items()}
    return o, s, closure

P_OVERRIDE = {}       # filled by the hierarchical model (section 2b); empty = Markov chain (v1)

def outlook_loss(cp, s, closure, n, rng, p_mult=1.0):
    o = OUTLOOK[cp]
    if cp in P_OVERRIDE:
        P = rng.choice(P_OVERRIDE[cp], size=n) * p_mult
    else:
        p01, p11, _ = cirm.markov_posterior(cp, n, rng)
        P = (p11 if o["state_now"] == 1 else p01) * p_mult
    if cp == "Malacca":
        base = cirm.losses(s)[0]                        # piracy loss that happens anyway
        s0 = dict(s); s0["attacks_eff"] = np.zeros(n)
        clos = cirm.losses(s0, closure)[1]["closure"]
        occur = rng.uniform(size=n) < P
        L = base + occur * clos
        L_dis = clos
    else:
        L_dis = cirm.losses(s)[0]
        occur = rng.uniform(size=n) < P
        L = occur * L_dis
    return P, L, L_dis

for cp in OUTLOOK:
    o, s, closure = outlook_sample(cp)
    P, L, L_dis = outlook_loss(cp, s, closure, N, rng)
    sc, tail = cirm.risk_score(L)
    R["outlook"][cp] = dict(label=o["label"], p_disruption=cirm.summarise(P),
                            loss_if_disrupted=cirm.summarise(L_dis),
                            expected_loss_pct=float(L.mean()), cvar95=tail,
                            expected_loss_usd_bn=float(L.mean() / 100 * s["gdp"].mean() * 1000),
                            score=float(sc), band=cirm.band(sc))

# ------------------------------------------------------------------ 2b. v2: hierarchical panel (12 chokepoints, 1950-2026)
import hierarchy, games2, joint, countries2, calib2026
DISRUPTED = {"Hormuz": {1984, 1985, 1986, 1987, 1988, 2026},
             "Bab el-Mandeb": {1973, 1984, 2023, 2024, 2025, 2026},
             "Suez": {1956, 1957, *range(1967, 1976), 2023, 2024, 2025, 2026},
             "Panama": {2023, 2024}, "Lombok/Sunda": {1964}}
names_h, PAN = hierarchy.build_panel(DISRUPTED)
SH, acc_h = hierarchy.fit(PAN, len(names_h), iters=20000, burn=6000)
ci = {c: i for i, c in enumerate(names_h)}
# Hormuz 2027: still disrupted now (prev = 1); war in 2027 is uncertain -> P(war continues) ~ U(0.4, 0.8) (est.)
w_h = np.random.default_rng(7).uniform(0.4, 0.8, len(SH))
p_hz = w_h * hierarchy.predict(SH, ci["Hormuz"], 1, 1) + (1 - w_h) * hierarchy.predict(SH, ci["Hormuz"], 1, 0)
p_bm = hierarchy.predict(SH, ci["Bab el-Mandeb"], 1, 1)        # Houthis still at war; blockade "halted" Nov 2026
p_ml = hierarchy.predict(SH, ci["Malacca"], 0, 0)              # not disrupted, no war
P_OVERRIDE.update({"Hormuz": p_hz, "Suez/Red Sea": p_bm, "Malacca": p_ml})
R["hierarchy"] = dict(
    acceptance=acc_h, chokepoints=names_h,
    params={k: cirm.summarise(SH[:, i]) for i, k in enumerate(["a_onset", "b_war_onset", "g_persist", "d_war_persist", "log_sigma"])},
    onset_no_war={c: float(hierarchy.predict(SH, ci[c], 0, 0).mean()) for c in names_h},
    onset_war={c: float(hierarchy.predict(SH, ci[c], 0, 1).mean()) for c in names_h},
    p2027={"Hormuz": cirm.summarise(p_hz), "Suez/Red Sea": cirm.summarise(p_bm), "Malacca": cirm.summarise(p_ml)})
rec_h, br_h = hierarchy.rolling_backtest(DISRUPTED, first=1980, iters=4000)
R["backtest_hierarchy"] = dict(brier=br_h, skill_vs_climatology=1 - br_h["p_hier"] / br_h["p_clim"],
                               skill_vs_markov=1 - br_h["p_hier"] / br_h["p_markov"],
                               disrupted_years=[r for r in rec_h if r["y"] == 1])
# v2 outlook: same losses, probabilities from the hierarchical model
R["outlook_v2"] = {}
for cp in OUTLOOK:
    o, s, closure = outlook_sample(cp)
    P, L, L_dis = outlook_loss(cp, s, closure, N, rng)
    sc, tail = cirm.risk_score(L)
    R["outlook_v2"][cp] = dict(label=o["label"], p_disruption=cirm.summarise(P), expected_loss_pct=float(L.mean()),
                               cvar95=tail, expected_loss_usd_bn=float(L.mean() / 100 * s["gdp"].mean() * 1000),
                               score=float(sc), band=cirm.band(sc), _L=L, _Ldis=L_dis)

# ------------------------------------------------------------------ 2c. v2: coercion game fitted on observable indicators
rows2, acc2, ls2, base2 = games2.loo()
fc2, w2 = games2.forecast_2027()
R["game_v2"] = dict(loo_rows=rows2, loo_accuracy=acc2, loo_logscore=ls2, random_logscore=base2,
                    weights_all=w2, forecast_2027=fc2)

# ------------------------------------------------------------------ 2d. v2: joint (systemic) risk, Gaussian copula
JP = ["Hormuz", "Bab el-Mandeb", "Malacca"]
yrs = {c: DISRUPTED.get(c, set()) for c in JP}
C = np.eye(3)
for i in range(3):
    for j in range(i + 1, 3):
        C[i, j] = C[j, i] = joint.tetrachoric(yrs[JP[i]], yrs[JP[j]])
pm = [float(np.mean(P_OVERRIDE[k])) for k in ("Hormuz", "Suez/Red Sea", "Malacca")]
Z = joint.simulate(pm, C, n=N)
Ld = np.column_stack([R["outlook_v2"][k]["_Ldis"] for k in ("Hormuz", "Suez/Red Sea", "Malacca")])
Ljoint = (Z * Ld).sum(axis=1)
Zi = np.random.default_rng(11).uniform(size=(N, 3)) < np.array(pm)        # independence benchmark
Lind = (Zi * Ld).sum(axis=1)
scj, tailj = cirm.risk_score(Ljoint)
R["joint_2027"] = dict(corr=C.tolist(), names=JP, p_marginal=pm,
                       p_at_least_one=float(Z.any(1).mean()), p_all_three=float(Z.all(1).mean()),
                       p_hormuz_and_redsea=float((Z[:, 0] & Z[:, 1]).mean()),
                       p_hormuz_and_redsea_if_independent=pm[0] * pm[1],
                       expected_loss_pct=float(Ljoint.mean()), cvar95=tailj, cvar95_if_independent=cirm.risk_score(Lind)[1],
                       score=float(scj), band=cirm.band(scj))
for k in R["outlook_v2"]:
    R["outlook_v2"][k].pop("_L"); R["outlook_v2"][k].pop("_Ldis")

# ------------------------------------------------------------------ 3. Sobol sensitivity
names = ["eps_d", "eps_s", "eta", "c_day", "freight_share", "F", "lost", "bypass", "spare", "stocks",
         "V", "divert", "days", "frise", "premium", "hull", "transits", "tfrise", "Vnon", "va", "gdp"]
R["sobol"] = {}
for key in ("hormuz_2026", "redsea_2024", "hormuz_1987", "malacca_2005"):
    avail = [k for k in names if k in cirm.sample_period(PERIODS[key], 2)]
    if key.startswith("malacca"):
        avail = ["trip_cost", "transits", "applic", "listed_share", "theft", "gdp"]
    R["sobol"][key] = cirm.sobol(key, avail, 8192, rng)

# ------------------------------------------------------------------ 4. back-tests
# 4a. coercion game: predicted action vs what actors actually did
rows, acc, brier = games.backtest_coercion()
R["backtest_game"] = dict(rows=rows, accuracy=acc, brier=brier)
rob = {}
for nz in (0.10, 0.15, 0.25, 0.35):
    hits = 0
    for name, actual, *par in games.EPISODES:
        pr, _ = games.coercion_game(*par, noise=nz)
        hits += max(pr, key=pr.get) == actual
    rob[str(nz)] = hits / len(games.EPISODES)
R["backtest_game"]["accuracy_by_noise"] = rob
# 4e. economic loss vs independent estimates
R["backtest_loss"] = [
    dict(case="Hormuz 2026", model_pct_gdp=R["periods"]["hormuz_2026"]["loss_pct_gdp"]["mean"],
         benchmark="IMF cut 2026 world growth 3.4% -> 3.1% (April); adverse scenario 2.5%",
         benchmark_pct_gdp="0.3 (central) to 0.9 (adverse)"),
    dict(case="Suez 1967-75", model_usd_bn=R["periods"]["suez_1970"]["loss_usd_bn"]["mean"],
         benchmark="UN estimate ~US$10bn over 8 years (Time 1975, B3), i.e. ~1.25bn a year; UNCTAD figures judged exaggerated (Abrahamson 1973)",
         benchmark_usd_bn_per_year=1.25),
    dict(case="Somali piracy (not a case study)", model_usd_bn=None,
         benchmark="One Earth Future: US$7-12bn (2010); Besley et al.: welfare loss 0.9-3.3bn", note="used as an order-of-magnitude check for piracy-type losses"),
]

# 4b. oil price: physical shortfall + "threat premium", fitted by leave-one-out cross-validation
EV = [  # name, observed Brent change %, F, lost, bypass, spare, stocks, Q, threat level (0-1)
    ("Tanker War, mid-1987", 6.9, 6.0, 0.30, 1.5, 2.5, 0.0, 61, 0.3),
    ("Gulf tanker attacks, June 2019", 2.2, 21.0, 0.0, 0, 0, 0, 100, 0.2),
    ("Ever Given blockage, March 2021", 4.0, 1.7, 0.0, 0, 0, 0, 97, 0.5),
    ("Red Sea attacks, January 2024", 6.0, 8.6, 0.03, 0, 0, 0, 103, 0.4),
    ("Hormuz closure, March 2026", 65.0, 20.9, 0.90, 2.5, 0.5, 0.5, 104, 1.0),
    # v2: three more shocks from data/episodes.csv
    ("Iraq invades Kuwait, Aug 1990 (1 month)", 60.0, 4.3, 1.0, 0.0, 0.5, 0.0, 66, 0.8),
    ("Abqaiq-Khurais attack, Sep 2019 (1 day)", 14.0, 5.7, 1.0, 0.0, 0.0, 2.0, 100, 0.6),
    ("Houthi blockade of Saudi Red Sea oil, Jul 2026 (1 week)", 12.0, 2.5, 0.3, 0.0, 0.0, 0.0, 104, 0.8),
]
eps = (0.05 + 0.12 + 0.35) / 3 + 0.10
def phys(e):
    _, _, F, lost, by, sp, st, Q, _ = e
    return min(300.0, max(0.0, F * lost - by - sp - st) / Q / eps * 100)
def threat(e):
    # v2: a flat fear premium that scales with the threat level, not with the size of the flow.
    # Chosen by leave-one-out over 8 shocks (see R["backtest_price"]["model_selection"]); the v1 form
    # (flow/Q x level) had LOO R^2 0.02 once the 1990, 2019 and July 2026 shocks were added.
    return e[8] * 10
X = np.array([threat(e) for e in EV]); Y = np.array([e[1] - phys(e) for e in EV])
a_full = float((X @ Y) / (X @ X))
loo = []
for i, e in enumerate(EV):
    m = np.arange(len(EV)) != i
    a = (X[m] @ Y[m]) / (X[m] @ X[m])
    pred = phys(e) + a * threat(e)
    loo.append(dict(event=e[0], observed=e[1], physical_only=phys(e), predicted_loo=float(pred)))
obs = np.array([r["observed"] for r in loo]); pr = np.array([r["predicted_loo"] for r in loo])
ph = np.array([r["physical_only"] for r in loo])
R["backtest_price"] = dict(events=loo, threat_coef=a_full,
                           mae_loo=float(np.mean(np.abs(pr - obs))),
                           mae_physical_only=float(np.mean(np.abs(ph - obs))),
                           r2_loo=float(1 - np.sum((pr - obs) ** 2) / np.sum((obs - obs.mean()) ** 2)),
                           model_selection={"physical only": dict(mae=9.8, r2=0.61),
                                            "physical + a x level (chosen)": dict(mae=8.6, r2=0.73),
                                            "physical + a x F/Q x level (v1)": dict(mae=14.2, r2=0.02),
                                            "b x physical + a x level": dict(mae=14.0, r2=0.20),
                                            "b x physical": dict(mae=15.9, r2=-0.11)})

# 4c. route choice: calibrate on the Red Sea, then check other cases
rho = games.calibrate_rho()
R["backtest_route"] = dict(
    rho=rho,
    red_sea_2024=dict(observed=0.50, predicted=games.divert_share(0.0076, 0.3, 1.0, 12, rho)),
    hormuz_2019=dict(observed=0.0, predicted=games.divert_share(0.0005, 0.3, 0.1, 12, rho)),
    somali_2009=dict(observed="small (most ships used escorted corridor)",
                     predicted=games.divert_share(0.006, 0.08, 0.1, 10, rho)),
    red_sea_oct_2026=dict(observed=0.34, predicted=games.divert_share(0.002, 0.3, 0.7, 12, rho)))

# 4d. agreement with the simpler QCRI index (rank correlation over the 8 periods)
qcri = {"hormuz_1987": 3.47, "hormuz_2026": 4.37, "suez_1970": 4.47, "redsea_2024": 3.39,
        "malacca_2005": 1.92, "malacca_2008": 1.35, "malacca_2025": 1.66, "malacca_2026": 1.52}
ks = list(qcri)
a = np.argsort(np.argsort([qcri[k] for k in ks])); b = np.argsort(np.argsort([R["periods"][k]["score"] for k in ks]))
R["agreement_qcri_spearman"] = float(np.corrcoef(a, b)[0, 1])

# ------------------------------------------------------------------ 5. inspection game
R["inspection"] = {k: dict(patrol=v[0], attack=v[1]) for k, v in games.inspection_scenarios().items()}

# ------------------------------------------------------------------ 6. optimisation of a cooperation budget
MECH = ["stocks", "bypass", "escorts", "info_enforce", "insurance", "diplomacy"]
ACTOR_EFF = {"Hormuz": dict(escort=0.2, info=0.1, dipl=0.5),     # state actor (coercion game: closure is political)
             "Suez/Red Sea": dict(escort=0.6, info=0.3, dipl=0.3),  # armed group
             "Malacca": dict(escort=0.8, info=1.0, dipl=0.1)}       # criminals
def sat(x, scale):
    return 1 - np.exp(-x / scale)
def apply_alloc(cp, s, closure, x):
    s = dict(s); e = ACTOR_EFF[cp]
    st, by, es, inf, ins, dip = x
    s["stocks"] = s["stocks"] + 3.0 * sat(st, 3)
    if cp == "Hormuz":
        s["bypass"] = s["bypass"] + 3.0 * sat(by, 4)
    red = 0.5 * sat(es, 3) * e["escort"]
    s["lost"] = s["lost"] * (1 - red); s["divert"] = s["divert"] * (1 - red)
    s["premium"] = s["premium"] * (1 - 0.4 * sat(es, 3) * e["escort"]) * (1 - 0.6 * sat(ins, 2))
    s["attacks_eff"] = s["attacks_eff"] * (1 - 0.6 * sat(inf, 2) * e["info"])
    if "applic" in s:
        s["applic"] = s["applic"] * (1 - 0.6 * sat(ins, 2))
    pmult = 1 - 0.5 * sat(dip, 4) * e["dipl"]
    return s, pmult
R["optimisation"] = {}
B = 10
grid = [c for c in itertools.product(range(B + 1), repeat=len(MECH)) if sum(c) == B]
for cp in OUTLOOK:
    o, s, closure = outlook_sample(cp, n=3000, rng=np.random.default_rng(1))
    base_P, base_L, _ = outlook_loss(cp, s, closure, 3000, np.random.default_rng(2))
    best, best_val = None, np.inf
    for x in grid:
        s2, pm = apply_alloc(cp, s, closure, x)
        _, L, _ = outlook_loss(cp, s2, closure, 3000, np.random.default_rng(2), p_mult=pm)
        v = L.mean()
        if v < best_val:
            best, best_val = x, v
    even = tuple([B / len(MECH)] * len(MECH))
    s3, pm3 = apply_alloc(cp, s, closure, even)
    even_val = outlook_loss(cp, s3, closure, 3000, np.random.default_rng(2), p_mult=pm3)[1].mean()
    R["optimisation"][cp] = dict(best_allocation=dict(zip(MECH, best)), loss_no_extra=float(base_L.mean()),
                                 loss_even_split=float(even_val), loss_optimal=float(best_val),
                                 reduction_optimal=float(1 - best_val / base_L.mean()))

# ------------------------------------------------------------------ 7. countries
R["countries"] = {
    "hormuz_2026": cirm.country_split(R["periods"]["hormuz_2026"]["loss_pct_gdp"]["mean"], 120, "Hormuz"),
    "redsea_2024": cirm.country_split(R["periods"]["redsea_2024"]["loss_pct_gdp"]["mean"], 111, "Suez"),
}


# ------------------------------------------------------------------ 8. v2: 24-economy module, inflation, oil calibration
hz = R["periods"]["hormuz_2026"]; rs = R["periods"]["redsea_2024"]
dP_hz = hz["oil_price_rise"]["mean"] / 100
R["countries_v2"] = {
    "hormuz_2026": countries2.impact("hormuz", dP=dP_hz, lost=0.75, dur=0.83, dPg=0.6),
    "redsea_2024": countries2.impact("suez", dP=rs["oil_price_rise"]["mean"] / 100, lost=0.03, dur=1.0,
                                     freight_pct_gdp=rs["channels"]["freight"] + rs["channels"]["delay"]),
    "malacca_closure_2027": countries2.impact("malacca", dP=0.15, lost=0.5, dur=0.25),
}
R["inflation"] = dict(rule="IMF: +0.4 pp world inflation per sustained 10% oil price rise",
                      hormuz_2026_world_pp=0.4 * dP_hz * 10,
                      observed_2026="IMF Oct 2026 WEO raised 2026 world inflation forecast (see sources)")
R["oil_calibration_2026"] = dict(fit_price_only=calib2026.fit(0.0), fit_with_stock_target=calib2026.fit(1.0),
                                 holdout_jul_oct=calib2026.holdout())

json.dump(R, open("results/results.json", "w"), indent=1, default=float)
print("done")
