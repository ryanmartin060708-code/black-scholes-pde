# Pricing European options with Black–Scholes

This Python project estimates the price of a European option in three ways and compares the results. A **call** gives you the right to buy an asset at an agreed price. A **put** gives you the right to sell it. For European options, you can use that right only on the expiration date.

## How close are the prices?

In this example, the asset costs \$100 today and the agreed price (the strike) is also \$100. The option expires in one year. The annual interest rate is 5% and the annual volatility is 20%.

| Option | Black–Scholes formula | PDE solver | Monte Carlo estimate | Solver error |
|---|---:|---:|---:|---:|
| Call | 10.450584 | 10.450851 | 10.476285 | 0.000267 |
| Put | 5.573526 | 5.574031 | 5.584196 | 0.000505 |

**Both solver prices are within one tenth of a cent of the formula.** The last column shows the absolute difference between the two. Both prices also fall within the simulation’s [95% confidence intervals](results/data/benchmark_comparison.csv).

![The solver’s call prices closely follow the Black–Scholes formula across a range of asset prices.](results/plots/price_comparison.png)

## How it works

- **Black–Scholes formula** calculates a price directly. It gives us a reference for checking the other methods.
- **PDE solver** starts with what the option pays at expiration and works backward to today. It solves the Black–Scholes partial differential equation (PDE) on a grid of asset prices and times.
- **Monte Carlo simulation** generates 200,000 possible asset prices at expiration. It averages the option payouts and converts that average to today’s value.

The model assumes a constant interest rate, constant volatility and no dividends.

## Run the example

Install Python 3.12, open a terminal in the project folder and follow the steps for your system. The first two commands set up the project. The last one prices both options.

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

### Linux or macOS

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

Look for the `pde` row in the output. You should see **10.450851** for the call and **5.574031** for the put.

### Try higher volatility

Change annual volatility from 20% to 40% and keep everything else the same.

```powershell
# Windows PowerShell
.\.venv\Scripts\python.exe main.py --sigma 0.4
```

```bash
# Linux or macOS
.venv/bin/python main.py --sigma 0.4
```

The call price rises to about \$18.02 and the put price rises to about \$13.14. With higher volatility, larger price moves in either direction become more likely.

## Run tests and experiments

Use the same Python command as above and replace `main.py` with an entry from the table. For example, run `.\.venv\Scripts\python.exe -m pytest -q` in PowerShell.

| What you want to do | Replace `main.py` with |
|---|---|
| See all pricing options | `main.py --help` |
| Run the tests | `-m pytest -q` |
| Check how grid size affects accuracy | `-m experiments.grid_convergence` |
| Rebuild all result tables and plots | `-m experiments.run_all` |
| Rebuild plots from saved data | `-m src.visualization.plots` |
| Open the notebooks in JupyterLab | `-m jupyterlab` |
| Run all five notebooks without changing them | `-m experiments.check_notebooks` |

The full experiment run replaces the saved [tables](results/data) and [plots](results/plots). If those folders are missing, run the experiments before the tests. [GitHub Actions](.github/workflows/verify.yml) runs these checks on Windows and Linux.

## Use the solver in Python

```python
from src.models.black_scholes import BlackScholesParams, analytical
from src.solvers.pde_solver import BlackScholesPDESolver
from src.monte_carlo.simulator import MonteCarloPricer

params = BlackScholesParams(S0=100, K=100, r=0.05, sigma=0.2, T=1)
solver = BlackScholesPDESolver(params)
simulation = MonteCarloPricer(params, n_paths=200_000, antithetic=True)

print("Formula", analytical(params, "call"))
print("PDE solver", solver.solve("call").price)
print("Monte Carlo", simulation.price("call").price)
```

## When does accuracy change?

The default grid divides asset prices from \$0 to \$400 into 400 cells and the year into 500 time steps. Errors from the price grid and the time steps can partly cancel each other out. That’s why adding more price cells alone can sometimes make the estimate worse.

At 100% volatility, the default put price differs from the formula by about 8.35 cents. Extending the grid to \$1,200, using 1,200 cells and increasing the time steps to 2,000 brings the error down to about 0.28 cents.

![Call pricing error falls as the price cells get smaller for both the central and upwind methods.](results/plots/grid_convergence.png)

## Explore the project

- Start with the [five notebooks](notebooks) for a walkthrough from option payoffs to pricing results.
- See the [model](src/models), [numerical methods](src/numerical) and [PDE solver](src/solvers) for the implementation.
- Explore the [simulation](src/monte_carlo), [accuracy checks](src/validation), [tests](tests) and [experiments](experiments).
- Read the [methodology](docs/methodology.md) for the math behind the finite volume method, backward Euler time steps and custom Thomas solver.
