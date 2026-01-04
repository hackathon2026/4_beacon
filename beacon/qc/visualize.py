"""QC Visualization module.

Generates plots for QC metrics:
- FD distribution histogram
- tSNR distribution
- Motion-demographics correlation
- Run-to-run consistency
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import numpy as np

from .results import QCResult, GroupQCResult

# Try to import matplotlib
try:
    import matplotlib
    matplotlib.use("Agg")  # Non-interactive backend
    import matplotlib.pyplot as plt
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False


def check_matplotlib():
    """Check if matplotlib is available."""
    if not HAS_MATPLOTLIB:
        raise ImportError(
            "matplotlib is required for visualization. "
            "Install with: pip install matplotlib"
        )


def plot_fd_distribution(
    results: List[QCResult],
    output_path: Union[str, Path],
    threshold_warning: float = 0.3,
    threshold_exclude: float = 0.5,
) -> None:
    """Plot FD distribution across subjects.

    Args:
        results: List of QCResult objects
        output_path: Path to save the figure
        threshold_warning: Warning threshold line
        threshold_exclude: Exclusion threshold line
    """
    check_matplotlib()

    # Collect mean FD values
    mean_fds = []
    subject_ids = []

    for result in results:
        summary = result.get_summary_metrics()
        if "motion_mean_fd_mean" in summary:
            mean_fds.append(summary["motion_mean_fd_mean"])
            subject_ids.append(result.subject_id)

    if not mean_fds:
        return

    mean_fds = np.array(mean_fds)

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    # Histogram
    ax1 = axes[0]
    ax1.hist(mean_fds, bins=20, edgecolor="black", alpha=0.7)
    ax1.axvline(threshold_warning, color="orange", linestyle="--",
                label=f"Warning ({threshold_warning} mm)")
    ax1.axvline(threshold_exclude, color="red", linestyle="--",
                label=f"Exclude ({threshold_exclude} mm)")
    ax1.set_xlabel("Mean FD (mm)")
    ax1.set_ylabel("Count")
    ax1.set_title("FD Distribution")
    ax1.legend()

    # Bar plot sorted by FD
    ax2 = axes[1]
    sorted_idx = np.argsort(mean_fds)
    colors = []
    for fd in mean_fds[sorted_idx]:
        if fd >= threshold_exclude:
            colors.append("red")
        elif fd >= threshold_warning:
            colors.append("orange")
        else:
            colors.append("green")

    bars = ax2.bar(range(len(mean_fds)), mean_fds[sorted_idx], color=colors)
    ax2.axhline(threshold_warning, color="orange", linestyle="--", alpha=0.7)
    ax2.axhline(threshold_exclude, color="red", linestyle="--", alpha=0.7)
    ax2.set_xlabel("Subject (sorted)")
    ax2.set_ylabel("Mean FD (mm)")
    ax2.set_title("Mean FD by Subject")

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close()


def plot_tsnr_distribution(
    results: List[QCResult],
    output_path: Union[str, Path],
    threshold_warning: float = 40,
    threshold_exclude: float = 30,
) -> None:
    """Plot tSNR distribution across subjects.

    Args:
        results: List of QCResult objects
        output_path: Path to save the figure
        threshold_warning: Warning threshold line
        threshold_exclude: Exclusion threshold line
    """
    check_matplotlib()

    # Collect mean tSNR values
    mean_tsnrs = []
    subject_ids = []

    for result in results:
        summary = result.get_summary_metrics()
        if "tsnr_mean_tsnr_mean" in summary:
            mean_tsnrs.append(summary["tsnr_mean_tsnr_mean"])
            subject_ids.append(result.subject_id)

    if not mean_tsnrs:
        return

    mean_tsnrs = np.array(mean_tsnrs)

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    # Histogram
    ax1 = axes[0]
    ax1.hist(mean_tsnrs, bins=20, edgecolor="black", alpha=0.7, color="steelblue")
    ax1.axvline(threshold_warning, color="orange", linestyle="--",
                label=f"Warning ({threshold_warning})")
    ax1.axvline(threshold_exclude, color="red", linestyle="--",
                label=f"Exclude ({threshold_exclude})")
    ax1.set_xlabel("Mean tSNR")
    ax1.set_ylabel("Count")
    ax1.set_title("tSNR Distribution")
    ax1.legend()

    # Bar plot sorted by tSNR
    ax2 = axes[1]
    sorted_idx = np.argsort(mean_tsnrs)[::-1]  # Descending (high is good)
    colors = []
    for tsnr in mean_tsnrs[sorted_idx]:
        if tsnr <= threshold_exclude:
            colors.append("red")
        elif tsnr <= threshold_warning:
            colors.append("orange")
        else:
            colors.append("steelblue")

    ax2.bar(range(len(mean_tsnrs)), mean_tsnrs[sorted_idx], color=colors)
    ax2.axhline(threshold_warning, color="orange", linestyle="--", alpha=0.7)
    ax2.axhline(threshold_exclude, color="red", linestyle="--", alpha=0.7)
    ax2.set_xlabel("Subject (sorted)")
    ax2.set_ylabel("Mean tSNR")
    ax2.set_title("Mean tSNR by Subject")

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close()


def plot_motion_demographics(
    results: List[QCResult],
    demographics: Dict[str, Dict[str, Any]],
    output_path: Union[str, Path],
) -> None:
    """Plot motion vs demographics (age, sex).

    Args:
        results: List of QCResult objects
        demographics: Dictionary mapping subject_id to demographic info
        output_path: Path to save the figure
    """
    check_matplotlib()

    # Collect data
    data = []
    for result in results:
        summary = result.get_summary_metrics()
        if "motion_mean_fd_mean" in summary:
            subj_id = result.subject_id
            if subj_id in demographics:
                demo = demographics[subj_id]
                data.append({
                    "subject": subj_id,
                    "mean_fd": summary["motion_mean_fd_mean"],
                    "age": demo.get("age"),
                    "sex": demo.get("sex"),
                })

    if not data:
        return

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    # Motion vs Age
    ax1 = axes[0]
    ages = [d["age"] for d in data if d["age"] is not None]
    fds_age = [d["mean_fd"] for d in data if d["age"] is not None]

    if ages:
        ax1.scatter(ages, fds_age, alpha=0.7)
        # Add regression line
        if len(ages) > 2:
            z = np.polyfit(ages, fds_age, 1)
            p = np.poly1d(z)
            ax1.plot(sorted(ages), p(sorted(ages)), "r--", alpha=0.5)
            # Compute correlation
            corr = np.corrcoef(ages, fds_age)[0, 1]
            ax1.set_title(f"Motion vs Age (r = {corr:.3f})")
        else:
            ax1.set_title("Motion vs Age")
        ax1.set_xlabel("Age")
        ax1.set_ylabel("Mean FD (mm)")

    # Motion by Sex
    ax2 = axes[1]
    sexes = [d["sex"] for d in data if d["sex"] is not None]
    fds_sex = [d["mean_fd"] for d in data if d["sex"] is not None]

    if sexes:
        # Group by sex
        sex_groups = {}
        for sex, fd in zip(sexes, fds_sex):
            if sex not in sex_groups:
                sex_groups[sex] = []
            sex_groups[sex].append(fd)

        positions = list(range(len(sex_groups)))
        labels = list(sex_groups.keys())
        box_data = [sex_groups[label] for label in labels]

        ax2.boxplot(box_data, labels=labels)
        ax2.set_xlabel("Sex")
        ax2.set_ylabel("Mean FD (mm)")
        ax2.set_title("Motion by Sex")

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close()


def plot_run_consistency(
    results: List[QCResult],
    output_path: Union[str, Path],
) -> None:
    """Plot run-to-run consistency for multi-run datasets.

    Args:
        results: List of QCResult objects
        output_path: Path to save the figure
    """
    check_matplotlib()

    # Collect per-run FD for each subject
    subject_run_fds = {}

    for result in results:
        run_fds = []
        for run in result.runs:
            if "motion" in run.metrics and "mean_fd" in run.metrics["motion"]:
                run_fds.append(run.metrics["motion"]["mean_fd"].value)

        if run_fds:
            subject_run_fds[result.subject_id] = run_fds

    if not subject_run_fds:
        return

    # Find max number of runs
    max_runs = max(len(fds) for fds in subject_run_fds.values())

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    # Run FD across subjects (line plot)
    ax1 = axes[0]
    for subject_id, fds in subject_run_fds.items():
        ax1.plot(range(1, len(fds) + 1), fds, "o-", alpha=0.5, markersize=3)
    ax1.set_xlabel("Run")
    ax1.set_ylabel("Mean FD (mm)")
    ax1.set_title("FD Across Runs (per subject)")
    ax1.set_xticks(range(1, max_runs + 1))

    # Run-to-run variability (std across runs)
    ax2 = axes[1]
    variabilities = [np.std(fds) for fds in subject_run_fds.values() if len(fds) > 1]
    if variabilities:
        ax2.hist(variabilities, bins=15, edgecolor="black", alpha=0.7)
        ax2.set_xlabel("Std of FD across runs (mm)")
        ax2.set_ylabel("Count")
        ax2.set_title("Run-to-Run Variability")
        ax2.axvline(np.median(variabilities), color="red", linestyle="--",
                    label=f"Median: {np.median(variabilities):.3f}")
        ax2.legend()

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close()


def generate_all_plots(
    results: List[QCResult],
    output_dir: Union[str, Path],
    demographics: Optional[Dict[str, Dict[str, Any]]] = None,
) -> None:
    """Generate all QC visualization plots.

    Args:
        results: List of QCResult objects
        output_dir: Directory to save figures
        demographics: Optional demographics dictionary
    """
    output_dir = Path(output_dir)
    figures_dir = output_dir / "figures"
    figures_dir.mkdir(parents=True, exist_ok=True)

    try:
        # FD distribution
        plot_fd_distribution(results, figures_dir / "fd_distribution.png")

        # tSNR distribution
        plot_tsnr_distribution(results, figures_dir / "tsnr_distribution.png")

        # Run consistency (for multi-run datasets)
        plot_run_consistency(results, figures_dir / "run_consistency.png")

        # Motion-demographics (if available)
        if demographics:
            plot_motion_demographics(
                results, demographics, figures_dir / "motion_demographics.png"
            )

    except Exception as e:
        import logging
        logging.warning(f"Failed to generate some plots: {e}")
