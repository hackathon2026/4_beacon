#!/usr/bin/env python
"""Launch script for BEACON web platform."""

import argparse
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from beacon.web.app import create_app
from beacon.web.config import WebConfig


def main():
    parser = argparse.ArgumentParser(
        description="Launch BEACON web platform",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )

    # Server settings
    parser.add_argument(
        "--port", "-p",
        type=int,
        default=7860,
        help="Server port",
    )
    parser.add_argument(
        "--server-name",
        type=str,
        default="0.0.0.0",
        help="Server name (use 0.0.0.0 for external access)",
    )
    parser.add_argument(
        "--share",
        action="store_true",
        help="Create public Gradio link",
    )

    # Data settings
    parser.add_argument(
        "--results-dir",
        type=str,
        default="results",
        help="Directory containing result YAML files",
    )
    parser.add_argument(
        "--cache-refresh",
        type=int,
        default=300,
        help="Cache refresh interval in seconds",
    )

    # Feature flags
    parser.add_argument(
        "--no-submit",
        action="store_true",
        help="Disable submission tab",
    )

    args = parser.parse_args()

    # Create configuration
    config = WebConfig(
        results_dir=args.results_dir,
        cache_refresh_seconds=args.cache_refresh,
        server_name=args.server_name,
        server_port=args.port,
        share=args.share,
        enable_submission=not args.no_submit,
    )

    print(f"""
╔══════════════════════════════════════════════════════════════╗
║                    🧠 BEACON Web Platform                    ║
╠══════════════════════════════════════════════════════════════╣
║  Server: http://{config.server_name}:{config.server_port}                             ║
║  Results: {config.results_dir:<50} ║
║  Cache TTL: {config.cache_refresh_seconds}s                                          ║
║  Submission: {'Enabled' if config.enable_submission else 'Disabled':<48} ║
╚══════════════════════════════════════════════════════════════╝
    """)

    # Create and launch app
    app = create_app(config)
    app.launch(
        server_name=config.server_name,
        server_port=config.server_port,
        share=config.share,
    )


if __name__ == "__main__":
    main()
