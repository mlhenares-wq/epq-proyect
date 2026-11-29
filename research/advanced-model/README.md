# Chokepoint Integrated Risk Model (CIRM)

Write-up: https://claude.ai/artifact/RXutmAKvKFfuCcJfuvLBrt

- `params.py`: every input as a distribution, with its source and grade.
- `cirm.py`: the core model:
  - Bayesian Gamma-Poisson hazard;
  - Markov regime chain;
  - five loss channels;
  - Monte Carlo;
  - Sobol sensitivity;
  - 0-100 score;
  - country split.
- `games.py`: the game-theory parts:
  - the coercion game (backward induction), back-tested on 12 episodes;
  - the inspection game (mixed-strategy Nash equilibrium);
  - the route-choice equilibrium.
- `run.py`: runs everything, including the cooperation switch-off counterfactuals, the 2027 outlook, the cooperation-budget optimisation and the back-tests. It writes `results/results.json`.
- `charts.py`: draws `results/*.png`.

To reproduce: `python3 run.py && python3 charts.py` (needs numpy and matplotlib).
