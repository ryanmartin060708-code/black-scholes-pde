from dataclasses import dataclass
from time import perf_counter
import numpy as np
from src.models.black_scholes import BlackScholesParams, payoff
from src.numerical.grid import Grid
from src.numerical.finite_volume import assemble
from src.numerical.boundary_conditions import boundaries
from src.numerical.implicit_euler import ImplicitEuler


@dataclass
class Solution:
    price: float
    grid: Grid
    values: np.ndarray
    history: np.ndarray | None
    seconds: float


class BlackScholesPDESolver:
    def __init__(self, params: BlackScholesParams, n_space=400, n_time=500,
                 s_max=None, scheme="central"):
        self.p = p = params
        limit = max(p.K, p.K * np.exp(-p.r * p.T), p.S0)
        if s_max is None:
            s_max = max(4 * p.K, 2 * limit)
        if s_max <= limit:
            raise ValueError("Upper boundary must exceed spot, strike and discounted strike")
        self.grid = Grid(s_max, p.T, n_space, n_time)
        self.scheme = scheme

    def solve(self, option_type="call", store_history=False) -> Solution:
        start = perf_counter()
        p, g = self.p, self.grid
        op = assemble(p, g, self.scheme)
        v = payoff(g.centers, p.K, option_type)
        history = None
        if store_history:
            history = np.empty((g.n_time + 1, g.n_space))
            history[0] = v
        if p.T and p.sigma:
            method = ImplicitEuler(op, g.dt)
            for i in range(1, g.n_time + 1):
                tau = i * g.dt
                bounds = boundaries(p, option_type, g.s_max, tau)
                v = method.step(v, bounds)
                if store_history:
                    history[i] = v
            price = g.interpolate(p.S0, v, bounds)
        else:
            # Exact deterministic transport avoids smoothing the payoff kink.
            def deterministic(s, tau):
                return payoff(s, p.K * np.exp(-p.r * tau), option_type)
            price, v = deterministic(p.S0, p.T), deterministic(g.centers, p.T)
            if store_history:
                history[:] = deterministic(g.centers, g.times[:, None])
        return Solution(float(price), g, v, history, perf_counter() - start)
