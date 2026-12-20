"""Regression checks for the included experiment snapshot."""
import numpy as np
import pandas as pd
from PIL import Image
from experiments.common import ROOT


def read(name):
    return pd.read_csv(ROOT / "data" / (name + ".csv"))


def test_convergence_tables():
    spatial = read("grid_convergence").groupby("scheme").tail(1).set_index("scheme")
    assert abs(spatial.loc["central","order"]-2) < .05
    assert abs(spatial.loc["upwind","order"]-1) < .15
    assert abs(read("time_convergence").order.iloc[-1]-1) < .01
    mc = read("monte_carlo_convergence")
    for _, rows in mc.groupby("paired"):
        means = rows.groupby("paths").se.mean()
        assert .009 < means.iloc[-1]/means.iloc[0] < .011


def test_sweep_tables():
    for name,count in [("benchmark_comparison",2),("strike_analysis",42),
                       ("volatility_analysis",40),("domain_truncation",16)]:
        df = read(name)
        assert len(df) == count
        assert np.isfinite(df[["analytical","pde","mc","se"]]).all().all()
        np.testing.assert_allclose(abs(df.pde-df.analytical),df.pde_error,atol=1e-12)
    timing = read("runtime_analysis")
    assert (timing[["seconds","peak_bytes"]] > 0).all().all()


def test_figures():
    plots = list((ROOT/"plots").glob("*.png"))
    assert len(plots) >= 21
    for path in plots:
        with Image.open(path) as image:
            assert image.width >= 900
            image.verify()
