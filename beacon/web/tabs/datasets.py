"""Dataset Catalog tab for BEACON web platform."""

import gradio as gr

from beacon.web.data.loader import ResultCache
from beacon.web.data.schemas import DATASETS


def create_tab(cache: ResultCache) -> None:
    """Create the Dataset Catalog tab."""

    # Summary statistics
    total_subjects = sum(d.n_subjects for d in DATASETS)
    ready_count = sum(1 for d in DATASETS if d.status == "ready")

    gr.Markdown("## 📚 Dataset Catalog")
    gr.Markdown(f"**{total_subjects} subjects** across **{len(DATASETS)} datasets** ({ready_count} ready)")

    # Summary table
    gr.Markdown("""
    | Status | Description |
    |--------|-------------|
    | ✅ Ready | Preprocessed and available for benchmarking |
    | ⏸️ Blocked | Issues to resolve |
    | 📦 Raw | Needs preprocessing |
    """)

    gr.Markdown("---")

    # Dataset cards
    for dataset in DATASETS:
        status_emoji = "✅" if dataset.status == "ready" else "⏸️" if dataset.status == "blocked" else "📦"
        status_color = "green" if dataset.status == "ready" else "orange" if dataset.status == "blocked" else "gray"

        with gr.Accordion(
            f"{status_emoji} {dataset.name} ({dataset.n_subjects} subjects)",
            open=False
        ):
            # Description
            gr.Markdown(f"**{dataset.description}**")

            # Metadata table
            gr.Markdown(f"""
| Property | Value |
|----------|-------|
| **ID** | `{dataset.dataset_id}` |
| **Paradigm** | {dataset.paradigm} |
| **Subjects** | {dataset.n_subjects} |
| **TR** | {dataset.tr}s |
| **Status** | <span style="color:{status_color}">{dataset.status.upper()}</span> |
            """)

            # Available tasks
            tasks_str = ", ".join(f"`{t}`" for t in dataset.tasks)
            gr.Markdown(f"**Available Tasks**: {tasks_str}")

            # OpenNeuro link
            if dataset.openneuro_id:
                gr.Markdown(f"**OpenNeuro**: [{dataset.openneuro_id}](https://openneuro.org/datasets/{dataset.openneuro_id})")

            # Storage path
            if dataset.storage_path:
                gr.Markdown(f"**Storage**: `{dataset.storage_path}`")

    gr.Markdown("---")

    # Quick reference
    with gr.Accordion("📊 Quick Reference", open=False):
        gr.Markdown("""
### By Task Type

| Task Type | Datasets |
|-----------|----------|
| **Scalar (Demographic)** | All (Sex, Age) |
| **Scalar (Classification)** | Sherlock (Scene), SONG (Context) |
| **Timeseries (Affective)** | Sherlock (Arousal), SONG (Engagement) |
| **Timeseries (Semantic)** | Le Petit Prince (Surprisal), Narratives (Embedding) |
| **Event (Narrative)** | Sherlock, Mr. Bean (Boundary) |

### By Language

| Language | Datasets |
|----------|----------|
| **English** | Narratives, Sherlock |
| **Multilingual** | Le Petit Prince (CN/EN/FR) |
| **Korean** | SONG |
| **Non-verbal** | Mr. Bean |
        """)
