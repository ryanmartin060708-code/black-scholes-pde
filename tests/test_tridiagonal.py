import numpy as np
import pytest
from scipy.linalg import solve_banded
from src.numerical.tridiagonal import Thomas


def test_reuse():
    rng = np.random.default_rng(13)
    a,b = rng.normal(size=(2,19))
    d = np.full(20,6.)
    solver = Thomas(a,d,b)
    for rhs in rng.normal(size=(3,20)):
        x = solver.solve(rhs)
        np.testing.assert_allclose(x,np.linalg.solve(np.diag(d)+np.diag(a,-1)+np.diag(b,1),rhs))
        np.testing.assert_allclose(x,solve_banded((1,1),[np.r_[0,b],d,np.r_[a,0]],rhs))
    with pytest.raises(np.linalg.LinAlgError):
        Thomas([1],[1,1],[1])
