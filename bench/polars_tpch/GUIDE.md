# Polars TPC-H Benchmark

Built-in benchmark for ADF. This evaluator compares an optimized Polars query against a reference implementation over TPC-H parquet data.

## Query Contract

The reference and solution modules must export:

```python
def build_query(ctx):
    ...
```

- `ctx` is a `TPCHContext`.
- Return a `polars.LazyFrame` or `polars.DataFrame`.

Optional attributes:

- `QUERY_NAME`
- `SORT_BY`
- `ATOL`
- `RTOL`

Optional hook:

```python
def normalize_result(df):
    return df
```

## Recommended Command

```bash
python -m bench.polars_tpch.bench \
  --ref task/tpch/q09/reference.py \
  --solution task/tpch/q09/solution/query.py \
  --dataset-root /Users/luweizheng/dataset/tpch/SF10 \
  --artifacts-dir task/tpch/q09
```

If the task-local `reference.py` is absent, use the task's `query.py` as `--ref`.

For normal task runs, prefer:

```bash
$ADF_PYTHON scripts/setup_default_bench.py \
  --python $ADF_PYTHON \
  --task-dir task/tpch/q09 \
  --dataset-root $TPCH_DATASET_ROOT
bash task/tpch/q09/scripts/bench.sh baseline
```

`setup_default_bench.py` preserves an existing `task/.../solution/query.py` unless you pass `--reset-solution`.

Recommended shell setup:

```bash
export ADF_PYTHON=$(which python3)
export TPCH_DATASET_ROOT=/path/to/tpch/SF10
```

## Output Format

Each run prints structured lines:

```text
COMPILED: True
CORRECT: True
RUNTIME_MS: 123.4
REF_RUNTIME_MS: 145.6
SPEEDUP: 1.18x
MAX_RSS_MB: 812.0
PROFILE_ROWS: 7
ARTIFACTS_DIR: .
```

Additional artifacts are written to `--artifacts-dir`:

- `_bench_metrics.json`
- `_bench_profile.csv`
- `_bench_plan_unoptimized.txt`
- `_bench_plan_optimized.txt`
- `_bench_ref_plan_optimized.txt`

## Profiling Notes

- `LazyFrame.explain()` captures plan structure before and after optimizer rewrites.
- `LazyFrame.profile()` executes the optimized query once and returns node-level timing data.
- Benchmark timing is measured separately with repeated executions, so profiling overhead does not distort the main runtime metric.
