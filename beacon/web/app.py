"""Main Gradio app for BEACON web platform."""

import gradio as gr

from beacon.web.config import WebConfig, DEFAULT_CONFIG
from beacon.web.data.loader import ResultCache
from beacon.web.tabs import leaderboard, datasets, comparison, submit


def create_app(config: WebConfig = None) -> gr.Blocks:
    """Create the main Gradio Blocks app.

    Args:
        config: Web configuration. Uses default if not provided.

    Returns:
        Gradio Blocks app.
    """
    if config is None:
        config = DEFAULT_CONFIG

    # Initialize result cache
    cache = ResultCache(
        results_dir=config.results_dir,
        refresh_interval=config.cache_refresh_seconds,
    )

    # Pre-load results
    cache.get_results()

    # Create Gradio app
    with gr.Blocks(title=config.title) as app:
        # Header
        gr.Markdown("""
# BEACON Benchmark

**B**enchmark for **E**cological **A**ssessment of **C**ognitive/**O**perative **N**eural function

> Evaluating Brain Foundation Models on naturalistic fMRI data
        """)

        # Tabs
        with gr.Tabs():
            with gr.Tab("🏆 Leaderboard"):
                leaderboard.create_tab(cache)

            with gr.Tab("📚 Datasets"):
                datasets.create_tab(cache)

            with gr.Tab("🔬 Comparison"):
                comparison.create_tab(cache)

            if config.enable_submission:
                with gr.Tab("📤 Submit"):
                    submit.create_tab(cache, config)

        # Footer
        gr.Markdown("---")
        gr.Markdown("""
**BEACON** | Transconnectome Lab | Lab Internal

[GitHub](https://github.com/Transconnectome/beacon-benchmark) |
[Documentation](https://github.com/Transconnectome/beacon-benchmark/blob/main/README.md)
        """)

    return app


def main():
    """Run the app with default configuration."""
    app = create_app()
    app.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
    )


if __name__ == "__main__":
    main()
