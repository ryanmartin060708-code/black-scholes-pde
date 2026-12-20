from src.validation.comparison import compare
from .common import P, save
from . import (grid_convergence,
               time_convergence,
               monte_carlo_convergence,
               domain_truncation,
               runtime_analysis,
               strike_analysis,
               volatility_analysis)


def main():
    save("benchmark_comparison",[compare(P,k) for k in ("call","put")])
    for module in (grid_convergence,
                   time_convergence,
                   monte_carlo_convergence,
                   domain_truncation,
                   runtime_analysis,
                   strike_analysis,
                   volatility_analysis):
        module.run()
    from src.visualization.plots import render
    render()


if __name__ == "__main__":
    main()
