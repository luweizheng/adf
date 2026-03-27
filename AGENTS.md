# ADF Local Instructions

This repository is for **query-level dataframe optimization**, not Polars source-code optimization.

## Objective

- Compare and optimize TPC-H queries over the local SF10 parquet dataset.
- Default target engine: **Polars LazyFrame**.
- Optimize only the query program in the selected task's `solution/query.py`.
- Do **not** modify Polars or external library source code.

## Environment

- Always use this Python unless explicitly told otherwise:
  - `/Users/luweizheng/miniconda3/bin/python3`
- Default dataset root:
  - `/Users/luweizheng/dataset/tpch/SF10`

## Benchmark Protocol

- Use the built-in benchmark in `bench/polars_tpch/`.
- Initialize runs with:

```bash
$ADF_PYTHON scripts/setup_default_bench.py \
  --python $ADF_PYTHON \
  --task-dir task/tpch/<query> \
  --dataset-root $TPCH_DATASET_ROOT
```

- This preserves the current `task/tpch/<query>/solution/query.py`.
- Add `--reset-solution` only when you explicitly want to restore the canonical baseline into `solution/`.
- Recommended shell setup:

```bash
export ADF_PYTHON=$(which python3)
export TPCH_DATASET_ROOT=/path/to/tpch/SF10
```

- Run benchmarks with:

```bash
bash task/tpch/<query>/scripts/bench.sh baseline
bash task/tpch/<query>/scripts/bench.sh iter-N
```

- The benchmark already records:
  - correctness
  - repeated runtime
  - max RSS
  - optimized/unoptimized plans
  - Polars `LazyFrame.profile()` output

## Query Policy

- Keep `task/tpch/qxx/query.py` close to official or spec-faithful baselines, with only the minimum local schema adaptation required.
- The local TPC-H parquet schema uses **uppercase column names** such as `L_ORDERKEY`, `P_NAME`, `N_NAME`.
- Some tables in `SF10` are parquet files without a `.parquet` suffix; the runtime already handles this.
- Keep `scan(...)` definitions in the query itself so projection pushdown opportunities remain visible.
- Put optimizations in the task-local `solution/`, not in the canonical `query.py`, unless explicitly updating the baseline.

## Search Strategy

- Start from a correct baseline query.
- Inspect:
  - `_bench_plan_unoptimized.txt`
  - `_bench_plan_optimized.txt`
  - `_bench_profile.csv`
  - `_bench_metrics.json`
- Optimize with semantic-preserving rewrites such as:
  - early projection
  - early filter pushdown
  - semijoin reduction
  - join reordering
  - dimension pre-join / enrichment decomposition
  - reusable filtered subplans
  - precomputing narrow helper relations

- Do not assume Polars has already found the best rewrite just because optimizer pushdown appears in the plan.
- Profile hot joins and large intermediate results first.

## TPC-H 22 Query Sweep

- The goal is to evaluate all 22 TPC-H queries eventually.
- Treat each query as a separate experiment branch/worktree when useful.
- For each query:
  1. establish a correct baseline
  2. record baseline metrics and plans
  3. run iterative rewrites
  4. update the task-local `ITERATIONS.md`
  5. keep the best correct version in the task-local `solution/`

- Prefer breadth only after the per-query loop is stable.
- It is acceptable to stop early on a query if improvements are within noise or no credible rewrite remains.

## Evaluation Standard

- A rewrite only counts if `CORRECT: True`.
- Strong win:
  - runtime improvement of at least `10%`
- Very strong win:
  - runtime improvement of at least `20%`, or a large hotspot collapse in profile/plan plus stable runtime gain
- Report both speed and memory. A faster query with much worse memory may not be a true win.

## Known Example

- `Q9` has already shown that a profile-guided rewrite can beat the official-style baseline substantially by reducing the large `(partkey, suppkey)` join inputs before the expensive join.
- Treat findings like this as optimizer-gap evidence, not as proof from a single query.
