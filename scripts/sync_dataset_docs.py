#!/usr/bin/env python3
"""
Dataset Documentation Sync Script

YAML 메타데이터를 기반으로 문서들을 동기화합니다.
- configs/datasets/*.yaml → DATASETS.md, 도메인별 md, comprehensive reports

Usage:
    python scripts/sync_dataset_docs.py                    # 전체 동기화
    python scripts/sync_dataset_docs.py --dataset emofilm  # 특정 데이터셋만
    python scripts/sync_dataset_docs.py --check            # 불일치 체크만 (수정 안함)
    python scripts/sync_dataset_docs.py --show narratives  # 데이터셋 정보 출력

Author: BEACON Team
Last Updated: 2026-01-15
"""

import argparse
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Any

import yaml

# 프로젝트 루트
PROJECT_ROOT = Path(__file__).parent.parent
CONFIGS_DIR = PROJECT_ROOT / "configs" / "datasets"
DATASETS_MD = PROJECT_ROOT / "DATASETS.md"


def load_dataset_yaml(dataset_name: str) -> Optional[Dict[str, Any]]:
    """YAML 파일 로드"""
    yaml_path = CONFIGS_DIR / f"{dataset_name}.yaml"
    if not yaml_path.exists():
        print(f"Warning: {yaml_path} not found")
        return None

    with open(yaml_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def load_all_datasets() -> Dict[str, Dict[str, Any]]:
    """모든 데이터셋 YAML 로드"""
    datasets = {}
    for yaml_file in CONFIGS_DIR.glob("*.yaml"):
        if yaml_file.name.startswith("_"):
            continue  # Skip schema
        name = yaml_file.stem
        data = load_dataset_yaml(name)
        if data:
            datasets[name] = data
    return datasets


def get_status_emoji(status: str) -> str:
    """상태를 이모지로 변환"""
    mapping = {
        "ready": "✅",
        "in_progress": "🔄",
        "blocked": "⏸️",
        "raw": "📦",
    }
    return mapping.get(status, "❓")


def format_master_table_row(data: Dict[str, Any]) -> str:
    """DATASETS.md Master Table 행 생성"""
    # 필드 추출
    name = data.get("short_name", data.get("name", "Unknown"))
    modality = data.get("modality", "?")
    rest = "✅" if data.get("rest", False) else "❌"

    domains = data.get("domains", [])
    domain_str = " > ".join(domains) if domains else "?"

    functions = data.get("functions", [])
    func_str = ", ".join(functions[:3]) if functions else "?"  # 최대 3개

    ds_id = data.get("id", "?")
    n = data.get("n", "?")
    tr = data.get("tr", "?")
    if isinstance(tr, (int, float)):
        tr = f"{tr}s"

    scanner = data.get("scanner", "?")
    # 7T 강조
    if "7T" in str(scanner):
        scanner = f"**7T** {scanner.replace('7T', '').strip()}"

    size_raw = data.get("size_raw", "?")
    size_deriv = data.get("size_deriv", "?")

    # Clinical 정보
    clinical = "-"
    if "clinical" in data:
        clinical = data["clinical"]

    status = get_status_emoji(data.get("status", "raw"))

    # Bold name if ready
    if data.get("status") == "ready":
        name = f"**{name}**"

    return f"| {name} | {modality} | {rest} | {domain_str} | {func_str} | {ds_id} | {n} | {tr} | {scanner} | {size_raw} | {size_deriv} | {clinical} | {status} |"


def check_consistency(datasets: Dict[str, Dict[str, Any]]) -> List[str]:
    """DATASETS.md와 YAML 간의 불일치 체크"""
    issues = []

    if not DATASETS_MD.exists():
        issues.append("DATASETS.md not found")
        return issues

    content = DATASETS_MD.read_text(encoding='utf-8')

    for name, data in datasets.items():
        ds_id = data.get("id", "")

        # ID로 행 찾기
        pattern = rf"\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|\s*{ds_id}\s*\|([^|]*)\|([^|]*)\|"
        match = re.search(pattern, content)

        if not match:
            issues.append(f"{name}: Not found in DATASETS.md (id={ds_id})")
            continue

        # N 체크
        doc_n = match.group(1).strip()
        yaml_n = str(data.get("n", ""))
        if doc_n != yaml_n and yaml_n not in doc_n:
            issues.append(f"{name}: N mismatch - YAML={yaml_n}, Doc={doc_n}")

        # TR 체크
        doc_tr = match.group(2).strip()
        yaml_tr = data.get("tr", "")
        yaml_tr_str = f"{yaml_tr}s" if isinstance(yaml_tr, (int, float)) else str(yaml_tr)
        if yaml_tr_str not in doc_tr and str(yaml_tr) not in doc_tr:
            issues.append(f"{name}: TR mismatch - YAML={yaml_tr}, Doc={doc_tr}")

    return issues


def show_dataset(name: str) -> None:
    """데이터셋 정보 출력"""
    data = load_dataset_yaml(name)
    if not data:
        print(f"Dataset '{name}' not found")
        return

    print(f"\n{'='*60}")
    print(f"Dataset: {data.get('name', name)}")
    print(f"{'='*60}")
    print(f"ID: {data.get('id', '?')}")
    print(f"N: {data.get('n', '?')} {data.get('n_note', '')}")
    print(f"TR: {data.get('tr', '?')}s")
    print(f"Scanner: {data.get('scanner', '?')}")
    print(f"Status: {data.get('status', '?')} - {data.get('status_note', '')}")
    print(f"Path: {data.get('path', '?')}")

    print(f"\nDomains: {', '.join(data.get('domains', []))}")
    print(f"Functions: {', '.join(data.get('functions', []))}")

    papers = data.get('key_papers', [])
    if papers:
        print(f"\nKey Papers ({len(papers)}):")
        for p in papers:
            paper_type = p.get('type', '')
            marker = "📄" if paper_type == "dataset" else "📖"
            print(f"  {marker} {p.get('authors', '?')} ({p.get('year', '?')}) - {p.get('journal', '?')}")
            print(f"     {p.get('title', '?')}")

    tasks = data.get('tasks', [])
    if tasks:
        print(f"\nBEACON Tasks: {', '.join(tasks)}")

    print()


def list_datasets() -> None:
    """모든 데이터셋 목록 출력"""
    datasets = load_all_datasets()

    print(f"\nAvailable datasets ({len(datasets)}):")
    print("-" * 50)

    for name, data in sorted(datasets.items()):
        status = get_status_emoji(data.get("status", "raw"))
        n = data.get("n", "?")
        papers = len(data.get("key_papers", []))
        print(f"  {status} {name}: N={n}, {papers} papers")

    print()


def main():
    parser = argparse.ArgumentParser(description="Sync dataset documentation from YAML")
    parser.add_argument("--dataset", "-d", help="Sync specific dataset only")
    parser.add_argument("--check", "-c", action="store_true", help="Check consistency only")
    parser.add_argument("--show", "-s", help="Show dataset info")
    parser.add_argument("--list", "-l", action="store_true", help="List all datasets")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")

    args = parser.parse_args()

    if args.list:
        list_datasets()
        return

    if args.show:
        show_dataset(args.show)
        return

    # 데이터셋 로드
    if args.dataset:
        data = load_dataset_yaml(args.dataset)
        if not data:
            sys.exit(1)
        datasets = {args.dataset: data}
    else:
        datasets = load_all_datasets()

    if not datasets:
        print("No datasets found")
        sys.exit(1)

    print(f"Loaded {len(datasets)} dataset(s)")

    # 일관성 체크
    issues = check_consistency(datasets)

    if issues:
        print(f"\n⚠️  Found {len(issues)} inconsistencies:")
        for issue in issues:
            print(f"  - {issue}")
    else:
        print("\n✅ All datasets consistent with documentation")

    if args.check:
        # 체크만 하고 종료
        sys.exit(1 if issues else 0)

    # TODO: 실제 동기화 구현
    # 현재는 체크 기능만 구현
    print("\n💡 Full sync not yet implemented. Use --check to verify consistency.")
    print("   Manual update workflow:")
    print("   1. Edit configs/datasets/<name>.yaml")
    print("   2. Run: python scripts/sync_dataset_docs.py --check")
    print("   3. Manually update DATASETS.md and domain files if needed")


if __name__ == "__main__":
    main()
