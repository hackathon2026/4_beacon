"""QC Report generation module.

Generates Markdown and YAML reports for individual subjects and group summaries.
"""

from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from .results import QCResult, GroupQCResult


class QCReportGenerator:
    """Generates QC reports in Markdown and YAML formats.

    Produces:
    - Individual subject reports (qc_report.md)
    - Group summary report (summary_report.md)
    - Exclusion list (exclusion_list.yaml)
    """

    # QC Metric explanations with scientific rationale
    METRIC_EXPLANATIONS = {
        "framewise_displacement": {
            "name": "Framewise Displacement (FD)",
            "what": "Frame-to-frame head movement calculated as the sum of absolute "
                    "translations (mm) and rotations (converted to mm at 50mm radius).",
            "why": "Head motion causes spin-history artifacts where previously excited "
                   "spins move into/out of imaging slices, creating spurious signal changes. "
                   "Motion also causes geometric distortions and signal dropout. Even small "
                   "movements (~0.1mm) can significantly impact functional connectivity estimates, "
                   "often creating distance-dependent artifacts (closer regions appear more correlated).",
            "threshold_warning": 0.3,
            "threshold_exclude": 0.5,
            "threshold_rationale": "Power et al. (2012, NeuroImage) established 0.5mm as a conservative "
                                   "threshold for frame censoring. Parkes et al. (2018, NeuroImage) meta-analysis "
                                   "of 35 motion correction pipelines found that mean FD > 0.3mm significantly "
                                   "impacts connectivity estimates even after correction. We use 0.3mm as warning "
                                   "and 0.5mm as exclusion threshold.",
            "references": [
                "Power et al. (2012). NeuroImage 59(3):2142-54. doi:10.1016/j.neuroimage.2011.10.018",
                "Parkes et al. (2018). NeuroImage 171:415-436. doi:10.1016/j.neuroimage.2017.12.073",
            ],
        },
        "dvars": {
            "name": "DVARS (Derivative of RMS Variance)",
            "what": "Temporal derivative of the BOLD signal, measuring the rate of change "
                    "in image intensity across the brain from one frame to the next. "
                    "Standardized DVARS (std_dvars) is normalized to have mean ~1.",
            "why": "DVARS detects signal intensity changes that may be caused by motion, "
                   "scanner artifacts, or physiological noise. Unlike FD which measures "
                   "estimated motion, DVARS directly measures signal changes, catching "
                   "artifacts that motion parameters might miss (e.g., spin-history effects, "
                   "signal dropout). High DVARS frames often correspond to motion but can "
                   "also indicate hardware issues or physiological events.",
            "threshold_warning": 1.5,
            "threshold_exclude": 2.0,
            "threshold_rationale": "Standardized DVARS > 1.5 indicates frames with unusually "
                                   "high signal change. Power et al. (2014) recommended using "
                                   "DVARS alongside FD for comprehensive artifact detection. "
                                   "We use std_dvars > 1.5 as warning (moderate artifact) and "
                                   "> 2.0 as indicating severe artifacts.",
            "references": [
                "Power et al. (2014). NeuroImage 84:320-341. doi:10.1016/j.neuroimage.2013.08.048",
                "Afyouni & Nichols (2018). NeuroImage 181:414-430. doi:10.1016/j.neuroimage.2018.07.003",
            ],
        },
        "tsnr": {
            "name": "Temporal Signal-to-Noise Ratio (tSNR)",
            "what": "Ratio of the mean BOLD signal to its standard deviation over time "
                    "at each voxel. Higher tSNR indicates more stable signal.",
            "why": "tSNR determines the statistical power to detect activations. Low tSNR "
                   "means high temporal variability (noise), which reduces sensitivity to "
                   "detect true BOLD responses. tSNR varies by brain region (lower in "
                   "orbitofrontal/temporal due to susceptibility artifacts) and is affected "
                   "by scanner quality, head coil, and acquisition parameters.",
            "threshold_warning": 40,
            "threshold_exclude": 30,
            "threshold_rationale": "Murphy et al. (2007) demonstrated that tSNR < 40 substantially "
                                   "reduces detection power for typical fMRI activations. tSNR < 30 "
                                   "indicates severely compromised data quality. Note: these thresholds "
                                   "are for gray matter; CSF and white matter regions naturally have "
                                   "different tSNR values.",
            "references": [
                "Murphy et al. (2007). NeuroImage 34(2):542-9. doi:10.1016/j.neuroimage.2006.09.022",
                "Triantafyllou et al. (2005). NeuroImage 26(1):243-50. doi:10.1016/j.neuroimage.2005.01.016",
            ],
        },
        "max_fd": {
            "name": "Maximum Framewise Displacement",
            "what": "The highest single-frame FD value across the entire run.",
            "why": "Even a single large motion spike can corrupt surrounding timepoints "
                   "due to spin-history effects. Large spikes may indicate subject "
                   "discomfort, startle responses, or task-related head movements. "
                   "High max FD with low mean FD suggests discrete motion events "
                   "that might be addressable with censoring.",
            "threshold_warning": 3.0,
            "threshold_exclude": 5.0,
            "threshold_rationale": "Max FD > 3mm indicates a substantial motion event that "
                                   "likely corrupted several surrounding volumes. > 5mm "
                                   "suggests a severe event (possible head jerk or movement) "
                                   "that may have caused lasting artifacts in the run.",
            "references": [
                "Siegel et al. (2014). Cereb Cortex 24(3):663-76. doi:10.1093/cercor/bhs352",
            ],
        },
        "pct_high_motion": {
            "name": "Percent High Motion Frames",
            "what": "Percentage of frames exceeding the FD threshold (default: 0.3mm).",
            "why": "High percentage indicates sustained motion throughout the scan rather "
                   "than isolated events. > 20% high motion frames means substantial data "
                   "loss if censoring is applied, potentially affecting statistical power "
                   "and connectivity estimation reliability.",
            "threshold_warning": 20,
            "threshold_exclude": 30,
            "threshold_rationale": "If > 20% of frames exceed motion threshold, censoring "
                                   "removes significant data. > 30% leaves too few frames "
                                   "for reliable analysis. Based on Power et al. (2014) "
                                   "recommendations for minimum usable frames.",
            "references": [
                "Power et al. (2014). NeuroImage 84:320-341. doi:10.1016/j.neuroimage.2013.08.048",
            ],
        },
    }

    def __init__(self, dataset_id: str, config: dict = None):
        """Initialize report generator.

        Args:
            dataset_id: Dataset identifier for report headers
            config: Optional config dict with custom thresholds
        """
        self.dataset_id = dataset_id
        self.config = config or {}

    def generate_individual_report(
        self,
        result: QCResult,
        output_path: Union[str, Path],
    ) -> None:
        """Generate individual subject Markdown report.

        Args:
            result: QCResult for the subject
            output_path: Path to save the report
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        lines = []

        # Header
        lines.append(f"# QC Report: {result.subject_id}")
        lines.append("")
        lines.append(f"> **Status**: {self._status_badge(result.overall_status)}")
        lines.append(f"> **Dataset**: {result.dataset_id}")
        lines.append(f"> **Generated**: {result.timestamp[:10]}")
        lines.append("")

        # Summary table
        lines.append("## Summary")
        lines.append("")
        lines.append("| Metric | Value | Threshold | Status |")
        lines.append("|--------|-------|-----------|--------|")

        # Get summary metrics
        summary = result.get_summary_metrics()

        # Motion summary
        if "motion_mean_fd_mean" in summary:
            mean_fd = summary["motion_mean_fd_mean"]
            lines.append(
                f"| Mean FD (all runs) | {mean_fd:.3f} mm | < 0.3 | "
                f"{self._status_badge('pass' if mean_fd < 0.3 else 'warning' if mean_fd < 0.5 else 'exclude')} |"
            )

        # tSNR summary
        if "tsnr_mean_tsnr_mean" in summary:
            mean_tsnr = summary["tsnr_mean_tsnr_mean"]
            lines.append(
                f"| Mean tSNR | {mean_tsnr:.1f} | > 40 | "
                f"{self._status_badge('pass' if mean_tsnr > 40 else 'warning' if mean_tsnr > 30 else 'exclude')} |"
            )

        # Run count
        lines.append(f"| Runs | {len(result.runs)} | - | - |")
        lines.append("")

        # Issues
        if result.exclusion_reasons or result.warning_reasons:
            lines.append("## Issues")
            lines.append("")

            if result.exclusion_reasons:
                lines.append("**Exclusion reasons:**")
                for reason in result.exclusion_reasons:
                    lines.append(f"- {reason}")
                lines.append("")

            if result.warning_reasons:
                lines.append("**Warnings:**")
                for reason in result.warning_reasons:
                    lines.append(f"- {reason}")
                lines.append("")

        # Run-by-run details
        lines.append("## Run-by-Run Details")
        lines.append("")

        for run in result.runs:
            lines.append(f"### {run.run_id}")
            lines.append("")
            lines.append(f"**Status**: {self._status_badge(run.status)}")
            lines.append("")

            # Motion metrics
            if "motion" in run.metrics:
                motion = run.metrics["motion"]
                motion_str = []
                if "mean_fd" in motion:
                    motion_str.append(f"Mean FD = {motion['mean_fd'].value:.3f} mm")
                if "mean_std_dvars" in motion:
                    motion_str.append(f"DVARS = {motion['mean_std_dvars'].value:.2f} (std)")
                if "pct_high_motion" in motion:
                    motion_str.append(f"High motion = {motion['pct_high_motion'].value:.1f}%")
                if motion_str:
                    lines.append(f"- **Motion**: {', '.join(motion_str)}")

            # tSNR metrics
            if "tsnr" in run.metrics:
                tsnr = run.metrics["tsnr"]
                if "mean_tsnr" in tsnr:
                    lines.append(f"- **tSNR**: {tsnr['mean_tsnr'].value:.1f}")

            # Issues for this run
            if run.issues:
                lines.append(f"- **Issues**: {'; '.join(run.issues)}")

            lines.append("")

        # Recommendations
        lines.append("## Recommendations")
        lines.append("")
        if result.overall_status == "pass":
            lines.append("No action required. Data quality is acceptable.")
        elif result.overall_status == "warning":
            lines.append("Review the warnings above. Consider:")
            lines.append("- Using motion scrubbing during analysis")
            lines.append("- Including motion as a covariate")
        else:
            lines.append("**This subject is recommended for exclusion.**")
            lines.append("")
            lines.append("Reasons:")
            for reason in result.exclusion_reasons:
                lines.append(f"- {reason}")

        lines.append("")
        lines.append("---")
        lines.append(f"*Generated by BEACON QC Pipeline v{result.qc_version}*")

        # Write file
        with open(output_path, "w") as f:
            f.write("\n".join(lines))

    def generate_group_summary(
        self,
        results: List[QCResult],
        group_result: GroupQCResult,
        output_path: Union[str, Path],
    ) -> None:
        """Generate group summary Markdown report.

        Args:
            results: List of individual QCResult objects
            group_result: GroupQCResult summary
            output_path: Path to save the report
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        lines = []

        # Header
        lines.append(f"# {self.dataset_id.upper()} QC Summary")
        lines.append("")
        lines.append(f"> **Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        lines.append(f"> **Total Subjects**: {group_result.n_subjects}")
        lines.append(f"> **Pipeline**: BEACON QC v1.0")
        lines.append("")

        # Table of Contents
        lines.append("## Table of Contents")
        lines.append("1. [Overview](#overview)")
        lines.append("2. [Motion Statistics](#motion-statistics)")
        lines.append("3. [Exclusion List](#exclusion-list)")
        lines.append("4. [Warning List](#warning-list)")
        lines.append("5. [All Subjects](#all-subjects)")
        lines.append("6. [QC Methodology & Threshold Rationale](#qc-methodology--threshold-rationale)")
        lines.append("")

        # Overview table
        lines.append("## Overview")
        lines.append("")
        lines.append("| Status | Count | % |")
        lines.append("|--------|-------|---|")
        lines.append(
            f"| {self._status_badge('pass')} Pass | {group_result.n_pass} | "
            f"{group_result.n_pass / group_result.n_subjects * 100:.1f}% |"
        )
        lines.append(
            f"| {self._status_badge('warning')} Warning | {group_result.n_warning} | "
            f"{group_result.n_warning / group_result.n_subjects * 100:.1f}% |"
        )
        lines.append(
            f"| {self._status_badge('exclude')} Exclude | {group_result.n_exclude} | "
            f"{group_result.exclusion_rate:.1f}% |"
        )
        lines.append("")

        # Motion statistics
        if group_result.motion_stats:
            lines.append("## Motion Statistics")
            lines.append("")
            lines.append("| Metric | Mean | Std | Min | Max |")
            lines.append("|--------|------|-----|-----|-----|")

            for metric_name, stats in group_result.motion_stats.items():
                lines.append(
                    f"| {metric_name} | {stats['mean']:.3f} | {stats['std']:.3f} | "
                    f"{stats['min']:.3f} | {stats['max']:.3f} |"
                )
            lines.append("")

        # Exclusion list
        if group_result.exclusion_list:
            lines.append("## Exclusion List")
            lines.append("")
            for item in group_result.exclusion_list:
                lines.append(f"### {item['subject_id']}")
                for reason in item.get("reasons", []):
                    lines.append(f"- {reason}")
                lines.append("")

        # Warning list
        if group_result.warning_list:
            lines.append("## Warning List")
            lines.append("")
            for item in group_result.warning_list:
                lines.append(f"- **{item['subject_id']}**: {', '.join(item.get('reasons', []))}")
            lines.append("")

        # All subjects table
        lines.append("## All Subjects")
        lines.append("")
        lines.append("| Subject | Status | Mean FD | Runs | Issues |")
        lines.append("|---------|--------|---------|------|--------|")

        for result in sorted(results, key=lambda r: r.subject_id):
            summary = result.get_summary_metrics()
            mean_fd = summary.get("motion_mean_fd_mean", 0)
            n_runs = len(result.runs)
            issues = len(result.exclusion_reasons) + len(result.warning_reasons)

            lines.append(
                f"| {result.subject_id} | {self._status_badge(result.overall_status)} | "
                f"{mean_fd:.3f} | {n_runs} | {issues if issues > 0 else '-'} |"
            )

        lines.append("")

        # Add methodology section with metric explanations
        lines.extend(self._generate_methodology_section())

        lines.append("---")
        lines.append("*Generated by BEACON QC Pipeline*")

        # Write file
        with open(output_path, "w") as f:
            f.write("\n".join(lines))

    def _status_badge(self, status: str) -> str:
        """Convert status to badge/emoji.

        Args:
            status: 'pass', 'warning', or 'exclude'

        Returns:
            Badge string
        """
        badges = {
            "pass": "PASS",
            "warning": "WARNING",
            "exclude": "EXCLUDE",
        }
        return badges.get(status, status.upper())

    def _generate_methodology_section(self) -> List[str]:
        """Generate QC methodology section with metric explanations and rationale.

        Returns:
            List of markdown lines
        """
        lines = []
        lines.append("## QC Methodology & Threshold Rationale")
        lines.append("")
        lines.append("This section explains each QC metric, why it matters for fMRI data quality, ")
        lines.append("and the scientific rationale for the thresholds used.")
        lines.append("")

        # Add each metric explanation
        for metric_key, info in self.METRIC_EXPLANATIONS.items():
            lines.append(f"### {info['name']}")
            lines.append("")

            lines.append("**What it measures:**")
            lines.append(f"> {info['what']}")
            lines.append("")

            lines.append("**Why it matters:**")
            lines.append(f"> {info['why']}")
            lines.append("")

            lines.append("**Thresholds:**")
            if "threshold_warning" in info and "threshold_exclude" in info:
                if metric_key == "tsnr":
                    lines.append(f"- Warning: < {info['threshold_warning']}")
                    lines.append(f"- Exclude: < {info['threshold_exclude']}")
                elif metric_key == "pct_high_motion":
                    lines.append(f"- Warning: > {info['threshold_warning']}%")
                    lines.append(f"- Exclude: > {info['threshold_exclude']}%")
                elif metric_key in ["framewise_displacement", "max_fd"]:
                    lines.append(f"- Warning: > {info['threshold_warning']} mm")
                    lines.append(f"- Exclude: > {info['threshold_exclude']} mm")
                else:
                    lines.append(f"- Warning: > {info['threshold_warning']}")
                    lines.append(f"- Exclude: > {info['threshold_exclude']}")
            lines.append("")

            lines.append("**Rationale:**")
            lines.append(f"> {info['threshold_rationale']}")
            lines.append("")

            lines.append("**References:**")
            for ref in info.get("references", []):
                lines.append(f"- {ref}")
            lines.append("")

        # Add interpretation guide
        lines.append("### Interpretation Guide")
        lines.append("")
        lines.append("| Status | Meaning | Recommended Action |")
        lines.append("|--------|---------|-------------------|")
        lines.append("| **PASS** | All metrics within acceptable range | Include in analysis |")
        lines.append("| **WARNING** | One or more metrics slightly elevated | Review; consider motion scrubbing or additional covariates |")
        lines.append("| **EXCLUDE** | Severe quality issues | Exclude from analysis or acquire new data |")
        lines.append("")

        lines.append("**Important Notes:**")
        lines.append("- These thresholds are guidelines based on published literature, not absolute rules.")
        lines.append("- Task-based fMRI may tolerate higher motion than resting-state connectivity analyses.")
        lines.append("- Always visually inspect flagged subjects before final exclusion decisions.")
        lines.append("- Consider your specific research question and analysis pipeline when applying thresholds.")
        lines.append("")

        # Add critical disclaimer for naturalistic paradigms
        lines.append("### Critical Disclaimer for Naturalistic Paradigms")
        lines.append("")
        lines.append("**The thresholds above are derived from resting-state fMRI literature** ")
        lines.append("(Power 2012, 2014; Parkes 2018). Their direct applicability to naturalistic ")
        lines.append("paradigms (movie-watching, story-listening) has NOT been systematically validated.")
        lines.append("")
        lines.append("**Key considerations for naturalistic fMRI:**")
        lines.append("")
        lines.append("1. **Motion patterns differ**: Movies may reduce overall motion compared to rest ")
        lines.append("   (Vanderwal et al., 2015), but stimulus-correlated motion can still occur.")
        lines.append("")
        lines.append("2. **Analysis method matters**: ISC (inter-subject correlation) analyses may be ")
        lines.append("   more robust to certain artifacts than seed-based functional connectivity.")
        lines.append("")
        lines.append("3. **DVARS without FD elevation**: High DVARS with low FD may indicate:")
        lines.append("   - Scanner artifacts (RF spikes, gradient instability)")
        lines.append("   - Physiological noise (respiration, cardiac pulsation)")
        lines.append("   - Residual motion effects not captured by rigid-body parameters")
        lines.append("   - These frames may be addressed via spike regression or ICA-based denoising")
        lines.append("")
        lines.append("4. **Multi-site data**: Datasets collected across multiple sites may show ")
        lines.append("   systematic differences in signal quality metrics due to scanner variations.")
        lines.append("")
        lines.append("**Recommendation**: Use these QC metrics as **screening tools** rather than ")
        lines.append("strict exclusion criteria. Final inclusion/exclusion decisions should consider ")
        lines.append("your specific analysis pipeline and research questions.")
        lines.append("")

        return lines


def save_all_reports(
    results: List[QCResult],
    group_result: GroupQCResult,
    output_dir: Union[str, Path],
    dataset_id: str,
) -> None:
    """Save all QC reports to output directory.

    Args:
        results: List of individual QCResult objects
        group_result: GroupQCResult summary
        output_dir: Base output directory
        dataset_id: Dataset identifier
    """
    output_dir = Path(output_dir)
    generator = QCReportGenerator(dataset_id)

    # Save individual reports
    for result in results:
        # YAML
        yaml_path = output_dir / "individual" / result.subject_id / "qc_metrics.yaml"
        result.to_yaml(yaml_path)

        # Markdown
        md_path = output_dir / "individual" / result.subject_id / "qc_report.md"
        generator.generate_individual_report(result, md_path)

    # Save group summary
    summary_dir = output_dir / "summary"
    summary_dir.mkdir(parents=True, exist_ok=True)

    # Group YAML
    group_result.to_yaml(summary_dir / "group_qc.yaml")

    # Group Markdown
    generator.generate_group_summary(results, group_result, summary_dir / "summary_report.md")

    # Exclusion list (separate file for easy access)
    if group_result.exclusion_list:
        import yaml
        with open(summary_dir / "exclusion_list.yaml", "w") as f:
            yaml.dump({
                "dataset_id": dataset_id,
                "n_excluded": len(group_result.exclusion_list),
                "subjects": group_result.exclusion_list,
            }, f, default_flow_style=False)
