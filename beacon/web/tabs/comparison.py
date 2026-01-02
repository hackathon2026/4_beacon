"""Model Comparison tab for BEACON web platform."""

import gradio as gr
import pandas as pd
from typing import Dict, List, Tuple

from beacon.web.data.loader import ResultCache
from beacon.web.data.schemas import get_model_type, get_primary_metric
from beacon.web.components.charts import create_radar_chart, create_comparison_bar


def create_tab(cache: ResultCache) -> None:
    """Create the Model Comparison tab."""

    def get_available_models():
        """Get list of models with results."""
        return cache.get_models() or ["pca_ridge", "swift"]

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

    # UI Components
    gr.Markdown("## 🔬 Model Comparison")
    gr.Markdown("Compare performance of multiple models across tasks.")

    # Model selection
    available_models = get_available_models()
    default_selection = available_models[:2] if len(available_models) >= 2 else available_models

    model_selector = gr.CheckboxGroup(
        choices=available_models,
        value=default_selection,
        label="Select Models to Compare",
        info="Choose 1 or more models",
    )

    with gr.Row():
        # Comparison table
        with gr.Column(scale=1):
            gr.Markdown("### 📊 Performance Table")
            comparison_table = gr.Dataframe(
                headers=["Model", "Type", "BM-SEX", "BM-AGE", "BM-TIMESERIES", "Avg"],
                interactive=False,
            )

        # Radar chart
        with gr.Column(scale=1):
            gr.Markdown("### 🎯 Capability Profile")
            radar_chart = gr.Plot()

    # Bar chart
    gr.Markdown("### 📈 Performance by Task")
    bar_chart = gr.Plot()

    # Event handlers
    model_selector.change(
        fn=update_comparison,
        inputs=[model_selector],
        outputs=[comparison_table, radar_chart, bar_chart],
    )

    # Load initial data
    if default_selection:
        comparison_table.value, radar_chart.value, bar_chart.value = update_comparison(default_selection)
