import numpy as np
from src.models.black_scholes import BlackScholesParams, analytical
from src.solvers.pde_solver import BlackScholesPDESolver


def test_spatial_order_on_aligned_meshes():
    p = BlackScholesParams()
    errors = []
    for n in (100,200,400):
        a,b = [BlackScholesPDESolver(p,n,m).solve().price for m in (100,200)]
        errors.append(abs(2*b-a-analytical(p)))
    np.testing.assert_allclose(np.diff(np.log2(errors)), -2, atol=.06)


def test_upwind_preserves_nonnegativity_in_low_volatility_case():
    p = BlackScholesParams(sigma=.01,r=.15)
    result = BlackScholesPDESolver(p,200,100,scheme="upwind").solve(store_history=True)
    assert np.min(result.history) >= 0
    assert np.min(np.diff(result.history,axis=1)) >= -1e-10
