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
