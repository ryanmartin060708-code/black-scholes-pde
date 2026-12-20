"""Dashboard regression tests. AppTest runs the Streamlit script without a server."""
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

from dashboard.calculations import Scenario, price_curve, sampling, sensitivities, summary, validation
from dashboard.charts import grid_plot, pricing
from src.models.black_scholes import analytical
from src.validation.comparison import compare

APP = Path(__file__).resolve().parents[1] / "app.py"


@pytest.fixture
def app():
    result = AppTest.from_file(str(APP), default_timeout=60).run()
    assert not result.exception
    return result


def widget(elements, label):
    return next(element for element in elements if element.label == label)


def test_controls(app):
    assert app.metric[0].value == "10.450851"
    widget(app.radio, "Option type").set_value("Put").run()
    assert app.metric[0].value == "5.574031"
    widget(app.number_input, "Asset price").set_value(95.).run()
    assert widget(app.slider, "Asset price slider").value == 95.
    widget(app.slider, "Strike price slider").set_value(105.).run()
    assert widget(app.number_input, "Strike price").value == 105.
    widget(app.slider, "Annual volatility (%)").set_value(30.)
    widget(app.slider, "Risk-free rate (%)").set_value(4.)
    widget(app.slider, "Years to expiration").set_value(.5)
    widget(app.selectbox, "Drift scheme").select("upwind").run()
    assert not app.exception
    assert app.metric[0].value == "12.918873"


def test_all_tabs(app):
    for tab, plots in zip(app.tabs, [1, 3, 4, 4, 3], strict=True):
        app.session_state["section"] = tab.label
        app.run()
        assert not app.exception and not app.error
        assert len(app.get("plotly_chart")) == plots
        assert len(app.download_button) >= 1
        if tab.label == "PDE explorer":
            widget(app.radio, "View").set_value("Heatmap").run()
            widget(app.slider, "Time step from expiry").set_value(0).run()
            assert not app.exception
        if tab.label == "Validation":
            widget(app.button, "Measure again").click().run()
            assert not app.exception
            assert len(app.dataframe[0].value) == 13


def test_advanced_settings(app):
    widget(app.number_input, "Price cells").set_value(100)
    widget(app.number_input, "Time steps").set_value(50)
    widget(app.selectbox, "Simulated paths").select(1000)
    widget(app.number_input, "Random seed").set_value(7)
    widget(app.checkbox, "Antithetic pairs").uncheck().run()
    s = Scenario(cells=100, steps=50, paths=1000, seed=7, paired=False)
    assert app.metric[0].value == f"{s.solve().price:.6f}"
    assert app.metric[2].value == f"{s.simulator().price().price:.6f}"
    widget(app.checkbox, "Set upper price limit").check().run()
    widget(app.number_input, "Upper price limit").set_value(80.).run()
    assert app.error and not app.exception
    widget(app.number_input, "Upper price limit").set_value(500.).run()
    assert not app.error and not app.exception


@pytest.mark.parametrize("kind", ["call", "put"])
def test_dashboard_agrees_with_cli(kind):
    s = Scenario(kind=kind, cells=80, steps=40, paths=10000)
    sol, mc = s.solve(True), s.simulator().price(kind)
    row = summary(s, sol, mc)
    ref = compare(s.p, kind, s.paths, n_space=s.cells, n_time=s.steps)
    for key in ("pde", "mc", "low", "high", "se"):
        assert row[key] == pytest.approx(ref[key])
    curve = price_curve(s, sol)
    np.testing.assert_allclose(curve.pde, sol.history[-1])
    fig = pricing(curve, s, sol, mc)
    assert fig.layout.yaxis.range[1] < 100
    assert len(fig.layout.shapes) == 1
    assert fig.layout.annotations[0].text == "Spot = strike  100.00"
    nearby = replace(s, p=replace(s.p, S0=100.01))
    changed = pricing(curve, nearby, nearby.solve(), nearby.simulator().price(kind))
    assert len(changed.layout.shapes) == 2
    assert len({note.y for note in changed.layout.annotations}) == 2
    for surface in (False, True):
        np.testing.assert_allclose(grid_plot(sol, surface).data[0].z, sol.history)


def test_studies_follow_contract():
    s = Scenario(kind="put", cells=80, steps=40, paths=1000, seed=7)
    s = replace(s, p=replace(s.p, S0=92, sigma=.4, T=2))
    sims = sampling(s)
    assert sims.iloc[-1].price == s.simulator().price(s.kind).price
    for field, group in sensitivities(s).groupby("parameter"):
        match = group[group.value == getattr(s.p, field)]
        assert match.price.item() == pytest.approx(analytical(s.p, s.kind))
    table = validation(s)
    assert (table.ms > 0).all()
    for label in ("Space", "Time"):
        assert table[table.study == label].iloc[-1].price == s.solve().price
