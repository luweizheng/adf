#!/usr/bin/env python3

from __future__ import annotations

import argparse
import shutil
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Initialize ADF's built-in Polars TPC-H benchmark.")
    parser.add_argument("--query", required=True, help="Path to the baseline query module.")
    parser.add_argument("--dataset-root", required=True, help="TPC-H parquet root.")
    parser.add_argument(
        "--reference",
        help="Optional reference query module. Defaults to the baseline query copied into input/reference.py.",
    )
    parser.add_argument("--workdir", default=".", help="ADF working directory.")
    parser.add_argument("--num-perf-trials", type=int, default=5, help="Number of timed trials.")
    parser.add_argument("--num-warmup-trials", type=int, default=1, help="Number of warmup trials.")
    return parser.parse_args()


def write_bench_script(wrapper_path: Path, target_path: Path, command: str) -> None:
    content = wrapper_path.read_text(encoding="utf-8").replace("{{BENCH_COMMAND}}", command)
    target_path.write_text(content, encoding="utf-8")
    target_path.chmod(0o755)


def main() -> int:
    args = parse_args()
    root = Path(args.workdir).resolve()
    query_path = Path(args.query).resolve()
    ref_path = Path(args.reference).resolve() if args.reference else query_path

    input_dir = root / "input"
    solution_dir = root / "solution"
    scripts_dir = root / "scripts"

    input_dir.mkdir(parents=True, exist_ok=True)
    solution_dir.mkdir(parents=True, exist_ok=True)
    scripts_dir.mkdir(parents=True, exist_ok=True)

    input_query_path = input_dir / query_path.name
    solution_query_path = solution_dir / query_path.name
    input_reference_path = input_dir / "reference.py"

    shutil.copy2(query_path, input_query_path)
    shutil.copy2(query_path, solution_query_path)
    shutil.copy2(ref_path, input_reference_path)

    bench_command = (
        f'python3 bench/polars_tpch/bench.py '
        f'--ref "{input_reference_path.as_posix()}" '
        f'--solution "{solution_query_path.as_posix()}" '
        f'--dataset-root "{Path(args.dataset_root).resolve().as_posix()}" '
        f'--artifacts-dir "." '
        f'--num-perf-trials {args.num_perf_trials} '
        f'--num-warmup-trials {args.num_warmup_trials} '
        f'2>&1 | tee _bench_output.txt'
    )
    write_bench_script(root / "bench-wrapper.sh", scripts_dir / "bench.sh", bench_command)

    print(f"Initialized ADF benchmark in {root}")
    print(f"Baseline query: {input_query_path}")
    print(f"Solution query: {solution_query_path}")
    print(f"Reference query: {input_reference_path}")
    print(f"Benchmark script: {scripts_dir / 'bench.sh'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
