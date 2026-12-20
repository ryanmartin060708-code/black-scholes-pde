from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class Grid:
    s_max: float
    T: float
    n_space: int = 400
    n_time: int = 500

    def __post_init__(self):
        if not np.isfinite([self.s_max, self.T]).all() or self.s_max <= 0 or self.T < 0:
            raise ValueError("Invalid domain")
        if any(type(n) is not int for n in (self.n_space, self.n_time)):
            raise ValueError("Grid counts must be integers")
        if self.n_space < 2 or self.n_time < 1:
            raise ValueError("Need at least two cells and one time step")

    @property
    def h(self):
        return self.s_max / self.n_space

    @property
    def dt(self):
        return self.T / self.n_time

    @property
    def faces(self):
        return np.linspace(0, self.s_max, self.n_space + 1)

    @property
    def centers(self):
        return (np.arange(self.n_space) + .5) * self.h

    @property
    def times(self):
        return np.linspace(0, self.T, self.n_time + 1)

    def interpolate(self, s, values, bounds):
        if np.any((np.asarray(s) < 0) | (np.asarray(s) > self.s_max)):
            raise ValueError("Spot outside grid")
        return np.interp(s, np.r_[0, self.centers, self.s_max],
                         np.r_[bounds[0], values, bounds[1]])
