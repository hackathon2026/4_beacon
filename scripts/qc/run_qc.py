#!/usr/bin/env python
"""Run fMRI QC pipeline on a dataset.

Example usage:
    # Run on SONG dataset
    python scripts/qc/run_qc.py --dataset song --output results/qc/song

    # Run on specific subjects
    python scripts/qc/run_qc.py --dataset song --subjects sub-001,sub-002 --output results/qc/song

    # Skip tSNR computation (faster)
    python scripts/qc/run_qc.py --dataset song --output results/qc/song --skip-tsnr

    # Parallel processing
    python scripts/qc/run_qc.py --dataset song --output results/qc/song --parallel 4
"""

import argparse
import logging
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from beacon.qc import QCPipeline, load_config
from beacon.qc.report import save_all_reports
from beacon.qc.visualize import generate_all_plots

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


def load_demographics(data_dir: Path) -> dict:
    """Load demographics from participants.tsv if available."""
    participants_file = data_dir / "participants.tsv"
    if not participants_file.exists():
        return {}

    import pandas as pd
    df = pd.read_csv(participants_file, sep="\t")

    demographics = {}
    for _, row in df.iterrows():
        subject_id = row.get("participant_id", row.get("subject_id"))
        if subject_id:
            demographics[subject_id] = {
                "age": row.get("age"),
                "sex": row.get("sex"),
            }

    return demographics


def main():
    parser = argparse.ArgumentParser(
        description="Run fMRI QC pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )

    parser.add_argument(
        "--dataset",
        required=True,
        help="Dataset ID (must have config in configs/qc/)",
    )
    parser.add_argument(
        "--config",
        help="Path to custom config file (overrides --dataset)",
    )
    parser.add_argument(
        "--output",
        required=True,
        help="Output directory for QC results",
    )
    parser.add_argument(
        "--subjects",
        help="Comma-separated list of subjects to process",
    )
    parser.add_argument(
        "--parallel",
        type=int,
        default=1,
        help="Number of parallel jobs (default: 1)",
    )
    parser.add_argument(
        "--skip-tsnr",
        action="store_true",
        help="Skip tSNR computation (faster)",
    )
    parser.add_argument(
        "--skip-plots",
        action="store_true",
        help="Skip plot generation",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Verbose output",
    )

    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    # Load config
    if args.config:
        config_path = Path(args.config)
    else:
        config_path = project_root / "configs" / "qc" / f"{args.dataset}.yaml"

    if not config_path.exists():
        logger.error(f"Config file not found: {config_path}")
        sys.exit(1)

    logger.info(f"Loading config from: {config_path}")
    config = load_config(config_path)

    # Initialize pipeline
    pipeline = QCPipeline(config)

    # Determine subjects
    if args.subjects:
        subjects = args.subjects.split(",")
        logger.info(f"Processing {len(subjects)} specified subjects")
    else:
        subjects = pipeline.discover_subjects()
        logger.info(f"Discovered {len(subjects)} subjects")

    # Run QC
    logger.info("Running QC pipeline...")
    results = pipeline.run_all(
        subjects=subjects,
        n_jobs=args.parallel,
        skip_tsnr=args.skip_tsnr,
    )

    # Generate group summary
    logger.info("Generating group summary...")
    group_result = pipeline.generate_group_summary(results)

    # Save reports
    output_dir = Path(args.output)
    logger.info(f"Saving reports to: {output_dir}")
    save_all_reports(results, group_result, output_dir, config["dataset_id"])

    # Generate plots
    if not args.skip_plots:
        logger.info("Generating plots...")
        try:
            demographics = load_demographics(Path(config["data_dir"]))
            generate_all_plots(results, output_dir, demographics)
        except ImportError:
            logger.warning("matplotlib not available, skipping plots")
        except Exception as e:
            logger.warning(f"Failed to generate plots: {e}")

    # Print summary
    print("\n" + "=" * 50)
    print(f"QC COMPLETE: {config['dataset_id']}")
    print("=" * 50)
    print(f"Total subjects: {group_result.n_subjects}")
    print(f"  Pass:    {group_result.n_pass} ({group_result.n_pass/group_result.n_subjects*100:.1f}%)")
    print(f"  Warning: {group_result.n_warning} ({group_result.n_warning/group_result.n_subjects*100:.1f}%)")
    print(f"  Exclude: {group_result.n_exclude} ({group_result.exclusion_rate:.1f}%)")

    if group_result.exclusion_list:
        print("\nExcluded subjects:")
        for item in group_result.exclusion_list:
            print(f"  - {item['subject_id']}: {', '.join(item.get('reasons', []))}")

    print(f"\nReports saved to: {output_dir}")
    print(f"  - Individual: {output_dir}/individual/")
    print(f"  - Summary:    {output_dir}/summary/summary_report.md")
    if not args.skip_plots:
        print(f"  - Figures:    {output_dir}/figures/")


if __name__ == "__main__":
    main()
