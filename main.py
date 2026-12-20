"""Run the three-way benchmark from the repository root."""
import argparse
import pandas as pd
from src.models.black_scholes import BlackScholesParams
from src.validation.comparison import compare


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name, default in vars(BlackScholesParams()).items():
        parser.add_argument("--" + name, type=float, default=default)
    parser.add_argument("--scheme", choices=["central", "upwind"], default="central")
    parser.add_argument("--paths", type=int, default=200_000,
                        help="Total antithetic paths (even, at least 4)")
    parser.add_argument("--cells", type=int, default=400)
    parser.add_argument("--steps", type=int, default=500)
    parser.add_argument("--s-max", type=float)
    args = parser.parse_args()
    if args.paths < 4 or args.paths % 2:
        parser.error("--paths must be even and at least 4")
    try:
        p = BlackScholesParams(args.S0, args.K, args.r, args.sigma, args.T)
        rows = [compare(p, kind, args.paths, n_space=args.cells, n_time=args.steps,
                        s_max=args.s_max, scheme=args.scheme) for kind in ("call", "put")]
    except ValueError as exc:
        parser.error(str(exc))
    print(pd.DataFrame(rows).set_index("kind").T.to_string())


if __name__ == "__main__":
    main()
