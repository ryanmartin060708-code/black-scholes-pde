# Black–Scholes PDE solver for European options

This Python project solves the Black–Scholes equation on a cell-centered mesh. A custom Thomas factorization advances the solution with backward Euler. An exact lognormal simulator and the analytical formula independently check the price.

![Computed call prices against the analytical curve](results/plots/price_comparison.png)

## Reference run

Spot and strike are 100, time remaining is one year, the continuously compounded rate is 5% and annual volatility is 20%. The grid has 400 cells on [0, 400] and 500 time steps. Monte Carlo uses 200,000 paths in 100,000 antithetic pairs with seed 42.

| Contract | Analytical | PDE | Absolute PDE error | Monte Carlo | Approx. 95% interval |
|---|---:|---:|---:|---:|---:|
| Call | 10.450584 | 10.450851 | 0.000267 | 10.476285 | 10.430338 – 10.522231 |
| Put | 5.573526 | 5.574031 | 0.000505 | 5.584196 | 5.554998 – 5.613394 |

Both prices fall inside their simulation intervals. The [raw benchmark](results/data/benchmark_comparison.csv) also gives standard errors and signed differences in standard error units.

## Quick start

Use Python 3.12 from the repository root. The first command below creates an isolated environment. Skip the setup commands if you already installed the dependencies.

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py main.py
& $py main.py --S0 95 --K 105 --sigma 0.3 --r 0.04 --T 0.5 --scheme upwind --paths 400000
& $py -m pytest -q
& $py -m experiments.run_all
& $py -m experiments.check_notebooks
& $py -m jupyterlab
```

### Linux or macOS

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
python -m pytest -q
python -m experiments.run_all
python -m experiments.check_notebooks
```

The CLI prices both contracts. Use an even path count of at least four. Run `python main.py --help` with the project interpreter for mesh parameters. The default run should print PDE prices of 10.450851 and 5.574031.

The [verification workflow](.github/workflows/verify.yml) runs on pushes and pull requests for Windows and Linux. It checks the included results, runs the experiments, checks regenerated results and executes the notebooks. From a source-only copy with no results directory, run the experiments before testing.

## Python API

```python
from src.models.black_scholes import BlackScholesParams, analytical
from src.solvers.pde_solver import BlackScholesPDESolver
from src.monte_carlo.simulator import MonteCarloPricer

p = BlackScholesParams(S0=100, K=100, r=.05, sigma=.2, T=1)
sol = BlackScholesPDESolver(p).solve("call", store_history=True)
mc = MonteCarloPricer(p, n_paths=200_000, antithetic=True).price("call")
print(sol.price, analytical(p), mc.confidence_interval)
print(sol.history.shape)  # (501, 400), payoff first
```

## Experiments and project map

- [Models](src/models), [numerical methods](src/numerical) and [solver](src/solvers) compute the curve. The [simulator](src/monte_carlo) samples independently of the PDE.
- [Validation](src/validation) calculates errors and convergence rates. [Tests](tests) check the implementation and the included result snapshot.
- [Experiments](experiments) write [CSV files](results/data). Run one with `python -m experiments.grid_convergence` using the environment interpreter. The other modules are time_convergence, monte_carlo_convergence, volatility_analysis, strike_analysis, domain_truncation and runtime_analysis.
- Run `python -m src.visualization.plots` to refresh [figures](results/plots) from existing data. The full runner replaces generated tables and figures. Timings vary by machine.
- Read [the methodology](docs/methodology.md) for equations, assumptions and references. Work through [the five notebooks](notebooks) in order, using the project kernel. The notebook checker runs them in memory and leaves source files clean.

## What refinement reveals

![Spatial convergence](results/plots/grid_convergence.png)

On the finest aligned meshes the observed orders were 2.001 for central fluxes, 1.064 for upwind and 1.000 for backward Euler. Spatial and temporal biases partially cancel at the default settings. Doubling just the cell count can therefore increase the spot error.

At 100% volatility the default put error is 0.08350. Raising the upper boundary to 1200 with 1200 cells and 2000 time steps reduces it to 0.00282. Check both truncation and discretization when changing parameters. For low volatility, try upwind if central fluxes produce oscillations.

The project assumes constant parameters, European exercise and no dividends. Possible extensions include nonuniform grids near the strike and Crank–Nicolson with initial damping.
