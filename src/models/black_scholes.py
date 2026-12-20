"""Non-dividend-paying European contracts. Times in years, rates in decimals."""
from dataclasses import dataclass
import numpy as np
from scipy.special import ndtr


@dataclass(frozen=True)
class BlackScholesParams:
    S0: float = 100.
    K: float = 100.
    r: float = .05
    sigma: float = .2
    T: float = 1.

    def __post_init__(self):
        if not np.isfinite([self.S0, self.K, self.r, self.sigma, self.T]).all():
            raise ValueError("All inputs must be finite")
        if self.K <= 0 or min(self.S0, self.sigma, self.T) < 0:
            raise ValueError("Require positive strike and nonnegative spot, volatility and time")


def sign(kind: str) -> int:
    if kind not in ("call", "put"):
        raise ValueError("Expected call or put")
    return 1 if kind == "call" else -1


def payoff(spot, strike: float, kind: str = "call"):
    return np.maximum(sign(kind) * (np.asarray(spot) - strike), 0.)


def analytical(p: BlackScholesParams, kind: str = "call", spot=None):
    s = np.asarray(p.S0 if spot is None else spot, dtype=float)
    if np.any(s < 0) or not np.isfinite(s).all():
        raise ValueError("Invalid spot")
    k = p.K * np.exp(-p.r * p.T)
    width = p.sigma * np.sqrt(p.T)
    if width == 0:
        return payoff(s, k, kind)
    q = sign(kind)
    with np.errstate(divide="ignore"):
        d1 = np.log(s / k) / width + width / 2
    return q * (s * ndtr(q * d1) - k * ndtr(q * (d1 - width)))


def parity_residual(p: BlackScholesParams, call, put):
    return call - put - p.S0 + p.K * np.exp(-p.r * p.T)
