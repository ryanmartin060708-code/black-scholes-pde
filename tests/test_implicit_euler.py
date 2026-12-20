import numpy as np
from src.numerical.finite_volume import Operator
from src.numerical.implicit_euler import ImplicitEuler


def test_step():
    op = Operator(np.ones(1),np.array([-3.,-3.]),np.ones(1),2,2)
    v = np.array([2.,4.])
    w = ImplicitEuler(op,.1).step(v,(0,6))
    np.testing.assert_allclose(w-v,.1*op.apply(w,(0,6)))
    np.testing.assert_equal(v,[2,4])
