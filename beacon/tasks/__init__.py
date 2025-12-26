"""Task implementations for BEACON."""

from beacon.tasks.base import BaseTask
from beacon.tasks.scalar import ScalarTask
from beacon.tasks.timeseries import TimeseriesTask

__all__ = ["BaseTask", "ScalarTask", "TimeseriesTask"]
