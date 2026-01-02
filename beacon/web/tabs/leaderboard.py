"""Leaderboard tab for BEACON web platform."""

import gradio as gr
import pandas as pd
from typing import Tuple

from beacon.web.data.loader import ResultCache
from beacon.web.data.schemas import get_primary_metric
from beacon.web.components.charts import create_bar_chart


def create_tab(cache: ResultCache) -> None:
    """Create the Leaderboard tab."""

    def get_available_benchmarks():
        """Get list of benchmarks with results."""
        return cache.get_benchmarks() or ["BM-SEX"]

    def get_metrics_for_benchmark(benchmark_id: str):
        """Get available metrics for a benchmark."""
        results = cache.get_results()
        metrics = set()
        for r in results.values():
            if r.benchmark_id == benchmark_id:
                metrics.update(r.metrics.keys())
        return sorted(metrics) if metrics else ["accuracy", "balanced_accuracy"]

    def update_leaderboard(benchmark_id: str, metric: str) -> Tuple:
        """Update leaderboard table and chart."""
        if not benchmark_id:
            benchmark_id = "BM-SEX"

        entries = cache.get_leaderboard(benchmark_id, metric)

        if not entries:
            empty_df = pd.DataFrame(columns=["Rank", "Model", "Type", "Score", "Std", "N", "Date"])
            empty_chart = create_bar_chart([], metric)
            return empty_df, empty_chart

        # Create dataframe
        df = pd.DataFrame([
            {
                "Rank": e.rank,
                "Model": e.model_id,
                "Type": e.model_type,
                "Score": f"{e.score:.4f}",
                "Std": f"±{e.std:.4f}" if e.std else "-",
                "N": e.n_subjects,
                "Date": e.timestamp.strftime("%Y-%m-%d") if e.timestamp else "-",
            }
            for e in entries
        ])

        # Create chart
        chart = create_bar_chart(entries, metric, f"{benchmark_id} Performance")

        return df, chart

    def refresh_data(benchmark_id: str, metric: str) -> Tuple:
        """Force refresh and update."""
        cache.get_results(force_refresh=True)
        return update_leaderboard(benchmark_id, metric)

    # UI Components
    gr.Markdown("## 🏆 Model Leaderboard")
    gr.Markdown("Ranking models by task performance. Select a benchmark to view rankings.")

    with gr.Row():
        benchmark_dd = gr.Dropdown(
            choices=get_available_benchmarks(),
            value="BM-SEX",
            label="Benchmark",
            info="Select a benchmark task",
            scale=2,
        )
        metric_dd = gr.Dropdown(
            choices=["balanced_accuracy", "accuracy", "auroc", "correlation"],
            value="balanced_accuracy",
            label="Metric",
            info="Metric for ranking",
            scale=2,
        )
        refresh_btn = gr.Button("🔄 Refresh", scale=1)

    # Leaderboard table
    leaderboard_table = gr.Dataframe(
        headers=["Rank", "Model", "Type", "Score", "Std", "N", "Date"],
        datatype=["number", "str", "str", "str", "str", "number", "str"],
        interactive=False,
        label="Rankings",
    )

    # Performance chart
    performance_chart = gr.Plot(label="Performance Comparison")

    # Legend
    with gr.Row():
        gr.Markdown("""
        **Legend**: 🟢 Foundation Model | 🔵 Baseline Model

        *Scores shown are from best result per model. Std is from 5-fold CV.*
        """)

    # Event handlers
    benchmark_dd.change(
        fn=update_leaderboard,
        inputs=[benchmark_dd, metric_dd],
        outputs=[leaderboard_table, performance_chart],
    )

    metric_dd.change(
        fn=update_leaderboard,
        inputs=[benchmark_dd, metric_dd],
        outputs=[leaderboard_table, performance_chart],
    )

    refresh_btn.click(
        fn=refresh_data,
        inputs=[benchmark_dd, metric_dd],
        outputs=[leaderboard_table, performance_chart],
    )

    # Load initial data
    leaderboard_table.value, performance_chart.value = update_leaderboard("BM-SEX", "balanced_accuracy")
