import numpy as np
import pytest
from src.models.black_scholes import BlackScholesParams as P, analytical, payoff, parity_residual


def test_benchmark():
    c, p = analytical(P()), analytical(P(), "put")
    np.testing.assert_allclose([c,p], [10.450584,5.573526], atol=1e-6, rtol=0)
    assert abs(parity_residual(P(), c, p)) < 1e-12
    assert analytical(P(), "put", 0) == 100*np.exp(-.05)
    np.testing.assert_equal(analytical(P(T=0), spot=[80,120]), [0,20])
    assert analytical(P(sigma=0)) == 100-100*np.exp(-.05)


@pytest.mark.parametrize("args", [dict(T=-1),dict(K=0),dict(sigma=-1),dict(r=np.nan),dict(S0=-1)])
def test_invalid(args):
    with pytest.raises(ValueError):
        P(**args)
    with pytest.raises(ValueError):
        payoff(100,100,"other")
