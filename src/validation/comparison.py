from time import perf_counter
from src.models.black_scholes import analytical
from src.solvers.pde_solver import BlackScholesPDESolver
from src.monte_carlo.simulator import MonteCarloPricer
from .error import standardized


def compare(p, kind="call", n_paths=200_000, **grid):
    start = perf_counter()
    exact = analytical(p, kind)
    formula_time = perf_counter() - start
    sol = BlackScholesPDESolver(p, **grid).solve(kind)
    start = perf_counter()
    mc = MonteCarloPricer(p, n_paths, antithetic=True).price(kind)
    elapsed = perf_counter() - start
    low, high = mc.confidence_interval
    return dict(kind=kind, analytical=exact, pde=sol.price, mc=mc.price,
                pde_error=abs(sol.price-exact), mc_error=abs(mc.price-exact),
                se=mc.standard_error, low=low, high=high, covered=low <= exact <= high,
                pde_z=standardized(sol.price-mc.price, mc.standard_error),
                analytical_s=formula_time, pde_s=sol.seconds, mc_s=elapsed)
