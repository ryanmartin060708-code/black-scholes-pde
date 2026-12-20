"""Numerical work for the dashboard, independent of the Streamlit UI."""
from dataclasses import dataclass, replace
from time import perf_counter

import numpy as np
import pandas as pd

from src.models.black_scholes import BlackScholesParams, analytical, payoff
from src.monte_carlo.simulator import MonteCarloPricer
from src.solvers.pde_solver import BlackScholesPDESolver


@dataclass(frozen=True)
class Scenario:
    p: BlackScholesParams = BlackScholesParams()
    kind: str = "call"
    cells: int = 400
    steps: int = 500
    scheme: str = "central"
    cutoff: float | None = None
    paths: int = 200_000
    seed: int = 42
    paired: bool = True

    def solve(self, history=False):
        return BlackScholesPDESolver(
            self.p, self.cells, self.steps, self.cutoff, self.scheme
        ).solve(self.kind, store_history=history)

    def simulator(self):
        return MonteCarloPricer(self.p, self.paths, self.seed, self.paired)

    def inputs(self):
        return {**vars(self.p), **{k: v for k, v in vars(self).items() if k != "p"}}


def price_curve(s, sol):
    x = sol.grid.centers
    formula = analytical(s.p, s.kind, x)
    return pd.DataFrame(dict(spot=x, pde=sol.values, formula=formula,
                             payoff=payoff(x, s.p.K, s.kind),
                             absolute_error=abs(sol.values-formula)))


def summary(s, sol, mc):
    exact = float(analytical(s.p, s.kind))
    error = abs(sol.price-exact)
    low, high = mc.confidence_interval
    return dict(**s.inputs(), s_max=sol.grid.s_max, formula=exact, pde=sol.price,
                mc=mc.price, se=mc.standard_error, low=low, high=high,
                absolute_error=error, percent_error=100*error/exact if exact > 1e-10 else None,
                pde_ms=1000*sol.seconds)


def sensitivities(s):
    p = s.p
    ranges = dict(sigma=(0., 1.), K=(.5*p.K, 1.5*p.K), T=(0., 5.), r=(-.05, .2))
    rows = []
    for name, limits in ranges.items():
        for x in np.unique(np.r_[np.linspace(*limits, 61), getattr(p, name)]):
            rows.append((name, x, analytical(replace(p, **{name: x}), s.kind)))
    return pd.DataFrame(rows, columns=["parameter", "value", "price"])


def sampling(s):
    rows = []
    for n in sorted({100, 500, 1000, 5000, 10000, 50000, 100000, 500000, s.paths}):
        if n > s.paths:
            break
        for paired in (False, True):
            sim = replace(s, paired=paired, paths=n).simulator()
            e = sim.price(s.kind)
            lo, hi = e.confidence_interval
            rows.append((n, paired, e.price, e.standard_error, lo, hi))
    return pd.DataFrame(rows, columns=["paths", "paired", "price", "se", "low", "high"])


def validation(s):
    """Refine one axis at a time. Measure wall time separately for every run."""
    start = perf_counter()
    exact = analytical(s.p, s.kind)
    rows = [("Formula", 1, exact, 0., (perf_counter()-start)*1000)]
    for label, field in (("Space", "cells"), ("Time", "steps"), ("Monte Carlo", "paths")):
        for divisor in (8, 4, 2, 1):
            count = getattr(s, field)//divisor
            if field == "paths":
                count -= count % 2
            trial = replace(s, **{field: count})
            start = perf_counter()
            price = (trial.simulator().price(s.kind) if field == "paths"
                     else trial.solve()).price
            elapsed = (perf_counter()-start)*1000
            rows.append((label, count, price, abs(price-exact), elapsed))
    return pd.DataFrame(rows, columns=["study", "count", "price", "error", "ms"])
