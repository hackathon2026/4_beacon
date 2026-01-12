"""Task implementations for BEACON."""

from beacon.tasks.base import BaseTask
from beacon.tasks.scalar import ScalarTask
from beacon.tasks.timeseries import TimeseriesTask
from beacon.tasks.emofilm_emotion import (
    EmotionTimeseriesTask,
    BENCHMARK_EMOTIONS,
    CPM_DOMAINS,
    ALL_EMOTIONS,
    create_emotion_task,
    create_valence_task,
    create_arousal_task,
    create_multitarget_task,
)

__all__ = [
    "BaseTask",
    "ScalarTask",
    "TimeseriesTask",
    "EmotionTimeseriesTask",
    "BENCHMARK_EMOTIONS",
    "CPM_DOMAINS",
    "ALL_EMOTIONS",
    "create_emotion_task",
    "create_valence_task",
    "create_arousal_task",
    "create_multitarget_task",
]
