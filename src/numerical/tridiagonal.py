"""Reusable O(n) Thomas factorization without pivoting."""
import numpy as np


class Thomas:
    def __init__(self, lower, diag, upper):
        d = np.array(diag, dtype=float, copy=True)
        self.upper = np.array(upper, dtype=float, copy=True)
        self.mult = np.array(lower, dtype=float, copy=True)
        if d.ndim != 1 or not d.size or any(
            a.shape != (d.size - 1,) for a in (self.upper, self.mult)
        ):
            raise ValueError("Inconsistent tridiagonal dimensions")
        scale = np.abs(d) + np.r_[0., abs(self.mult)] + np.r_[abs(self.upper), 0.]
        for i in range(len(d)):
            if not np.isfinite(d[i]) or abs(d[i]) <= np.finfo(float).eps * scale[i]:
                raise np.linalg.LinAlgError("Unsafe Thomas pivot")
            if i < len(d) - 1:
                self.mult[i] /= d[i]
                d[i+1] -= self.mult[i] * self.upper[i]
        self.inv = 1 / d

    def solve(self, rhs: np.ndarray) -> np.ndarray:
        x = np.array(rhs, dtype=float, copy=True)
        if x.shape != self.inv.shape:
            raise ValueError("Invalid right hand side")
        for i, m in enumerate(self.mult):
            x[i+1] -= m * x[i]
        x[-1] *= self.inv[-1]
        for i in range(len(x)-2, -1, -1):
            x[i] = (x[i] - self.upper[i] * x[i+1]) * self.inv[i]
        return x
