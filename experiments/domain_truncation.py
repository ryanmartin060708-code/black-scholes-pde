from dataclasses import replace
from src.validation.comparison import compare
from .common import P, save


def run():
    return save("domain_truncation", [
        dict(s_max=s,sigma=v,**compare(replace(P,sigma=v),s_max=s,n_space=s))
        for v in (.2,.8) for s in (125,150,200,300,400,600,800,1200)])


if __name__ == "__main__":
    run()
