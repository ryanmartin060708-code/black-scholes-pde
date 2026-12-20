import numpy as np
import pytest
from src.models.black_scholes import BlackScholesParams as P, analytical, payoff, parity_residual
from src.solvers.pde_solver import BlackScholesPDESolver as Solver


def test_prices():
    p = P()
    solver = Solver(p)
    c, put = solver.solve(store_history=True), solver.solve("put")
    assert abs(parity_residual(p,c.price,put.price)) < .001
    np.testing.assert_equal(c.history[0],payoff(c.grid.centers,100))
    np.testing.assert_equal(c.history[-1],c.values)
    for sol, kind, direction, cap in [(c,"call",1,c.grid.centers),(put,"put",-1,100*np.exp(-.05))]:
        assert abs(sol.price-analytical(p,kind)) < .01
        assert sol.values.min() >= -1e-9
        assert np.all(sol.values <= cap+.001)
        assert np.min(direction*np.diff(sol.values)) >= -1e-9
        assert np.min(np.diff(sol.values,2)) >= -1e-8


@pytest.mark.parametrize("p",[P(T=0),P(sigma=0),P(S0=0),P(r=-.01,S0=93),P(sigma=.05)])
def test_cases(p):
    for kind in ("call","put"):
        sol = Solver(p,scheme="upwind").solve(kind)
        assert abs(sol.price-analytical(p,kind)) < .25


def test_refinement():
    p = P()
    def err(n,m):
        return abs(Solver(p,n,m).solve().price-analytical(p))
    assert err(200,500) < err(40,500)
    assert 1.8 < err(400,10)/err(400,20) < 2.2
    assert 0 < Solver(p,n_time=1).solve().price < 100
    with pytest.raises(ValueError):
        Solver(p,s_max=100)
