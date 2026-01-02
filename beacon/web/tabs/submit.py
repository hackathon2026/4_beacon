"""Result Submission tab for BEACON web platform."""

import gradio as gr
import yaml
import shutil
from pathlib import Path
from datetime import datetime
from typing import Tuple

from beacon.web.data.loader import ResultCache
from beacon.web.config import WebConfig


# Required fields in eval.yaml
REQUIRED_FIELDS = ["experiment_id", "benchmark_id", "model_id", "metrics", "timestamp"]


def create_tab(cache: ResultCache, config: WebConfig) -> None:
    """Create the Result Submission tab."""

    def validate_yaml(file) -> Tuple[str, str, bool]:
        """Validate uploaded YAML file."""
        if file is None:
            return "⏳ Upload a file to validate.", "", False

        try:
            with open(file.name, 'r') as f:
                content = f.read()
                data = yaml.safe_load(content)

            if not data:
                return "❌ **Validation Failed**: Empty file.", content, False

            # Check required fields
            missing = [f for f in REQUIRED_FIELDS if f not in data]
            if missing:
                return f"❌ **Validation Failed**: Missing fields: `{', '.join(missing)}`", content, False

            # Check metrics
            if not isinstance(data.get("metrics"), dict):
                return "❌ **Validation Failed**: `metrics` must be a dictionary.", content, False

            if not data["metrics"]:
                return "❌ **Validation Failed**: `metrics` cannot be empty.", content, False

            # Check for existing experiment_id
            results_path = Path(config.results_dir)
            existing_file = results_path / f"{data['experiment_id']}.yaml"
            if existing_file.exists():
                return f"⚠️ **Warning**: Experiment ID `{data['experiment_id']}` already exists. Submission will overwrite.", content, True

            # Success
            metrics_list = ", ".join(f"`{k}`" for k in data["metrics"].keys())
            return f"""✅ **Validation Passed**

| Field | Value |
|-------|-------|
| Experiment ID | `{data['experiment_id']}` |
| Benchmark | `{data['benchmark_id']}` |
| Model | `{data['model_id']}` |
| Metrics | {metrics_list} |
| Timestamp | `{data.get('timestamp', 'N/A')}` |
""", content, True

        except yaml.YAMLError as e:
            return f"❌ **Validation Failed**: Invalid YAML syntax\n```\n{str(e)}\n```", "", False
        except Exception as e:
            return f"❌ **Validation Failed**: {str(e)}", "", False

    def submit_result(file) -> str:
        """Submit validated result."""
        if file is None:
            return "❌ No file uploaded."

        try:
            # Parse the file
            with open(file.name, 'r') as f:
                data = yaml.safe_load(f)

            if not data:
                return "❌ Empty file."

            # Generate filename
            exp_id = data['experiment_id']
            results_path = Path(config.results_dir)
            results_path.mkdir(parents=True, exist_ok=True)

            dest_path = results_path / f"{exp_id}.yaml"

            # Copy file
            shutil.copy(file.name, dest_path)

            # Force cache refresh
            cache.get_results(force_refresh=True)

            return f"""✅ **Submission Successful!**

Your result has been added to the leaderboard.

| Field | Value |
|-------|-------|
| Experiment ID | `{exp_id}` |
| Saved to | `{dest_path}` |
| Timestamp | `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}` |

🔄 The leaderboard has been refreshed. Switch to the **Leaderboard** tab to see your ranking.
"""

        except Exception as e:
            return f"❌ **Submission Failed**: {str(e)}"

    # UI Components
    gr.Markdown("## 📤 Submit Results")
    gr.Markdown("""
Upload your `eval.yaml` file to add results to the leaderboard.

**Requirements:**
- Valid YAML format
- Must include: `experiment_id`, `benchmark_id`, `model_id`, `metrics`, `timestamp`
- Lab internal submissions only
    """)

    with gr.Row():
        with gr.Column(scale=2):
            # File upload
            file_upload = gr.File(
                label="Upload eval.yaml",
                file_types=[".yaml", ".yml"],
                file_count="single",
            )

            # Validation status
            validation_status = gr.Markdown("⏳ Upload a file to validate.")

            # Preview
            with gr.Accordion("📄 File Preview", open=False):
                file_preview = gr.Code(language="yaml", label="Content", interactive=False)

            # Submit button
            submit_btn = gr.Button("📤 Submit to Leaderboard", variant="primary", interactive=False)

            # Result message
            result_message = gr.Markdown("")

        with gr.Column(scale=1):
            gr.Markdown("""
### 📋 eval.yaml Schema

```yaml
experiment_id: my_exp_001
benchmark_id: BM-SEX
model_id: my_model
dataset_id: lepetitprince

metrics:
  accuracy: 0.85
  balanced_accuracy: 0.83

timestamp: '2025-01-02T10:00:00'

cv_results:
  n_folds: 5
  mean:
    accuracy: 0.84
  std:
    accuracy: 0.03

metadata:
  n_train: 39
  n_test: 10
```

### Required Fields
- `experiment_id`: Unique identifier
- `benchmark_id`: e.g., BM-SEX, BM-AGE
- `model_id`: Model name
- `metrics`: Dict of metric values
- `timestamp`: ISO format
            """)

    # Event handlers
    def on_file_change(file):
        status, content, is_valid = validate_yaml(file)
        return status, content, gr.update(interactive=is_valid)

    file_upload.change(
        fn=on_file_change,
        inputs=[file_upload],
        outputs=[validation_status, file_preview, submit_btn],
    )

    submit_btn.click(
        fn=submit_result,
        inputs=[file_upload],
        outputs=[result_message],
    )
