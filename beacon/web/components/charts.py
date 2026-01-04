"""Chart components for BEACON web platform.

Includes:
- Basic charts: bar, radar, comparison
- v1.2 charts: training curve, heatmap, efficiency, fold variance, HP impact, timeline, git tracker
"""

from typing import Dict, List, Optional, Any
from datetime import datetime
import plotly.graph_objects as go
import plotly.express as px

from beacon.web.data.schemas import LeaderboardEntry, BenchmarkResult


def create_bar_chart(
    entries: List[LeaderboardEntry],
    metric: str = "Score",
    title: str = "Model Performance",
) -> go.Figure:
    """Create a horizontal bar chart for leaderboard."""
    if not entries:
        fig = go.Figure()
        fig.add_annotation(
            text="No data available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig

    # Prepare data
    models = [e.model_id for e in entries]
    scores = [e.score for e in entries]
    stds = [e.std if e.std else 0 for e in entries]
    colors = ["#2ecc71" if e.model_type == "Foundation" else "#3498db" for e in entries]

    fig = go.Figure()

    fig.add_trace(go.Bar(
        y=models,
        x=scores,
        orientation='h',
        marker_color=colors,
        error_x=dict(type='data', array=stds, visible=True),
        text=[f"{s:.3f}" for s in scores],
        textposition='outside',
        hovertemplate="<b>%{y}</b><br>Score: %{x:.4f}<extra></extra>",
    ))

    fig.update_layout(
        title=title,
        xaxis_title=metric,
        yaxis_title="Model",
        yaxis=dict(autorange="reversed"),  # Best at top
        height=max(300, len(entries) * 50),
        margin=dict(l=100, r=50, t=50, b=50),
        showlegend=False,
    )

    return fig


def create_radar_chart(
    model_scores: Dict[str, Dict[str, float]],
    title: str = "Capability Profile",
) -> go.Figure:
    """Create a radar chart comparing models across tasks.

    Args:
        model_scores: {model_id: {task: score}}
    """
    if not model_scores:
        fig = go.Figure()
        fig.add_annotation(
            text="No data available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig

    # Get all tasks
    all_tasks = set()
    for scores in model_scores.values():
        all_tasks.update(scores.keys())
    categories = sorted(all_tasks)

    if not categories:
        fig = go.Figure()
        fig.add_annotation(
            text="No tasks available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig

    fig = go.Figure()

    colors = px.colors.qualitative.Set2
    for i, (model_id, scores) in enumerate(model_scores.items()):
        values = [scores.get(task, 0) for task in categories]
        values.append(values[0])  # Close the polygon

        fig.add_trace(go.Scatterpolar(
            r=values,
            theta=categories + [categories[0]],
            name=model_id,
            fill='toself',
            opacity=0.6,
            line_color=colors[i % len(colors)],
        ))

    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 1],
            )
        ),
        showlegend=True,
        title=title,
        height=400,
    )

    return fig


