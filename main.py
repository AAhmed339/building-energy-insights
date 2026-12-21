"""Building Energy Insights: reproducible analysis of SYNTHETIC hourly energy data.

Usage:
    python main.py                # analyse the bundled dataset and refresh all outputs
    python main.py --regenerate   # rebuild the seeded dataset first
    python main.py --no-png       # skip the static dashboard image
"""
import argparse

from energy_insights.pipeline import run


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--regenerate", action="store_true", help="rebuild data/synthetic_energy_hourly.csv")
    parser.add_argument("--no-png", action="store_true", help="skip output/energy_dashboard.png")
    args = parser.parse_args(argv)
    result = run(regenerate=args.regenerate, png=not args.no_png)
    print(result["report"])


if __name__ == "__main__":
    main()
