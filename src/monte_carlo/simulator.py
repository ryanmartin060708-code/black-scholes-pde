"""Exact GBM sampling with streaming moments of independent observations."""
from dataclasses import dataclass
import numpy as np
from src.models.black_scholes import BlackScholesParams, payoff


@dataclass(frozen=True)
class Estimate:
    price: float
    standard_error: float
    observations: int

    @property
    def confidence_interval(self):
        delta = 1.95996398454 * self.standard_error
        return self.price - delta, self.price + delta


class MonteCarloPricer:
    def __init__(self, params: BlackScholesParams, n_paths=100_000, seed=42,
                 antithetic=False, batch_size=50_000):
        if type(n_paths) is not int or n_paths < 2 or type(batch_size) is not int or batch_size < 1:
            raise ValueError("Invalid simulation counts")
        if antithetic and (n_paths % 2 or n_paths < 4):
            raise ValueError("Need at least two complete pairs")
        self.p, self.n, self.seed = params, n_paths, seed
        self.paired, self.batch = antithetic, batch_size

    def terminal(self, z):
        p = self.p
        return p.S0 * np.exp((p.r - .5*p.sigma**2)*p.T + p.sigma*np.sqrt(p.T)*z)

    def paths(self, count=20, steps=252):
        """Independent sample paths for display, including the starting point."""
        if min(count, steps) < 1:
            raise ValueError("Invalid path dimensions")
        p, dt = self.p, self.p.T / steps
        z = np.random.default_rng(self.seed).standard_normal((count, steps))
        increments = (p.r - .5*p.sigma**2)*dt + p.sigma*np.sqrt(dt)*z
        return p.S0 * np.exp(np.pad(increments.cumsum(axis=1), ((0, 0), (1, 0))))

    def price(self, option_type="call") -> Estimate:
        rng = np.random.default_rng(self.seed)
        total = self.n // 2 if self.paired else self.n
        p = self.p
        mean = m2 = 0.
        for n in range(0, total, self.batch):
            size = min(self.batch, total - n)
            z = rng.standard_normal(size)
            x = payoff(self.terminal(z), p.K, option_type)
            if self.paired:
                x = (x + payoff(self.terminal(-z), p.K, option_type)) / 2
            x *= np.exp(-p.r*p.T)
            delta = x.mean() - mean
            m2 += np.sum((x - x.mean())**2) + delta**2 * n * size / (n + size)
            mean += delta * size / (n + size)
        return Estimate(float(mean), float(np.sqrt(m2 / (total-1) / total)), total)
