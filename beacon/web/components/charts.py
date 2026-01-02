"""Chart components for BEACON web platform."""

from typing import Dict, List, Optional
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
