"""Registry for datasets, tasks, and models."""

from typing import Any, Callable, Dict, Optional, Type


class Registry:
    """Central registry for BEACON components."""

    _datasets: Dict[str, Type] = {}
    _tasks: Dict[str, Type] = {}
    _models: Dict[str, Type] = {}
    _benchmarks: Dict[str, Dict] = {}

    @classmethod
    def register_dataset(cls, name: str) -> Callable:
        """Decorator to register a dataset class."""

        def decorator(dataset_cls: Type) -> Type:
            cls._datasets[name] = dataset_cls
            return dataset_cls

        return decorator

    @classmethod
    def register_task(cls, name: str) -> Callable:
        """Decorator to register a task class."""

        def decorator(task_cls: Type) -> Type:
            cls._tasks[name] = task_cls
            return task_cls

        return decorator

    @classmethod
    def register_model(cls, name: str) -> Callable:
        """Decorator to register a model class."""

        def decorator(model_cls: Type) -> Type:
            cls._models[name] = model_cls
            return model_cls

        return decorator

    @classmethod
    def register_benchmark(cls, benchmark_id: str, config: Dict) -> None:
        """Register a benchmark configuration."""
        cls._benchmarks[benchmark_id] = config

    @classmethod
    def get_dataset(cls, name: str) -> Optional[Type]:
        """Get dataset class by name."""
        return cls._datasets.get(name)

    @classmethod
    def get_task(cls, name: str) -> Optional[Type]:
        """Get task class by name."""
        return cls._tasks.get(name)

    @classmethod
    def get_model(cls, name: str) -> Optional[Type]:
        """Get model class by name."""
        return cls._models.get(name)

    @classmethod
    def get_benchmark(cls, benchmark_id: str) -> Optional[Dict]:
        """Get benchmark config by ID."""
        return cls._benchmarks.get(benchmark_id)

    @classmethod
    def list_datasets(cls) -> list:
        """List all registered datasets."""
        return list(cls._datasets.keys())

    @classmethod
    def list_tasks(cls) -> list:
        """List all registered tasks."""
        return list(cls._tasks.keys())

    @classmethod
    def list_models(cls) -> list:
        """List all registered models."""
        return list(cls._models.keys())

    @classmethod
    def list_benchmarks(cls) -> list:
        """List all registered benchmarks."""
        return list(cls._benchmarks.keys())
