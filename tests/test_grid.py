import numpy as np
import pytest
from src.numerical.grid import Grid


def test_grid():
    g = Grid(10,1,5,10)
    np.testing.assert_allclose(np.diff(g.faces), g.h)
    np.testing.assert_allclose(np.diff(g.times), g.dt)
    np.testing.assert_allclose(g.centers, [1,3,5,7,9])
    assert g.interpolate(9.5, 2*g.centers, (0,20)) == 19
    with pytest.raises(ValueError):
        g.interpolate(11, g.centers, (0,10))
    with pytest.raises(ValueError):
        Grid(10,1,1)
