from dataclasses import replace
from src.validation.comparison import compare
from .common import P, save


def run():
    return save("strike_analysis", [
        dict(K=x,**compare(replace(P,K=x),kind,s_max=400))
        for kind in ("call","put") for x in range(50,151,5)])


if __name__ == "__main__":
    run()
