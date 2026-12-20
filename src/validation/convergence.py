import numpy as np


def orders(steps, errors):
    """Local log slopes for arbitrary refinement ratios."""
    h, e = np.asarray(steps), np.asarray(errors)
    with np.errstate(divide="ignore", invalid="ignore"):
        p = np.diff(np.log(e)) / np.diff(np.log(h))
    return np.r_[np.nan, np.where(np.isfinite(p), p, np.nan)]
