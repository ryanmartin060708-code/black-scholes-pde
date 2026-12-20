from src.models.black_scholes import analytical
from src.solvers.pde_solver import BlackScholesPDESolver
from src.validation.error import errors
from src.validation.convergence import orders
from .common import P, save


def run():
    rows = []
    for scheme in ("central", "upwind"):
        group = []
        for n in (25,50,100,200,400,800,1600):
            # Extrapolate in time only, to isolate spatial error.
            a,b = [BlackScholesPDESolver(P,n,m,scheme=scheme).solve() for m in (500,1000)]
            v = 2*b.values-a.values
            price = 2*b.price-a.price
            group.append(dict(scheme=scheme,cells=n,h=b.grid.h,price=price,
                              error=abs(price-analytical(P)),
                              **errors(v,analytical(P,spot=b.grid.centers),b.grid.h)))
        slopes = orders([r["h"] for r in group],[r["error"] for r in group])
        rows.extend(dict(row,order=slope) for row,slope in zip(group,slopes))
    return save("grid_convergence", rows)


if __name__ == "__main__":
    run()
