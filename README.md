# Pricing European options with Black–Scholes

This Python project estimates the price of a European option in three ways and compares the results. A **call** gives you the right to buy an asset at an agreed price. A **put** gives you the right to sell it. For European options, you can use that right only on the expiration date.

## Interactive dashboard

Change the stock price, strike, volatility, interest rate or time left. Switch between a call and a put to see how the price and graphs change. The dashboard runs the same Python solver as the terminal example.

![Local dashboard showing the three call prices and the payoff curve](docs/dashboard.png)

**First visit?** Follow [steps 1 and 2](#run-the-project-from-start-to-finish) to install Python dependencies. If you already have the project, update your environment with `python -m pip install -r requirements.txt`. Then run this command from the project folder with the environment active.

```bash
python -m streamlit run app.py
```

Open [localhost:8501](http://localhost:8501) on the same computer. Keep the terminal open while using the dashboard. Press **Ctrl+C** to stop the server. No API keys or market data are needed.

**Try it:** Select **Call** and move annual volatility from 20% to 40%. With everything else left at its default, the PDE price rises from about 10.45 to 18.02. On a small screen, open the sidebar using the arrow at the top left.

| Tab | What you can do |
|---|---|
| Pricing | Compare all three prices, inspect the payoff and download the price summary or full curve. |
| PDE explorer | Rotate the 3D surface, switch to a heatmap or move through time to inspect errors across the grid. |
| Monte Carlo | View simulated paths and final prices, check the 95% interval and compare sampling with and without paired shocks. |
| Sensitivity | See how the formula price changes as you vary one input and keep the others fixed. |
| Validation | Check how errors change with finer grids and compare accuracy with runtime. Select **Measure again** to refresh timings. |

Open **Solver & simulation** to change the grid, price limit, numerical scheme, number of paths, random seed or use of paired shocks. Larger grids can take a few seconds. The 3D plot and heatmap display a sample of the computed grid. Each tab offers CSV downloads.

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

## Run the project from start to finish

Install Git and Python 3.12. Open a terminal in the folder where you want to keep the project. After step 2, [launch the dashboard](#interactive-dashboard) or continue to step 3 for the terminal demo.

### 1. Download the project

Run these commands on Windows, macOS or Linux. If you already cloned the repository, open its folder and skip to step 2.

```bash
git clone https://github.com/ryanmartin060708-code/black-scholes-pde.git
cd black-scholes-pde
```

### 2. Set up Python and install the dependencies

Choose the commands for your operating system. The virtual environment keeps this project's packages separate from your other Python projects.

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, skip the activation command and use `.\.venv\Scripts\python.exe` in place of `python` for installation and all remaining commands.

**macOS or Linux**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### 3. Price a call and a put

The remaining Python commands work on all three systems.

```bash
python main.py
```

Look for the `pde` row. The default prices should be **10.450851** for the call and **5.574031** for the put. Compare them with the `analytical` and `mc` rows above and below it.

### 4. Run the tests

```bash
python -m pytest -v
```

The current suite should report **41 passed**, including dashboard tests. Some tests check the included tables and plots. If you removed them, run step 5 first.

### 5. Run all experiments and view the plots

```bash
python -m experiments.run_all
```

This replaces the saved [CSV tables](results/data) and [plots](results/plots). Open the plots folder with the command for your system.

| System | Command |
|---|---|
| Windows PowerShell | `explorer results\plots` |
| macOS | `open results/plots` |
| Linux desktop | `xdg-open results/plots` |

### 6. Check and explore the notebooks

Run all five notebooks without changing the saved files.

```bash
python -m experiments.check_notebooks
```

To explore them in your browser, start JupyterLab.

```bash
python -m jupyterlab
```

Open the `notebooks` folder and work through notebooks 01–05 in order.

### 7. Finish your session

Press **Ctrl+C** in the terminal and confirm that you want to stop JupyterLab. If you activated the virtual environment, exit it with the following command.

```bash
deactivate
```

Next time, open the project folder and repeat only the activation command from step 2 before running Python.

## Try different pricing settings

Run any of these examples with the environment active. Use decimal values for volatility and interest rates. For example, `0.4` means 40%.

| Change | Command |
|---|---|
| Raise annual volatility to 40% | `python main.py --sigma 0.4` |
| Set the strike price to 120 | `python main.py --K 120` |
| Set the time to expiration to two years | `python main.py --T 2` |
| Simulate one million paths | `python main.py --paths 1000000` |
| Use a finer price and time grid | `python main.py --cells 1000 --steps 2000` |
| List all available settings | `python main.py --help` |

At 40% volatility, the solver gives about \$18.02 for the call and \$13.14 for the put. You can also change several settings at once.

```bash
python main.py --S0 150 --K 120 --sigma 0.25 --r 0.06 --T 2 --cells 800 --steps 1000 --paths 1000000
```

## Run individual experiments

Each experiment updates its own CSV file. Run the last command to refresh the plots from the saved data.

| What to explore | Command |
|---|---|
| Price grid size | `python -m experiments.grid_convergence` |
| Time step size | `python -m experiments.time_convergence` |
| Number of Monte Carlo paths | `python -m experiments.monte_carlo_convergence` |
| Volatility | `python -m experiments.volatility_analysis` |
| Strike price | `python -m experiments.strike_analysis` |
| Upper limit of the price grid | `python -m experiments.domain_truncation` |
| Runtime and memory use | `python -m experiments.runtime_analysis` |
| Regenerate the plots | `python -m src.visualization.plots` |

[GitHub Actions](.github/workflows/verify.yml) runs the tests, experiments and notebook checks on Windows and Linux.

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
