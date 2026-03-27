#!/usr/bin/env python3

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Initialize ADF's built-in Polars TPC-H benchmark.")
    parser.add_argument("--task-dir", required=True, help="Task directory, for example task/tpch/q09.")
    parser.add_argument("--dataset-root", required=True, help="TPC-H parquet root.")
    parser.add_argument(
        "--python",
        help="Python executable used by the generated task-local bench.sh. Defaults to the current interpreter.",
    )
    parser.add_argument(
        "--reference",
        help="Optional reference query module. Defaults to <task-dir>/reference.py or <task-dir>/query.py.",
    )
    parser.add_argument(
        "--reset-solution",
        action="store_true",
        help="Overwrite <task-dir>/solution/query.py from the canonical baseline query.",
    )
    parser.add_argument("--num-perf-trials", type=int, default=5, help="Number of timed trials.")
    parser.add_argument("--num-warmup-trials", type=int, default=1, help="Number of warmup trials.")
    return parser.parse_args()


def resolve_python(python_arg: str | None) -> Path:
    candidate = python_arg or sys.executable
    if "/" in candidate or candidate.startswith("."):
        python_path = Path(candidate).expanduser().resolve()
        if not python_path.exists():
            raise SystemExit(f"Python executable not found: {candidate}")
        return python_path

    resolved = shutil.which(candidate)
    if resolved is None:
        raise SystemExit(f"Python executable not found on PATH: {candidate}")
    return Path(resolved).resolve()


def write_bench_script(wrapper_path: Path, target_path: Path, command: str) -> None:
    content = wrapper_path.read_text(encoding="utf-8").replace("{{BENCH_COMMAND}}", command)
    target_path.write_text(content, encoding="utf-8")
    target_path.chmod(0o755)


def main() -> int:
    args = parse_args()
    repo_root = Path(__file__).resolve().parents[1]
    task_dir = Path(args.task_dir).resolve()
    task_query_path = task_dir / "query.py"
    task_reference_path = Path(args.reference).resolve() if args.reference else task_dir / "reference.py"
    bench_python = resolve_python(args.python)

    task_dir.mkdir(parents=True, exist_ok=True)
    solution_dir = task_dir / "solution"
    scripts_dir = task_dir / "scripts"
    trajectory_dir = task_dir / "trajectory"
    solution_dir.mkdir(parents=True, exist_ok=True)
    scripts_dir.mkdir(parents=True, exist_ok=True)
    trajectory_dir.mkdir(parents=True, exist_ok=True)

    solution_query_path = solution_dir / "query.py"

    if not task_query_path.exists():
        raise SystemExit(f"Missing task baseline query: {task_query_path}")
    if not task_reference_path.exists():
        task_reference_path.write_text(task_query_path.read_text(encoding="utf-8"), encoding="utf-8")
    if args.reset_solution or not solution_query_path.exists():
        solution_query_path.write_text(task_query_path.read_text(encoding="utf-8"), encoding="utf-8")

    task_iterations_path = task_dir / "ITERATIONS.md"
    root_iterations_path = repo_root / "ITERATIONS.md"
    if not task_iterations_path.exists() and root_iterations_path.exists():
        task_iterations_path.write_text(root_iterations_path.read_text(encoding="utf-8"), encoding="utf-8")

    bench_command = (
        f'PYTHONPATH="{repo_root.as_posix()}:$PYTHONPATH" "{bench_python.as_posix()}" -m bench.polars_tpch.bench '
        f'--ref "{task_reference_path.as_posix()}" '
        f'--solution "{solution_query_path.as_posix()}" '
        f'--dataset-root "{Path(args.dataset_root).resolve().as_posix()}" '
        f'--artifacts-dir "." '
        f'--num-perf-trials {args.num_perf_trials} '
        f'--num-warmup-trials {args.num_warmup_trials} '
        f'2>&1 | tee _bench_output.txt'
    )
    write_bench_script(repo_root / "bench-wrapper.sh", scripts_dir / "bench.sh", bench_command)

    print(f"Initialized ADF benchmark in {task_dir}")
    print(f"Baseline query: {task_query_path}")
    print(f"Solution query: {solution_query_path}")
    print(f"Reference query: {task_reference_path}")
    print(f"Iterations log: {task_iterations_path}")
    print(f"Benchmark Python: {bench_python}")
    print(f"Benchmark script: {scripts_dir / 'bench.sh'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
