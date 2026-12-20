from dataclasses import replace
from src.validation.comparison import compare
from .common import P, save


def run():
    return save("volatility_analysis", [
        dict(sigma=x,**compare(replace(P,sigma=x),kind,s_max=400))
        for kind in ("call","put") for x in [i/20 for i in range(1,21)]])


if __name__ == "__main__":
    run()
