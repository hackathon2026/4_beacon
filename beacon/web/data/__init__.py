"""Data loading and caching for BEACON web platform."""

from beacon.web.data.loader import ResultCache
from beacon.web.data.schemas import BenchmarkResult, LeaderboardEntry

__all__ = ["ResultCache", "BenchmarkResult", "LeaderboardEntry"]
