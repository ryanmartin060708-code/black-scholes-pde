this a a project which emulates the pricing for a european option by building my own numerical pde solver which solves the black-scholes pde and is then validated for correction using monte carlo validation

the expected structure for this project 

## Project Structure

```text
black-scholes-pde/
│
├── README.md
├── requirements.txt
├── .gitignore
│
├── src/
│   ├── __init__.py
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   └── black_scholes.py
│   │
│   ├── numerical/
│   │   ├── __init__.py
│   │   ├── grid.py
│   │   ├── finite_volume.py
│   │   ├── boundary_conditions.py
│   │   └── implicit_euler.py
│   │
│   ├── monte_carlo/
│   │   ├── __init__.py
│   │   └── simulator.py
│   │
│   ├── solvers/
│   │   ├── __init__.py
│   │   └── pde_solver.py
│   │
│   └── validation/
│       ├── __init__.py
│       ├── comparison.py
│       ├── error.py
│       └── convergence.py
│
├── experiments/
│   ├── grid_convergence.py
│   ├── time_convergence.py
│   ├── volatility_analysis.py
│   ├── strike_analysis.py
│   └── runtime_analysis.py
│
├── tests/
│   ├── test_black_scholes.py
│   ├── test_grid.py
│   ├── test_finite_volume.py
│   ├── test_monte_carlo.py
│   └── test_solver.py
│
├── notebooks/
│   ├── 01_black_scholes.ipynb
│   ├── 02_pde_basics.ipynb
│   ├── 03_finite_volume.ipynb
│   ├── 04_monte_carlo.ipynb
│   └── 05_validation.ipynb
│
├── results/
│   ├── data/
│   └── plots/
│
└── docs/
    └── methodology.md
```
