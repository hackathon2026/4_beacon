"""Command-line interface for BEACON."""

import argparse
import sys
from pathlib import Path

from beacon import __version__


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        prog="beacon",
        description="BEACON: Benchmark for Ecological Assessment of Cognitive/Neural function",
    )
    parser.add_argument(
        "--version", action="version", version=f"beacon {__version__}"
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # run command
    run_parser = subparsers.add_parser("run", help="Run a benchmark")
    run_parser.add_argument(
        "--benchmark", "-b", required=True, help="Benchmark ID (e.g., BM-SEX)"
    )
    run_parser.add_argument(
        "--model", "-m", required=True, help="Model ID (e.g., ridge)"
    )
    run_parser.add_argument(
        "--dataset", "-d", required=True, help="Dataset ID (e.g., narratives)"
    )
    run_parser.add_argument(
        "--output", "-o", default="./results", help="Output directory"
    )

    # list command
    list_parser = subparsers.add_parser("list", help="List available components")
    list_parser.add_argument(
        "component",
        choices=["datasets", "benchmarks", "models"],
        help="Component type to list",
    )

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        return 0

    if args.command == "run":
        print(f"[BEACON] Running benchmark: {args.benchmark}")
        print(f"  Model: {args.model}")
        print(f"  Dataset: {args.dataset}")
        print(f"  Output: {args.output}")
        print("\n[TODO] Benchmark execution not yet implemented")
        print("[INFO] This is Alpha milestone - E01 complete!")
        return 0

    if args.command == "list":
        print(f"[BEACON] Listing {args.component}...")
        print("[TODO] Registry not yet populated")
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
