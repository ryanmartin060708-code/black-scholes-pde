"""Flux F = D V_S + b V. Physical transport velocity is -b."""
from dataclasses import dataclass
import numpy as np
from src.models.black_scholes import BlackScholesParams
from .grid import Grid


@dataclass
class Operator:
    lower: np.ndarray
    diag: np.ndarray
    upper: np.ndarray
    left: float
    right: float

    def apply(self, v, bounds):
        y = self.diag * v
        y[1:] += self.lower * v[:-1]
        y[:-1] += self.upper * v[1:]
        y[0] += self.left * bounds[0]
        y[-1] += self.right * bounds[1]
        return y


def flux_weights(p: BlackScholesParams, g: Grid, scheme: str):
    """Return coefficients of left and right states at each interior face."""
    s = g.faces[1:-1]
    d = .5 * p.sigma**2 * s**2 / g.h
    b = (p.r - p.sigma**2) * s
    if scheme == "central":
        return -d + b / 2, d + b / 2
    if scheme == "upwind":
        return -d + np.minimum(b, 0), d + np.maximum(b, 0)
    raise ValueError("Expected central or upwind")


def assemble(p: BlackScholesParams, g: Grid, scheme="central") -> Operator:
    a, b = flux_weights(p, g, scheme)
    h, s = g.h, g.s_max
    # F(0) vanishes. At the upper face the boundary is h/2 away.
    diffusion = p.sigma**2 * s**2 / h
    drift = (p.r - p.sigma**2) * s
    outflow = min(drift, 0.) if scheme == "upwind" else 0.
    diag = (np.r_[a, -diffusion + outflow] - np.r_[0., b]) / h
    diag -= 2 * p.r - p.sigma**2
    return Operator(-a / h, diag, b / h, 0., (diffusion + drift - outflow) / h)
