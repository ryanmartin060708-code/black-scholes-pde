import numpy as np
import pytest
from src.models.black_scholes import BlackScholesParams as P, analytical
from src.monte_carlo.simulator import MonteCarloPricer as MC


@pytest.mark.parametrize("kind", ["call","put"])
def test_sampling(kind):
    plain = MC(P()).price(kind)
    paired = MC(P(),antithetic=True).price(kind)
    assert paired.observations == 50000
    assert paired.standard_error < plain.standard_error
    for result in (plain,paired):
        assert abs(result.price-analytical(P(),kind)) < 4*result.standard_error
    batch = MC(P(),batch_size=371).price(kind)
    np.testing.assert_allclose([plain.price,plain.standard_error],[batch.price,batch.standard_error])
    assert MC(P()).price(kind) == plain


def test_simulation():
    mc = MC(P(), 100, antithetic=True)
    z = np.random.default_rng(42).standard_normal(50)
    x = sum(np.maximum(mc.terminal(u)-100,0) for u in (z,-z))*np.exp(-.05)/2
    assert mc.price().standard_error == pytest.approx(x.std(ddof=1)/np.sqrt(50))
    paths = mc.paths(5000,20)
    np.testing.assert_equal(paths[:,0],100)
    assert abs(paths[:,-1].mean()-100*np.exp(.05)) < 1.5
    with pytest.raises(ValueError):
        MC(P(),5,antithetic=True)
