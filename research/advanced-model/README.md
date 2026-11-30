# Chokepoint Integrated Risk Model (CIRM), version 2

Write-up: https://claude.ai/artifact/RXutmAKvKFfuCcJfuvLBrt

## Core (v1)
- `params.py`: every input as a distribution, with its source and grade.
- `cirm.py`: the core model:
  - Gamma-Poisson hazard;
  - Markov regime chain;
  - loss channels (oil, delay, freight, insurance, lost trade, ships, plus LNG and lives in v2);
  - Monte Carlo;
  - Sobol sensitivity;
  - 0-100 score.
- `games.py`: the v1 game-theory parts:
  - the coercion game with judgement parameters;
  - the inspection game (mixed Nash equilibrium);
  - the route-choice equilibrium.

## Added in v2
- `hierarchy.py`: hierarchical Bayesian panel of 12 chokepoints (1950-2026) with a war covariate and partial pooling. It includes a rolling back-test (Brier score) and drives the 2027 probabilities.
- `games2.py`: a coercion game built from observable indicators, with weights fitted by maximum likelihood (logit QRE). It is checked by leave-one-out over 15 episodes and gives 2027 actor forecasts.
- `joint.py`: tetrachoric correlations from coinciding disrupted years, used in a Gaussian copula for systemic (multi-strait) risk.
- `network.py`: a shipping graph with Dijkstra shortest paths. It gives the detour days when a chokepoint closes.
- `oil_dynamic.py`: a monthly oil-market simulation with bypass ramp-up, stock releases and finite inventories with a scarcity premium.
- `calib2026.py`: fits that simulation to 2026 monthly Brent, including a hold-out test (Jul-Oct).
- `countries2.py`: 23 economies. It covers oil and LNG bills, physical supply gap, strategic stock cover, exporter losses and windfalls, inflation and a vulnerability index.
- `data/`: the panel, episodes, 2026 monthly series, context series and country exposures. Each comes with a notes file listing sources, confidence and conflicts. **Check figures against originals before citing.**

## Running it
- `run.py` runs everything and writes `results/results.json`.
- `charts.py` draws `results/*.png`:
  - scores;
  - Sobol indices;
  - the price back-test;
  - the hierarchical back-test;
  - the country losses;
  - the 2026 oil calibration.

To reproduce: `python3 run.py && python3 charts.py` (needs numpy and matplotlib; about 15 seconds).
