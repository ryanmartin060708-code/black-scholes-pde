import numpy as np
from src.validation.convergence import orders
from src.validation.error import errors, standardized
from src.validation.comparison import compare
from src.models.black_scholes import BlackScholesParams


def test_metrics():
    e = errors([3,6],np.array([0,2]),.5)
    assert e["l1"] == 3.5 and e["l2"] == np.sqrt(12.5)
    assert e["percent"] == 200 and e["linf"] == 4
    assert standardized(1,.5) == 2
    np.testing.assert_allclose(orders([1,.5,.25],[1,.25,.0625])[1:],2)
    row = compare(BlackScholesParams())
    assert abs(row["pde_z"]) < 4
