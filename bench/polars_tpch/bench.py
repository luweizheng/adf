#!/usr/bin/env python3

from __future__ import annotations

import argparse
import gc
import importlib.util
import json
import math
import os
import resource
import statistics
import sys
import time
import traceback
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType
from typing import Any

import polars as pl

from bench.polars_tpch.runtime import TPCHContext


@dataclass(slots=True)
class QueryExecResult:
    compiled: bool
    correctness: bool
    runtime_ms: float
    runtime_stats: dict[str, float]
    ref_runtime_ms: float
    ref_runtime_stats: dict[str, float]
    max_rss_mb: float
    profile_rows: int


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Benchmark a Polars TPC-H query.")
    parser.add_argument("--ref", required=True, help="Path to the reference query module.")
    parser.add_argument("--solution", required=True, help="Path to the optimized query module.")
    parser.add_argument("--dataset-root", required=True, help="TPC-H parquet root.")
    parser.add_argument("--artifacts-dir", default=".", help="Directory for plans, profiles, and metrics.")
    parser.add_argument("--num-perf-trials", type=int, default=5, help="Number of timed trials.")
    parser.add_argument("--num-warmup-trials", type=int, default=1, help="Number of warmup trials.")
    return parser.parse_args()


def load_module(path: str, module_name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load module from {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def ensure_query(module: ModuleType) -> None:
    if not hasattr(module, "build_query"):
        raise AttributeError(f"Module {module.__name__} must define build_query(ctx)")


def build_query(module: ModuleType, dataset_root: str) -> pl.LazyFrame | pl.DataFrame:
    ctx = TPCHContext(dataset_root)
    query = module.build_query(ctx)
    if not isinstance(query, (pl.LazyFrame, pl.DataFrame)):
        raise TypeError(
            f"build_query(ctx) must return polars.LazyFrame or polars.DataFrame, got {type(query)!r}"
        )
    return query


def explain_query(module: ModuleType, dataset_root: str, optimized: bool) -> str:
    query = build_query(module, dataset_root)
    if isinstance(query, pl.DataFrame):
        return "<eager DataFrame; no logical plan available>"
    return query.explain(format="tree", optimized=optimized)


def collect_query(module: ModuleType, dataset_root: str) -> pl.DataFrame:
    query = build_query(module, dataset_root)
    if isinstance(query, pl.DataFrame):
        return query
    return query.collect()


def profile_query(module: ModuleType, dataset_root: str) -> tuple[pl.DataFrame, pl.DataFrame]:
    query = build_query(module, dataset_root)
    if isinstance(query, pl.DataFrame):
        return query, pl.DataFrame()
    return query.profile()


def benchmark_query(module: ModuleType, dataset_root: str, warmups: int, trials: int) -> dict[str, float]:
    for _ in range(warmups):
        _ = collect_query(module, dataset_root)
        gc.collect()

    elapsed_ms: list[float] = []
    for _ in range(trials):
        gc.collect()
        start = time.perf_counter()
        _ = collect_query(module, dataset_root)
        elapsed_ms.append((time.perf_counter() - start) * 1000.0)

    mean_ms = statistics.mean(elapsed_ms)
    std_ms = statistics.stdev(elapsed_ms) if len(elapsed_ms) > 1 else 0.0
    return {
        "mean": round(mean_ms, 3),
        "std": round(std_ms, 3),
        "min": round(min(elapsed_ms), 3),
        "max": round(max(elapsed_ms), 3),
        "num_trials": float(len(elapsed_ms)),
    }


def normalize_result(module: ModuleType, df: pl.DataFrame) -> pl.DataFrame:
    normalized = df
    if hasattr(module, "normalize_result"):
        normalized = module.normalize_result(df)

    sort_by = getattr(module, "SORT_BY", None)
    if sort_by is None:
        sort_by = normalized.columns
    if sort_by:
        normalized = normalized.sort(sort_by)
    return normalized.select(normalized.columns)


def compare_frames(reference: pl.DataFrame, candidate: pl.DataFrame, ref_module: ModuleType, sol_module: ModuleType) -> bool:
    ref_df = normalize_result(ref_module, reference)
    sol_df = normalize_result(sol_module, candidate)

    if ref_df.columns != sol_df.columns:
        return False
    if ref_df.height != sol_df.height:
        return False

    atol = max(float(getattr(ref_module, "ATOL", 1e-6)), float(getattr(sol_module, "ATOL", 1e-6)))
    rtol = max(float(getattr(ref_module, "RTOL", 1e-6)), float(getattr(sol_module, "RTOL", 1e-6)))

    for column in ref_df.columns:
        ref_values = ref_df[column].to_list()
        sol_values = sol_df[column].to_list()
        for ref_value, sol_value in zip(ref_values, sol_values, strict=True):
            if ref_value is None or sol_value is None:
                if ref_value != sol_value:
                    return False
                continue
            if isinstance(ref_value, float) or isinstance(sol_value, float):
                if not math.isclose(float(ref_value), float(sol_value), rel_tol=rtol, abs_tol=atol):
                    return False
                continue
            if ref_value != sol_value:
                return False
    return True


def max_rss_mb() -> float:
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if sys.platform == "darwin":
        return round(rss / (1024 * 1024), 3)
    return round(rss / 1024.0, 3)


def write_text(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


def write_artifacts(
    artifacts_dir: Path,
    ref_module: ModuleType,
    sol_module: ModuleType,
    dataset_root: str,
    profile_df: pl.DataFrame,
    metrics: dict[str, Any],
) -> None:
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    write_text(artifacts_dir / "_bench_plan_unoptimized.txt", explain_query(sol_module, dataset_root, optimized=False))
    write_text(artifacts_dir / "_bench_plan_optimized.txt", explain_query(sol_module, dataset_root, optimized=True))
    write_text(artifacts_dir / "_bench_ref_plan_optimized.txt", explain_query(ref_module, dataset_root, optimized=True))
    if not profile_df.is_empty():
        profile_df.write_csv(artifacts_dir / "_bench_profile.csv")
    (artifacts_dir / "_bench_metrics.json").write_text(json.dumps(metrics, indent=2, sort_keys=True), encoding="utf-8")


def evaluate(args: argparse.Namespace) -> QueryExecResult:
    ref_module = load_module(args.ref, "adf_ref_query")
    sol_module = load_module(args.solution, "adf_solution_query")
    ensure_query(ref_module)
    ensure_query(sol_module)

    reference_df = collect_query(ref_module, args.dataset_root)
    candidate_df = collect_query(sol_module, args.dataset_root)
    correctness = compare_frames(reference_df, candidate_df, ref_module, sol_module)

    _, profile_df = profile_query(sol_module, args.dataset_root)
    ref_runtime_stats = benchmark_query(ref_module, args.dataset_root, args.num_warmup_trials, args.num_perf_trials)
    runtime_stats = benchmark_query(sol_module, args.dataset_root, args.num_warmup_trials, args.num_perf_trials)

    result = QueryExecResult(
        compiled=True,
        correctness=correctness,
        runtime_ms=runtime_stats["mean"],
        runtime_stats=runtime_stats,
        ref_runtime_ms=ref_runtime_stats["mean"],
        ref_runtime_stats=ref_runtime_stats,
        max_rss_mb=max_rss_mb(),
        profile_rows=profile_df.height,
    )

    metrics = {
        "compiled": result.compiled,
        "correct": result.correctness,
        "runtime_ms": result.runtime_ms,
        "runtime_stats": result.runtime_stats,
        "ref_runtime_ms": result.ref_runtime_ms,
        "ref_runtime_stats": result.ref_runtime_stats,
        "speedup": round(result.ref_runtime_ms / result.runtime_ms, 4) if result.runtime_ms > 0 else None,
        "max_rss_mb": result.max_rss_mb,
        "profile_rows": result.profile_rows,
        "dataset_root": os.path.abspath(args.dataset_root),
        "query_name": getattr(sol_module, "QUERY_NAME", getattr(ref_module, "QUERY_NAME", None)),
    }
    write_artifacts(Path(args.artifacts_dir), ref_module, sol_module, args.dataset_root, profile_df, metrics)
    return result


def main() -> int:
    args = parse_args()
    try:
        result = evaluate(args)
        print(f"COMPILED: {result.compiled}")
        print(f"CORRECT: {result.correctness}")
        print(f"RUNTIME_MS: {result.runtime_ms:.3f}")
        print(f"REF_RUNTIME_MS: {result.ref_runtime_ms:.3f}")
        if result.runtime_ms > 0:
            print(f"SPEEDUP: {result.ref_runtime_ms / result.runtime_ms:.4f}x")
        else:
            print("SPEEDUP: nan")
        print(f"MAX_RSS_MB: {result.max_rss_mb:.3f}")
        print(f"PROFILE_ROWS: {result.profile_rows}")
        print(f"ARTIFACTS_DIR: {os.path.abspath(args.artifacts_dir)}")
        return 0 if result.correctness else 1
    except Exception:
        print("COMPILED: False")
        print("CORRECT: False")
        print("RUNTIME_MS: -1")
        print("REF_RUNTIME_MS: -1")
        print("SPEEDUP: nan")
        print(f"MAX_RSS_MB: {max_rss_mb():.3f}")
        print("PROFILE_ROWS: 0")
        print(f"ARTIFACTS_DIR: {os.path.abspath(args.artifacts_dir)}")
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
