from .finite_volume import Operator
from .tridiagonal import Thomas


class ImplicitEuler:
    def __init__(self, op: Operator, dt: float):
        self.factor = Thomas(-dt * op.lower, 1 - dt * op.diag, -dt * op.upper)
        self.left, self.right = dt * op.left, dt * op.right

    def step(self, v, bounds):
        rhs = v.astype(float, copy=True)
        rhs[0] += self.left * bounds[0]
        rhs[-1] += self.right * bounds[1]
        return self.factor.solve(rhs)
