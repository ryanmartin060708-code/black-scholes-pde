import numpy as np
import pytest
from src.models.black_scholes import BlackScholesParams
from src.numerical.grid import Grid
from src.numerical.finite_volume import assemble


@pytest.mark.parametrize("sigma", [.05,.2,.7])
def test_flux(sigma):
    p, g = BlackScholesParams(sigma=sigma), Grid(400,1,80)
    op = assemble(p,g)
    np.testing.assert_allclose(op.apply(g.centers,(0,400)),0,atol=1e-9)
    np.testing.assert_allclose(op.apply(np.ones(80),(1,1)),-p.r)
    v = np.sin(g.centers)
    expected = sigma**2*400**2*(1-v[-1])/g.h + (p.r-sigma**2)*400
    total = g.h * sum(op.apply(v,(0,1)) + (2*p.r-sigma**2)*v)
    assert abs(total-expected) < 1e-9
    up = assemble(p,g,"upwind")
    assert min(up.lower.min(), up.upper.min()) >= 0
