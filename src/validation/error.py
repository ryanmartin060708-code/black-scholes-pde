import numpy as np


def errors(values, reference, h=1.):
    """Relative metrics exclude reference magnitudes below 1e-10."""
    e = abs(np.asarray(values) - reference)
    denom = abs(np.asarray(reference))
    valid = denom > 1e-10
    relative = np.divide(e, denom, out=np.zeros_like(e, dtype=float), where=valid)
    rel = relative[valid].mean() if valid.any() else np.nan
    return dict(mae=e.mean(), rmse=np.sqrt(np.mean(e**2)), max_abs=e.max(),
                l1=h*e.sum(), l2=np.sqrt(h*np.sum(e**2)), linf=e.max(),
                relative=rel, percent=100*rel)


def standardized(diff, se):
    if se == 0:
        return 0. if diff == 0 else np.copysign(np.inf, diff)
    return diff / se
