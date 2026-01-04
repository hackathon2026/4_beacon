"""Model Comparison tab for BEACON web platform.

Includes v1.2 visualizations:
- Basic: Table, Radar, Bar
- Advanced: Heatmap, Fold Variance, Efficiency, Timeline, Git Tracker, Training Curve
"""

import gradio as gr
import pandas as pd
from typing import Dict, List, Tuple, Optional, Any

from beacon.web.data.loader import ResultCache
from beacon.web.data.schemas import get_model_type, get_primary_metric, BenchmarkResult
from beacon.web.components.charts import (
    create_radar_chart,
    create_comparison_bar,
    create_heatmap,
    create_fold_variance,
    create_efficiency_plot,
    create_timeline,
    create_git_tracker,
    create_training_curve,
    create_results_table,
)


def create_tab(cache: ResultCache) -> None:
    """Create the Model Comparison tab with v1.2 charts."""

    def get_available_models():
        """Get list of models with results."""
        return cache.get_models() or ["pca_ridge", "swift"]

    def get_all_results() -> List[BenchmarkResult]:
        """Get all results as list."""
        return list(cache.get_results().values())

    def update_comparison(selected_models: List[str]) -> Tuple:
        """Update comparison views."""
        if not selected_models or len(selected_models) < 1:
            empty_df = pd.DataFrame(columns=["Model", "Type", "BM-SEX", "BM-AGE", "Avg"])
            empty_radar = create_radar_chart({})
            empty_bar = create_comparison_bar({})
            return empty_df, empty_radar, empty_bar

        results = cache.get_results()

        # Collect scores for each model
        model_scores: Dict[str, Dict[str, float]] = {}
        model_data = []

        for model_id in selected_models:
            model_results = [r for r in results.values() if r.model_id == model_id]

            # Get best score per benchmark
            benchmark_scores: Dict[str, float] = {}
            for r in model_results:
                primary = get_primary_metric(r.benchmark_id)
                score = r.metrics.get(primary, 0)

                existing = benchmark_scores.get(r.benchmark_id, 0)
                if score > existing:
                    benchmark_scores[r.benchmark_id] = score

            model_scores[model_id] = benchmark_scores

            # Prepare table row
            avg_score = sum(benchmark_scores.values()) / len(benchmark_scores) if benchmark_scores else 0
            row = {
                "Model": model_id,
                "Type": get_model_type(model_id),
            }

            # Add benchmark columns
            for bm in ["BM-SEX", "BM-AGE", "BM-TIMESERIES"]:
                score = benchmark_scores.get(bm)
                row[bm] = f"{score:.3f}" if score else "-"

            row["Avg"] = f"{avg_score:.3f}"
            model_data.append(row)

        # Create outputs
        df = pd.DataFrame(model_data)

        # Transform scores for charts (use short task names)
        chart_scores: Dict[str, Dict[str, float]] = {}
        for model_id, scores in model_scores.items():
            chart_scores[model_id] = {
                bm.replace("BM-", ""): score
                for bm, score in scores.items()
            }

        radar = create_radar_chart(chart_scores, "Capability Profile")
        bar = create_comparison_bar(chart_scores, "Performance by Task")

        return df, radar, bar

    def update_results_table(selected_models: List[str]) -> pd.DataFrame:
        """Update results table with git info."""
        results = get_all_results()
        if selected_models:
            results = [r for r in results if r.model_id in selected_models]

        table_data = create_results_table(results)
        return pd.DataFrame(table_data)

    def update_heatmap(row_by: str, col_by: str) -> Any:
        """Update heatmap visualization."""
        results = get_all_results()
        return create_heatmap(
            results,
            row_field=row_by,
            col_field=col_by,
            title=f"Performance: {row_by.replace('_', ' ').title()} × {col_by.replace('_', ' ').title()}"
        )

    def update_fold_variance(selected_models: List[str]) -> Any:
        """Update fold variance chart."""
        results = get_all_results()
        if selected_models:
            results = [r for r in results if r.model_id in selected_models]
        return create_fold_variance(results, title="Cross-Validation Stability")

    def update_efficiency(x_metric: str, selected_models: List[str]) -> Any:
        """Update efficiency plot."""
        results = get_all_results()
        if selected_models:
            results = [r for r in results if r.model_id in selected_models]
        return create_efficiency_plot(results, x_metric=x_metric)

    def update_timeline(selected_models: List[str]) -> Any:
        """Update timeline chart."""
        results = get_all_results()
        if selected_models:
            results = [r for r in results if r.model_id in selected_models]
        return create_timeline(results)

    def update_git_tracker(selected_models: List[str]) -> Any:
        """Update git tracker chart."""
        results = get_all_results()
        if selected_models:
            results = [r for r in results if r.model_id in selected_models]
        return create_git_tracker(results)

    def update_training_curve(experiment_id: str) -> Any:
        """Update training curve for specific experiment."""
        results = cache.get_results()
        if experiment_id and experiment_id in results:
            r = results[experiment_id]
            if r.training_history:
                return create_training_curve(
                    r.training_history,
                    title=f"Training Progress: {r.model_id}"
                )
        return create_training_curve({}, title="No training history")

    def get_experiment_choices() -> List[str]:
        """Get list of experiment IDs for dropdown."""
        return list(cache.get_results().keys()) or ["No experiments"]

    # =========================================================================
    # UI Layout
    # =========================================================================

    gr.Markdown("## Model Comparison & Analysis")
    gr.Markdown("Compare models, track experiments, and analyze performance.")

    # Model selection (shared across tabs)
    available_models = get_available_models()
    default_selection = available_models[:2] if len(available_models) >= 2 else available_models

    model_selector = gr.CheckboxGroup(
        choices=available_models,
        value=default_selection,
        label="Select Models",
        info="Choose models to compare (applies to all charts below)",
    )

    # Tabbed interface for different chart types
    with gr.Tabs():
        # -----------------------------------------------------------------
        # Tab 1: Basic Comparison (existing)
        # -----------------------------------------------------------------
        with gr.TabItem("Basic Comparison"):
            with gr.Row():
                with gr.Column(scale=1):
                    gr.Markdown("### Performance Table")
                    comparison_table = gr.Dataframe(
                        headers=["Model", "Type", "BM-SEX", "BM-AGE", "BM-TIMESERIES", "Avg"],
                        interactive=False,
                    )

                with gr.Column(scale=1):
                    gr.Markdown("### Capability Profile")
                    radar_chart = gr.Plot()

            gr.Markdown("### Performance by Task")
            bar_chart = gr.Plot()

        # -----------------------------------------------------------------
        # Tab 2: Results Table with Git Info
        # -----------------------------------------------------------------
        with gr.TabItem("Results Table"):
            gr.Markdown("### All Results (with Git Tracking)")
            gr.Markdown("Shows git commit, dirty status, and timestamp for reproducibility.")
            results_table = gr.Dataframe(
                headers=["Model", "Benchmark", "Score", "Commit", "Dirty", "Date", "Status"],
                interactive=False,
            )

        # -----------------------------------------------------------------
        # Tab 3: Heatmap
        # -----------------------------------------------------------------
        with gr.TabItem("Heatmap"):
            gr.Markdown("### Performance Heatmap")
            with gr.Row():
                heatmap_row = gr.Dropdown(
                    choices=["model_id", "benchmark_id", "dataset_id"],
                    value="model_id",
                    label="Rows",
                )
                heatmap_col = gr.Dropdown(
                    choices=["model_id", "benchmark_id", "dataset_id"],
                    value="benchmark_id",
                    label="Columns",
                )
            heatmap_chart = gr.Plot()

        # -----------------------------------------------------------------
        # Tab 4: CV Stability
        # -----------------------------------------------------------------
        with gr.TabItem("CV Stability"):
            gr.Markdown("### Cross-Validation Fold Variance")
            gr.Markdown("Shows variance across CV folds. Lower variance = more stable model.")
            fold_variance_chart = gr.Plot()

        # -----------------------------------------------------------------
        # Tab 5: Efficiency
        # -----------------------------------------------------------------
        with gr.TabItem("Efficiency"):
            gr.Markdown("### Performance vs Resources")
            gr.Markdown("Compare model efficiency: performance relative to compute cost.")
            efficiency_x = gr.Dropdown(
                choices=["total_params", "trainable_params", "train_time_seconds", "gpu_memory_peak_gb"],
                value="total_params",
                label="X-axis (Resource)",
            )
            efficiency_chart = gr.Plot()

        # -----------------------------------------------------------------
        # Tab 6: Timeline
        # -----------------------------------------------------------------
        with gr.TabItem("Timeline"):
            gr.Markdown("### Performance Over Time")
            gr.Markdown("Track how model performance changes across experiments.")
            timeline_chart = gr.Plot()

        # -----------------------------------------------------------------
        # Tab 7: Git Tracker
        # -----------------------------------------------------------------
        with gr.TabItem("Git Tracker"):
            gr.Markdown("### Results by Git Commit")
            gr.Markdown("Group results by git commit. `*` indicates dirty (uncommitted changes).")
            git_tracker_chart = gr.Plot()

        # -----------------------------------------------------------------
        # Tab 8: Training Curve
        # -----------------------------------------------------------------
        with gr.TabItem("Training Curve"):
            gr.Markdown("### Epoch-by-Epoch Training Progress")
            gr.Markdown("Select an experiment to view its training curve (requires training_history in YAML).")
            experiment_selector = gr.Dropdown(
                choices=get_experiment_choices(),
                label="Select Experiment",
            )
            training_curve_chart = gr.Plot()

    # =========================================================================
    # Event Handlers
    # =========================================================================

    # Basic comparison
    model_selector.change(
        fn=update_comparison,
        inputs=[model_selector],
        outputs=[comparison_table, radar_chart, bar_chart],
    )

    # Results table
    model_selector.change(
        fn=update_results_table,
        inputs=[model_selector],
        outputs=[results_table],
    )

    # Heatmap
    heatmap_row.change(
        fn=update_heatmap,
        inputs=[heatmap_row, heatmap_col],
        outputs=[heatmap_chart],
    )
    heatmap_col.change(
        fn=update_heatmap,
        inputs=[heatmap_row, heatmap_col],
        outputs=[heatmap_chart],
    )

    # Fold variance
    model_selector.change(
        fn=update_fold_variance,
        inputs=[model_selector],
        outputs=[fold_variance_chart],
    )

    # Efficiency
    efficiency_x.change(
        fn=update_efficiency,
        inputs=[efficiency_x, model_selector],
        outputs=[efficiency_chart],
    )
    model_selector.change(
        fn=update_efficiency,
        inputs=[efficiency_x, model_selector],
        outputs=[efficiency_chart],
    )

    # Timeline
    model_selector.change(
        fn=update_timeline,
        inputs=[model_selector],
        outputs=[timeline_chart],
    )

    # Git tracker
    model_selector.change(
        fn=update_git_tracker,
        inputs=[model_selector],
        outputs=[git_tracker_chart],
    )

    # Training curve
    experiment_selector.change(
        fn=update_training_curve,
        inputs=[experiment_selector],
        outputs=[training_curve_chart],
    )

    # =========================================================================
    # Initial Load
    # =========================================================================
    if default_selection:
        # Basic comparison
        comparison_table.value, radar_chart.value, bar_chart.value = update_comparison(default_selection)
        # Results table
        results_table.value = update_results_table(default_selection)
        # Heatmap
        heatmap_chart.value = update_heatmap("model_id", "benchmark_id")
        # Fold variance
        fold_variance_chart.value = update_fold_variance(default_selection)
        # Efficiency
        efficiency_chart.value = update_efficiency("total_params", default_selection)
        # Timeline
        timeline_chart.value = update_timeline(default_selection)
        # Git tracker
        git_tracker_chart.value = update_git_tracker(default_selection)
