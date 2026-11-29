"""Draw the main charts from results/results.json: python3 charts.py"""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = json.load(open("results/results.json"))

# 1. risk score by period, with 90% interval
rows = list(R["periods"].values())
fig, ax = plt.subplots(figsize=(8, 4.5))
for i, r in enumerate(rows):
    ax.plot([r["score_p05"], r["score_p95"]], [i, i], color="0.6", lw=3)
    ax.plot(r["score"], i, "o", color="#2f6fdb")
    ax.text(r["score_p95"] + 1.5, i, f'{r["score"]:.0f}', va="center", fontsize=9)
ax.set_yticks(range(len(rows))); ax.set_yticklabels([r["label"] for r in rows], fontsize=9)
ax.invert_yaxis(); ax.set_xlim(0, 105); ax.set_xlabel("CIRM risk score (0-100)")
ax.set_title("Chokepoint risk score by period, with 90% interval")
for x in (20, 40, 60, 80):
    ax.axvline(x, color="0.85", lw=0.8, zorder=0)
fig.tight_layout(); fig.savefig("results/scores.png", dpi=150)

# 2. Sobol total-effect indices for Hormuz 2026
s = R["sobol"]["hormuz_2026"]
items = sorted(s.items(), key=lambda kv: kv[1][1], reverse=True)[:8]
fig, ax = plt.subplots(figsize=(7, 3.5))
ax.barh([k for k, _ in items][::-1], [v[1] for _, v in items][::-1], color="#2f6fdb")
ax.set_xlabel("Total-effect Sobol index"); ax.set_title("What drives the Hormuz 2026 loss estimate")
fig.tight_layout(); fig.savefig("results/sobol_hormuz2026.png", dpi=150)

# 3. oil-price back-test
ev = R["backtest_price"]["events"]
fig, ax = plt.subplots(figsize=(7, 3.8))
y = range(len(ev))
ax.barh([i + 0.2 for i in y], [e["observed"] for e in ev], height=0.4, color="0.6", label="Observed")
ax.barh([i - 0.2 for i in y], [e["predicted_loo"] for e in ev], height=0.4, color="#2f6fdb", label="Model (out of sample)")
ax.set_yticks(list(y)); ax.set_yticklabels([e["event"] for e in ev], fontsize=8); ax.invert_yaxis()
ax.set_xscale("symlog", linthresh=5); ax.set_xlabel("Brent price change, %"); ax.legend(fontsize=8)
ax.set_title("Back-test: oil price reaction")
fig.tight_layout(); fig.savefig("results/backtest_price.png", dpi=150)
print("charts written")

# ---------------------------------------------------------------- v2 charts
BLUE, GREY, ORANGE = "#2f6fdb", "0.6", "#e07b39"

# 4. hierarchical back-test: forecast probability in each year that was actually disrupted
d = R["backtest_hierarchy"]["disrupted_years"]
fig, ax = plt.subplots(figsize=(8, 4.2))
lab = [f'{r["year"]} {r["chokepoint"]}' for r in d]
y = range(len(d))
ax.barh([i + 0.27 for i in y], [r["p_hier"] for r in d], height=0.27, color=BLUE, label="Hierarchical model")
ax.barh(list(y), [r["p_markov"] for r in d], height=0.27, color=GREY, label="Markov chain (v1)")
ax.barh([i - 0.27 for i in y], [r["p_clim"] for r in d], height=0.27, color=ORANGE, label="Base rate")
ax.set_yticks(list(y)); ax.set_yticklabels(lab, fontsize=7); ax.invert_yaxis(); ax.set_xlim(0, 1)
ax.set_xlabel("Probability forecast a year ahead (higher is better: these years were disrupted)")
b = R["backtest_hierarchy"]["brier"]
ax.set_title(f'Rolling back-test 1980-2026. Brier: hierarchical {b["p_hier"]:.4f}, Markov {b["p_markov"]:.4f}, base rate {b["p_clim"]:.4f}', fontsize=9)
ax.legend(fontsize=7, loc="upper right")
fig.tight_layout(); fig.savefig("results/backtest_hierarchy.png", dpi=150)

# 5. country vulnerability, Hormuz 2026
c = R["countries_v2"]["hormuz_2026"]
items = sorted(c.items(), key=lambda kv: kv[1]["pct_gdp"])
fig, ax = plt.subplots(figsize=(7.5, 6))
ax.barh([k for k, _ in items], [v["pct_gdp"] for _, v in items],
        color=[ORANGE if v["pct_gdp"] < 0 else BLUE for _, v in items])
ax.axvline(0, color="0.3", lw=0.8)
ax.set_xscale("symlog", linthresh=1); ax.set_xlabel("Direct loss, % of own GDP (negative = gain; log scale beyond ±1%)")
ax.set_xticks([-5, -1, 0, 1, 5, 20]); ax.set_xticklabels(["-5", "-1", "0", "1", "5", "20"])
ax.set_title("Who loses from the 2026 Hormuz closure (24 economies)", fontsize=10)
ax.tick_params(axis="y", labelsize=8)
fig.tight_layout(); fig.savefig("results/countries_hormuz2026.png", dpi=150)

# 6. 2026 monthly oil calibration
f0 = R["oil_calibration_2026"]["fit_price_only"]["path"]
f1 = R["oil_calibration_2026"]["fit_with_stock_target"]["path"]
fig, ax = plt.subplots(figsize=(7, 3.8))
m = [p["month"] for p in f0]
ax.plot(m, [p["observed"] for p in f0], "o-", color="0.2", label="Observed Brent (EIA monthly)")
ax.plot(m, [p["model"] for p in f0], "s--", color=BLUE, label="Model, fitted to prices")
ax.plot(m, [p["model"] for p in f1], "^--", color=ORANGE, label="Model, also matching 462 mb stock draw")
ax.set_ylabel("USD per barrel"); ax.set_title("2026: physical oil model vs observed prices", fontsize=10)
ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig("results/oil_2026_calibration.png", dpi=150)
