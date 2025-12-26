"""Command-line interface for BEACON.

Usage:
    beacon run --task sex --model ridge --dataset lepetitprince --data-dir /path/to/data
    beacon run --task age --model pca_ridge --dataset lepetitprince --language EN
    beacon list datasets
    beacon list models
"""

import argparse
import sys
from pathlib import Path
from datetime import datetime

from beacon import __version__


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        prog='beacon',
        description='BEACON: Benchmark for Ecological Assessment of Cognitive/Neural Function',
    )
    parser.add_argument(
        '--version', action='version', version=f'beacon {__version__}'
    )

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Run command
    run_parser = subparsers.add_parser('run', help='Run a benchmark')
    run_parser.add_argument('--task', '-t', required=True, choices=['sex', 'age'],
                           help='Task to run (sex=classification, age=regression)')
    run_parser.add_argument('--model', '-m', required=True, choices=['ridge', 'pca_ridge'],
                           help='Model to use')
    run_parser.add_argument('--dataset', '-d', required=True, choices=['lepetitprince'],
                           help='Dataset to use')
    run_parser.add_argument('--data-dir', required=True, type=str,
                           help='Path to dataset directory')
    run_parser.add_argument('--language', type=str, default=None,
                           help='Language filter (CN, EN, FR)')
    run_parser.add_argument('--n-folds', type=int, default=5,
                           help='Number of CV folds (default: 5)')
    run_parser.add_argument('--n-components', type=int, default=100,
                           help='PCA components for pca_ridge (default: 100)')
    run_parser.add_argument('--smoothing', type=float, default=None,
                           help='Spatial smoothing FWHM in mm (default: None, no smoothing)')
    run_parser.add_argument('--output', '-o', type=str, default=None,
                           help='Output path for eval.yaml (default: results/)')
    run_parser.add_argument('--experiment-id', type=str, default=None,
                           help='Experiment ID (default: auto-generated)')
    run_parser.add_argument('--seed', type=int, default=42,
                           help='Random seed for reproducibility (default: 42)')
    run_parser.add_argument('--quiet', '-q', action='store_true',
                           help='Suppress verbose output')

    # List command
    list_parser = subparsers.add_parser('list', help='List available components')
    list_parser.add_argument(
        'component',
        choices=['datasets', 'tasks', 'models'],
        help='Component type to list',
    )

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        return 0

    if args.command == 'run':
        return run_benchmark(args)

    if args.command == 'list':
        return list_components(args)

    return 0


def run_benchmark(args):
    """Execute benchmark run command."""
    # Import here to avoid slow startup
    from beacon.datasets import LePetitPrinceDataset
    from beacon.tasks import ScalarTask
    from beacon.models import RidgeBaseline, PCARidgeBaseline
    from beacon.evaluation import EvaluationEngine, EvalResult, EvaluationResult
    from beacon.preprocessing import SpatialSmoother

    verbose = not args.quiet

    if verbose:
        print("="*60)
        print("BEACON Benchmark Runner")
        print("="*60)

    # 1. Load dataset
    if verbose:
        print(f"\n[1/4] Loading dataset: {args.dataset}")

    if args.dataset == 'lepetitprince':
        dataset = LePetitPrinceDataset(
            data_dir=args.data_dir,
            language=args.language,
        )
    else:
        print(f"Error: Unknown dataset '{args.dataset}'")
        return 1

    if verbose:
        print(f"  Loaded {len(dataset)} subjects")

    # 2. Create preprocessor (if smoothing requested)
    preprocessor = None
    if args.smoothing is not None and args.smoothing > 0:
        preprocessor = SpatialSmoother(fwhm=args.smoothing)
        if verbose:
            print(f"\n[2/5] Creating preprocessor: {preprocessor.name}")

    # 3. Create task
    if verbose:
        step = "[3/5]" if preprocessor else "[2/4]"
        print(f"\n{step} Creating task: {args.task}")

    task_type = 'classification' if args.task == 'sex' else 'regression'
    task = ScalarTask(
        dataset=dataset,
        target=args.task,
        task_type=task_type,
        preprocessor=preprocessor,
    )

    if verbose:
        print(f"  Task: {task.task_name}")
        print(f"  Type: {task_type}")
        if preprocessor:
            print(f"  Preprocessor: {preprocessor.name}")

    # 4. Create model
    if verbose:
        step = "[4/5]" if preprocessor else "[3/4]"
        print(f"\n{step} Creating model: {args.model}")

    if args.model == 'ridge':
        model = RidgeBaseline(task_type=task_type)
    elif args.model == 'pca_ridge':
        model = PCARidgeBaseline(
            task_type=task_type,
            n_components=args.n_components,
        )
    else:
        print(f"Error: Unknown model '{args.model}'")
        return 1

    if verbose:
        print(f"  Model: {model.model_name}")

    # 5. Run evaluation (with 8:2 train-test split)
    if verbose:
        step = "[5/5]" if preprocessor else "[4/4]"
        print(f"\n{step} Running evaluation (80/20 split + {args.n_folds}-fold CV)...")

    engine = EvaluationEngine(n_folds=args.n_folds, test_size=0.2, random_state=args.seed)
    eval_result = engine.run_evaluation(task, model, verbose=verbose)

    # Generate experiment ID
    if args.experiment_id:
        exp_id = args.experiment_id
    else:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        exp_id = f"{args.task}_{args.model}_{timestamp}"

    # Create EvalResult with new structure
    result = EvalResult(
        experiment_id=exp_id,
        benchmark_id=task.task_name,
        model_id=model.model_name,
        metrics={
            'train': eval_result.train_metrics,
            'cv_val': eval_result.cv_val_metrics,
            'test': eval_result.test_metrics,
        },
        dataset_id=args.dataset,
        cv_results={
            'n_folds': args.n_folds,
            'cv_val_std': eval_result.cv_val_std,
            'data_split': {
                'n_train': eval_result.n_train,
                'n_test': eval_result.n_test,
                'test_ratio': 0.2,
            },
            'fold_results': eval_result.cv_result.fold_metrics,
        },
        metadata={
            'n_folds': args.n_folds,
            'random_seed': args.seed,
            'language': args.language,
            'smoothing_fwhm': args.smoothing,
            'model_params': model.get_params(),
            'task_config': task.get_config(),
        },
    )

    # Save results
    if args.output:
        output_path = Path(args.output)
    else:
        output_dir = Path('results')
        output_dir.mkdir(exist_ok=True)
        output_path = output_dir / f"{exp_id}.yaml"

    result.to_yaml(output_path)

    if verbose:
        print(f"\nSaved to: {output_path}")

    return 0


def list_components(args):
    """List available components."""
    from beacon.core.registry import Registry

    component = args.component

    if component == 'datasets':
        print("\nAvailable Datasets:")
        print("-" * 40)
        datasets = Registry.list_datasets()
        if datasets:
            for name in datasets:
                print(f"  - {name}")
        else:
            print("  (none registered)")

    elif component == 'tasks':
        print("\nAvailable Tasks:")
        print("-" * 40)
        tasks = Registry.list_tasks()
        if tasks:
            for name in tasks:
                print(f"  - {name}")
        else:
            print("  (none registered)")

    elif component == 'models':
        print("\nAvailable Models:")
        print("-" * 40)
        models = Registry.list_models()
        if models:
            for name in models:
                print(f"  - {name}")
        else:
            print("  (none registered)")

    return 0


if __name__ == '__main__':
    sys.exit(main())
