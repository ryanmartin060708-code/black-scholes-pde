import numpy as np
import pytest
from src.models.black_scholes import BlackScholesParams
from src.numerical.boundary_conditions import boundaries


@pytest.mark.parametrize("t", [0,.5,1])
def test_limits(t):
    p = BlackScholesParams()
    k = np.exp(-.05*t)*100
    assert boundaries(p,"call",400,t) == (0,400-k)
    assert boundaries(p,"put",400,t) == (k,0)