def create_comparison_bar(
    model_scores: Dict[str, Dict[str, float]],
    title: str = "Performance by Task",
) -> go.Figure:
    """Create grouped bar chart for model comparison."""
    if not model_scores:
        fig = go.Figure()
        fig.add_annotation(
            text="No data available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig

    # Get all tasks
    all_tasks = set()
    for scores in model_scores.values():
        all_tasks.update(scores.keys())
    tasks = sorted(all_tasks)

    if not tasks:
        fig = go.Figure()
        fig.add_annotation(
            text="No tasks available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig

    fig = go.Figure()

    colors = px.colors.qualitative.Set2
    for i, (model_id, scores) in enumerate(model_scores.items()):
        values = [scores.get(task, 0) for task in tasks]

        fig.add_trace(go.Bar(
            name=model_id,
            x=tasks,
            y=values,
            marker_color=colors[i % len(colors)],
            text=[f"{v:.3f}" if v > 0 else "" for v in values],
            textposition='outside',
        ))

    fig.update_layout(
        title=title,
        xaxis_title="Task",
        yaxis_title="Score",
        barmode='group',
        height=400,
        yaxis=dict(range=[0, 1.1]),
    )

    return fig


# =============================================================================
# v1.2 Charts: Training Curve, Heatmap, Efficiency, Fold Variance, etc.
# =============================================================================


def create_training_curve(
    training_history: Dict[str, Any],
    title: str = "Training Progress",
    metrics: Optional[List[str]] = None,
) -> go.Figure:
    """Create training curve from epoch-by-epoch history.

    Args:
        training_history: {'epochs': [{'epoch': 0, 'train_loss': 0.9, ...}, ...], 'best_epoch': 15}
        metrics: List of metrics to plot (default: all available)
    """
    fig = go.Figure()

    if not training_history or "epochs" not in training_history:
        fig.add_annotation(
            text="No training history available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig

    epochs_data = training_history["epochs"]
    if not epochs_data:
        fig.add_annotation(
            text="Empty training history",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig

    # Get all available metrics (exclude 'epoch' and 'timestamp')
    all_metrics = set()
    for entry in epochs_data:
        all_metrics.update(k for k in entry.keys() if k not in ("epoch", "timestamp"))

    if metrics:
        plot_metrics = [m for m in metrics if m in all_metrics]
    else:
        plot_metrics = sorted(all_metrics)

    epochs = [e.get("epoch", i) for i, e in enumerate(epochs_data)]
    colors = px.colors.qualitative.Set2

    for i, metric in enumerate(plot_metrics):
        values = [e.get(metric) for e in epochs_data]
        # Filter None values
        valid_epochs = [ep for ep, v in zip(epochs, values) if v is not None]
        valid_values = [v for v in values if v is not None]

        if valid_values:
            fig.add_trace(go.Scatter(
                x=valid_epochs,
                y=valid_values,
                mode='lines+markers',
                name=metric,
                line=dict(color=colors[i % len(colors)]),
                hovertemplate=f"<b>{metric}</b><br>Epoch: %{{x}}<br>Value: %{{y:.4f}}<extra></extra>",
            ))

    # Mark best epoch if available
    best_epoch = training_history.get("best_epoch")
    if best_epoch is not None:
        fig.add_vline(
            x=best_epoch,
            line_dash="dash",
            line_color="red",
            annotation_text=f"Best: {best_epoch}",
        )

    fig.update_layout(
        title=title,
        xaxis_title="Epoch",
        yaxis_title="Value",
        height=400,
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )

    return fig


def create_heatmap(
    results: List[BenchmarkResult],
    row_field: str = "model_id",  # model_id, benchmark_id, dataset_id
    col_field: str = "benchmark_id",
    metric: Optional[str] = None,
    title: str = "Performance Heatmap",
) -> go.Figure:
    """Create heatmap of Model × Task × Dataset.

    Args:
        results: List of BenchmarkResult objects
        row_field: Field for rows (model_id, benchmark_id, dataset_id)
        col_field: Field for columns
        metric: Metric to display (uses primary_metric if None)
    """
    fig = go.Figure()

    if not results:
        fig.add_annotation(
            text="No results available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig

    # Collect unique values for rows and columns
    rows = sorted(set(getattr(r, row_field, "unknown") for r in results))
    cols = sorted(set(getattr(r, col_field, "unknown") for r in results))

    # Build matrix
    matrix = []
    hover_text = []

    for row_val in rows:
        row_data = []
        row_hover = []
        for col_val in cols:
            # Find matching result
            matching = [
                r for r in results
                if getattr(r, row_field, None) == row_val
                and getattr(r, col_field, None) == col_val
            ]
            if matching:
                r = matching[0]
                metric_key = metric or r.primary_metric
                score = r.metrics.get(metric_key, 0)
                row_data.append(score)
                row_hover.append(f"{row_val}<br>{col_val}<br>{metric_key}: {score:.4f}")
            else:
                row_data.append(None)
                row_hover.append(f"{row_val}<br>{col_val}<br>No data")
        matrix.append(row_data)
        hover_text.append(row_hover)

    fig.add_trace(go.Heatmap(
        z=matrix,
        x=cols,
        y=rows,
        text=hover_text,
        hoverinfo="text",
        colorscale="RdYlGn",
        zmin=0,
        zmax=1,
        showscale=True,
        colorbar=dict(title="Score"),
    ))

    fig.update_layout(
        title=title,
        xaxis_title=col_field.replace("_", " ").title(),
        yaxis_title=row_field.replace("_", " ").title(),
        height=max(300, len(rows) * 40),
    )

    return fig


def create_efficiency_plot(
    results: List[BenchmarkResult],
    x_metric: str = "total_params",  # from resources
    y_metric: Optional[str] = None,  # from metrics (uses primary_metric if None)
    title: str = "Efficiency: Performance vs Resources",
) -> go.Figure:
    """Create scatter plot of performance vs compute resources.

    Args:
        results: List of BenchmarkResult with resources field
        x_metric: Resource metric for x-axis (total_params, train_time_seconds, gpu_memory_peak_gb)
        y_metric: Performance metric for y-axis
    """
    fig = go.Figure()

    # Filter results with resources
    valid_results = [r for r in results if r.resources]
    if not valid_results:
        fig.add_annotation(
            text="No resource data available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig

    colors = px.colors.qualitative.Set2
    model_colors = {}

    x_values = []
    y_values = []
    labels = []
    marker_colors = []

    for r in valid_results:
        x_val = r.resources.get(x_metric)
        if x_val is None:
            continue

        metric_key = y_metric or r.primary_metric
        y_val = r.metrics.get(metric_key, 0)

        x_values.append(x_val)
        y_values.append(y_val)
        labels.append(r.model_id)

        if r.model_id not in model_colors:
            model_colors[r.model_id] = colors[len(model_colors) % len(colors)]
        marker_colors.append(model_colors[r.model_id])

    if not x_values:
        fig.add_annotation(
            text=f"No data for {x_metric}",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig

    fig.add_trace(go.Scatter(
        x=x_values,
        y=y_values,
        mode='markers+text',
        text=labels,
        textposition='top center',
        marker=dict(
            size=15,
            color=marker_colors,
            line=dict(width=1, color='white'),
        ),
        hovertemplate="<b>%{text}</b><br>" + f"{x_metric}: %{{x:,.0f}}<br>Score: %{{y:.4f}}<extra></extra>",
    ))

    # Add Pareto frontier (optional)
    # Sort by x and find non-dominated points
    points = sorted(zip(x_values, y_values, labels), key=lambda p: p[0])
    pareto_x, pareto_y = [], []
    max_y = -1
    for x, y, _ in points:
        if y > max_y:
            pareto_x.append(x)
            pareto_y.append(y)
            max_y = y

    if len(pareto_x) > 1:
        fig.add_trace(go.Scatter(
            x=pareto_x,
            y=pareto_y,
            mode='lines',
            name='Pareto Frontier',
            line=dict(dash='dash', color='gray'),
            showlegend=True,
        ))

    # Format x-axis label
    x_label = x_metric.replace("_", " ").title()
    if "params" in x_metric.lower():
        x_label += " (M)"

    fig.update_layout(
        title=title,
        xaxis_title=x_label,
        yaxis_title="Score",
        height=450,
        showlegend=True,
    )

    return fig


def create_fold_variance(
    results: List[BenchmarkResult],
    metric: Optional[str] = None,
    title: str = "Cross-Validation Stability",
) -> go.Figure:
    """Create box/violin plot showing CV fold variance.

    Args:
        results: List of BenchmarkResult with cv_fold_details
        metric: Metric to show (uses primary_metric if None)
    """
    fig = go.Figure()

    # Filter results with fold details
    valid_results = [r for r in results if r.cv_fold_details]
    if not valid_results:
        # Fallback to cv_mean/cv_std
        results_with_std = [r for r in results if r.cv_std]
        if results_with_std:
            return _create_fold_variance_from_std(results_with_std, metric, title)

        fig.add_annotation(
            text="No CV fold details available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig

    colors = px.colors.qualitative.Set2

    for i, r in enumerate(valid_results):
        metric_key = metric or r.primary_metric
        fold_values = []

        for fold in r.cv_fold_details:
            fold_metrics = fold.get("metrics", {})
            val = fold_metrics.get(metric_key)
            if val is not None:
                fold_values.append(val)

        if fold_values:
            fig.add_trace(go.Box(
                y=fold_values,
                name=r.model_id,
                marker_color=colors[i % len(colors)],
                boxpoints='all',
                jitter=0.3,
                pointpos=-1.8,
                hovertemplate=f"<b>{r.model_id}</b><br>{metric_key}: %{{y:.4f}}<extra></extra>",
            ))

    fig.update_layout(
        title=title,
        yaxis_title=metric or "Score",
        height=400,
        showlegend=False,
    )

    return fig


def _create_fold_variance_from_std(
    results: List[BenchmarkResult],
    metric: Optional[str],
    title: str,
) -> go.Figure:
    """Create error bar chart from cv_mean/cv_std when fold_details not available."""
    fig = go.Figure()

    models = []
    means = []
    stds = []
    colors_list = []
    colors = px.colors.qualitative.Set2

    for i, r in enumerate(results):
        metric_key = metric or r.primary_metric
        mean_val = r.cv_mean.get(metric_key)
        std_val = r.cv_std.get(metric_key)

        if mean_val is not None:
            models.append(r.model_id)
            means.append(mean_val)
            stds.append(std_val or 0)
            colors_list.append(colors[i % len(colors)])

    fig.add_trace(go.Bar(
        x=models,
        y=means,
        error_y=dict(type='data', array=stds, visible=True),
        marker_color=colors_list,
        text=[f"{m:.3f}±{s:.3f}" for m, s in zip(means, stds)],
        textposition='outside',
    ))

    fig.update_layout(
        title=title + " (from CV mean±std)",
        yaxis_title=metric or "Score",
        height=400,
    )

    return fig


def create_hp_impact(
    results: List[BenchmarkResult],
    hp_key: str,  # e.g., "training.lr", "model.dropout"
    metric: Optional[str] = None,
    title: Optional[str] = None,
) -> go.Figure:
    """Create scatter plot showing hyperparameter impact on performance.

    Args:
        results: List of BenchmarkResult with hyperparameters
        hp_key: Dot-separated path to hyperparameter (e.g., "training.lr")
        metric: Metric to show (uses primary_metric if None)
    """
    fig = go.Figure()

    if not title:
        title = f"Impact of {hp_key} on Performance"

    # Filter results with hyperparameters
    valid_results = [r for r in results if r.hyperparameters]
    if not valid_results:
        fig.add_annotation(
            text="No hyperparameter data available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig

    def get_nested(d: dict, key: str):
        """Get nested dict value using dot notation."""
        keys = key.split(".")
        val = d
        for k in keys:
            if isinstance(val, dict):
                val = val.get(k)
            else:
                return None
        return val

    x_values = []
    y_values = []
    labels = []
    colors = px.colors.qualitative.Set2
    marker_colors = []
    model_colors = {}

    for r in valid_results:
        hp_val = get_nested(r.hyperparameters, hp_key)
        if hp_val is None:
            continue

        metric_key = metric or r.primary_metric
        y_val = r.metrics.get(metric_key, 0)

        x_values.append(hp_val)
        y_values.append(y_val)
        labels.append(r.model_id)

        if r.model_id not in model_colors:
            model_colors[r.model_id] = colors[len(model_colors) % len(colors)]
        marker_colors.append(model_colors[r.model_id])

    if not x_values:
        fig.add_annotation(
            text=f"No data for {hp_key}",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig

    fig.add_trace(go.Scatter(
        x=x_values,
        y=y_values,
        mode='markers',
        text=labels,
        marker=dict(
            size=12,
            color=marker_colors,
            line=dict(width=1, color='white'),
        ),
        hovertemplate=f"<b>%{{text}}</b><br>{hp_key}: %{{x}}<br>Score: %{{y:.4f}}<extra></extra>",
    ))

    fig.update_layout(
        title=title,
        xaxis_title=hp_key,
        yaxis_title="Score",
        height=400,
    )

    return fig


def create_timeline(
    results: List[BenchmarkResult],
    metric: Optional[str] = None,
    title: str = "Performance Over Time",
) -> go.Figure:
    """Create timeline showing performance changes over time.

    Args:
        results: List of BenchmarkResult with timestamps
        metric: Metric to show (uses primary_metric if None)
    """
    fig = go.Figure()

    if not results:
        fig.add_annotation(
            text="No results available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig

    # Group by model
    model_results: Dict[str, List[BenchmarkResult]] = {}
    for r in results:
        if r.model_id not in model_results:
            model_results[r.model_id] = []
        model_results[r.model_id].append(r)

    colors = px.colors.qualitative.Set2

    for i, (model_id, model_res) in enumerate(model_results.items()):
        # Sort by timestamp
        sorted_res = sorted(model_res, key=lambda r: r.timestamp)

        timestamps = [r.timestamp for r in sorted_res]
        metric_key = metric or sorted_res[0].primary_metric
        scores = [r.metrics.get(metric_key, 0) for r in sorted_res]
        commits = [r.git_commit or "N/A" for r in sorted_res]

        fig.add_trace(go.Scatter(
            x=timestamps,
            y=scores,
            mode='lines+markers',
            name=model_id,
            line=dict(color=colors[i % len(colors)]),
            marker=dict(size=10),
            hovertemplate=f"<b>{model_id}</b><br>"
                         + "Date: %{x}<br>"
                         + f"Score: %{{y:.4f}}<br>"
                         + "Commit: %{text}<extra></extra>",
            text=commits,
        ))

    fig.update_layout(
        title=title,
        xaxis_title="Date",
        yaxis_title="Score",
        height=400,
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
        hovermode="x unified",
    )

    return fig


def create_git_tracker(
    results: List[BenchmarkResult],
    metric: Optional[str] = None,
    title: str = "Results by Git Commit",
) -> go.Figure:
    """Create chart grouping results by git commit.

    Args:
        results: List of BenchmarkResult with git_commit
        metric: Metric to show (uses primary_metric if None)
    """
    fig = go.Figure()

    # Filter results with git info
    valid_results = [r for r in results if r.git_commit]
    if not valid_results:
        fig.add_annotation(
            text="No git commit data available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig

    # Group by commit
    commit_results: Dict[str, List[BenchmarkResult]] = {}
    for r in valid_results:
        commit = r.git_commit
        if commit not in commit_results:
            commit_results[commit] = []
        commit_results[commit].append(r)

    # Sort commits by earliest timestamp
    sorted_commits = sorted(
        commit_results.items(),
        key=lambda x: min(r.timestamp for r in x[1])
    )

    commits = []
    for commit, res_list in sorted_commits:
        dirty = any(r.git_dirty for r in res_list)
        commits.append(f"{commit}{'*' if dirty else ''}")

    colors = px.colors.qualitative.Set2
    model_traces: Dict[str, Dict] = {}

    for commit_idx, (commit, res_list) in enumerate(sorted_commits):
        for r in res_list:
            metric_key = metric or r.primary_metric
            score = r.metrics.get(metric_key, 0)

            if r.model_id not in model_traces:
                model_traces[r.model_id] = {
                    "x": [],
                    "y": [],
                    "text": [],
                }
            model_traces[r.model_id]["x"].append(commits[commit_idx])
            model_traces[r.model_id]["y"].append(score)
            model_traces[r.model_id]["text"].append(r.experiment_id)

    for i, (model_id, data) in enumerate(model_traces.items()):
        fig.add_trace(go.Bar(
            x=data["x"],
            y=data["y"],
            name=model_id,
            marker_color=colors[i % len(colors)],
            text=[f"{y:.3f}" for y in data["y"]],
            textposition='outside',
            hovertemplate=f"<b>{model_id}</b><br>Commit: %{{x}}<br>Score: %{{y:.4f}}<br>Exp: %{{text}}<extra></extra>",
        ))

    fig.update_layout(
        title=title,
        xaxis_title="Git Commit (* = dirty)",
        yaxis_title="Score",
        barmode='group',
        height=400,
        xaxis=dict(tickangle=45),
    )

    return fig


def create_results_table(
    results: List[BenchmarkResult],
    metric: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Create data for results table with v1.2 fields.

    Returns list of dicts for Gradio DataFrame.
    """
    table_data = []

    for r in results:
        metric_key = metric or r.primary_metric
        score = r.metrics.get(metric_key, 0)
        std = r.cv_std.get(metric_key) if r.cv_std else None

        row = {
            "Model": r.model_id,
            "Benchmark": r.benchmark_id,
            "Score": f"{score:.4f}" + (f" ± {std:.4f}" if std else ""),
            "Commit": r.git_commit or "N/A",
            "Dirty": "⚠️" if r.git_dirty else "✓" if r.git_commit else "-",
            "Date": r.timestamp.strftime("%Y-%m-%d %H:%M") if r.timestamp else "N/A",
            "Status": r.status,
        }
        table_data.append(row)

    # Sort by score descending
    table_data.sort(key=lambda x: float(x["Score"].split(" ")[0]), reverse=True)

    return table_data
