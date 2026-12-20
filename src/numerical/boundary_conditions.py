import numpy as np
from src.models.black_scholes import BlackScholesParams, sign


def boundaries(p: BlackScholesParams, kind: str, s_max: float, tau: float):
    k = p.K * np.exp(-p.r * tau)
    return (0., s_max - k) if sign(kind) == 1 else (k, 0.)
