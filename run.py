"""Run a single case study or the complete analysis from the repository root."""

import argparse
from importlib import import_module

from sources import SOURCES, archive, get_data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", nargs="?", choices=["all", *SOURCES], default="all")
    parser.add_argument("--download", action="store_true", help="Fetch missing ZIPs from Kaggle")
    args = parser.parse_args()
    for name in SOURCES if args.study == "all" else [args.study]:
        print(f"\n=== {name.upper()} ===")
        if args.download:
            get_data(name)
        if not archive(name).exists():
            raise SystemExit(
                f"Missing {archive(name).name}. Re-run with --download or see the README."
            )
        import_module(name + ".analyse").main()


if __name__ == "__main__":
    main()
