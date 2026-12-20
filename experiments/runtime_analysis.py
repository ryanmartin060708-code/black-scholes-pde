import platform
import sys
import tracemalloc
from statistics import median
from time import perf_counter
import numpy as np
import scipy
from src.models.black_scholes import analytical
from src.monte_carlo.simulator import MonteCarloPricer
from src.solvers.pde_solver import BlackScholesPDESolver
from .common import P, save, ROOT


def measure(method, fn, **inputs):
    fn()
    times = []
    for _ in range(5):
        start = perf_counter()
        value = fn()
        times.append(perf_counter()-start)
    tracemalloc.start()
    fn()
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return dict(method=method,seconds=median(times),peak_bytes=peak,
                error=abs(value-analytical(P)),price=value,**inputs)


def run():
    rows = [measure("formula",lambda: analytical(P))]
    for n,m in [(100,500),(200,500),(400,500),(800,500),(400,125),(400,250),(400,1000)]:
        rows.append(measure("PDE",lambda: BlackScholesPDESolver(P,n,m).solve().price,
                            cells=n,steps=m))
    for n in (1000,10000,100000,1000000):
        rows.append(measure("MC",lambda: MonteCarloPricer(P,n,antithetic=True).price().price,
                            paths=n))
    data = save("runtime_analysis",rows)
    (ROOT/"data/environment.txt").write_text(
        f"{platform.platform()} {platform.processor()}\nPython {sys.version}\n"
        f"NumPy {np.__version__} SciPy {scipy.__version__}\n",encoding="utf8")
    return data


if __name__ == "__main__":
    run()
