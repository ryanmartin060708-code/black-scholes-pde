from src.models.black_scholes import analytical
from src.monte_carlo.simulator import MonteCarloPricer
from .common import P, save


def run():
    rows = []
    for paired in (False,True):
        for n in (100,1000,10000,100000,1000000):
            for seed in range(30):
                e = MonteCarloPricer(P,n,seed,paired).price()
                low,high = e.confidence_interval
                rows.append(dict(paired=paired,paths=n,seed=seed,price=e.price,se=e.standard_error,
                                 error=abs(e.price-analytical(P)),low=low,high=high,
                                 covered=low <= analytical(P) <= high))
    return save("monte_carlo_convergence",rows)


if __name__ == "__main__":
    run()
