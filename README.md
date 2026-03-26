# ADF: Auto DataFrame

Agentic dataframe optimization for analytical workloads. ADF mirrors AKO's optimization loop, but targets dataframe queries instead of GPU kernels. The default built-in benchmark uses Polars LazyFrame over TPC-H parquet data.

## What You Provide

- **Query** (required) - A Python module that builds a dataframe query.
- **Reference implementation** (optional) - The correctness golden. If absent, the original query is used.
- **Benchmark script** (optional) - Your own benchmark harness. If `bench/` is empty except for `polars_tpch/`, ADF uses the built-in Polars TPC-H evaluator.
- **Context** (optional) - Query notes, expected bottlenecks, schema notes, or related papers.
- **Hints** (optional) - Optimization constraints, iteration limits, and stall-handling rules.

## Default Query Contract

For the built-in Polars TPC-H evaluator, the query module must export:

```python
def build_query(ctx):
    ...
```

- `ctx` is a `TPCHContext` from `bench/polars_tpch/runtime.py`.
- Return either a `polars.LazyFrame` or `polars.DataFrame`.

Optional module-level attributes:

- `QUERY_NAME = "q06"`
- `SORT_BY = ["revenue"]`
- `ATOL = 1e-6`
- `RTOL = 1e-6`

Optional hook:

```python
def normalize_result(df):
    return df
```

## Directory Layout

```text
adf/
├── input/                       # Query and optional reference implementation
├── bench/                       # Custom benchmark, or built-in polars_tpch/
├── context/                     # Optional background material
├── HINTS.md
├── ITERATIONS.md
├── TASK.md
└── bench-wrapper.sh
```

## Built-in Benchmark

The built-in evaluator is under `bench/polars_tpch/`. It:

- loads TPC-H parquet tables from a dataset root
- compares the optimized query against a reference query
- records optimized and unoptimized plans
- profiles the optimized Polars plan with `LazyFrame.profile()`
- measures repeated execution time
- emits structured benchmark output

## Recommended Workflow

1. Put the baseline query in `input/`.
2. Run the setup helper to create `solution/` and `scripts/bench.sh`.
3. Start the coding agent in `adf/`.
4. Ask it to follow `TASK.md`.
5. Point it at your TPC-H parquet root, for example `/Users/luweizheng/dataset/tpch/SF10`.

Example:

```bash
cd adf
python3 scripts/setup_default_bench.py \
  --query input/example_q06.py \
  --dataset-root /Users/luweizheng/dataset/tpch/SF10
bash scripts/bench.sh baseline
```

If `Q6` is too scan-heavy and too easy, switch to `input/q09.py`. It is much better for iterative optimization because it stresses multi-way joins, expression evaluation, grouping, and sorting.

## Notes

- ADF is designed around **trajectory-first** optimization. Every iteration should save the query source, benchmark output, plans, and profiler artifacts.
- For TPC-H style workloads, prefer `polars.LazyFrame`; it exposes plan rewrites and node-level profiling directly.
