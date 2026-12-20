from src.solvers.pde_solver import BlackScholesPDESolver
from src.models.black_scholes import analytical
from src.validation.convergence import orders
from .common import P, save


def run():
    rows = []
    for m in (10,20,40,80,160,320,640,1280,2560):
        s = BlackScholesPDESolver(P,800,m).solve()
        rows.append(dict(steps=m,dt=s.grid.dt,price=s.price,error=abs(s.price-analytical(P))))
    for a,b in zip(rows,rows[1:]):
        a["difference"] = abs(a["price"]-b["price"])
    group = rows[:-1]
    for row,order in zip(group,orders([r["dt"] for r in group],[r["difference"] for r in group])):
        row["order"] = order
    return save("time_convergence",group)


if __name__ == "__main__":
    run()
