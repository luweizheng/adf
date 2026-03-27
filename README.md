# ADF: Auto DataFrame

Agentic dataframe optimization for analytical workloads. ADF mirrors AKO's optimization loop, but targets dataframe queries instead of GPU kernels. The default built-in benchmark uses Polars LazyFrame over TPC-H parquet data.

## What You Provide

- **Task** (required) - A task directory such as `task/tpch/q09/` containing a baseline query.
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
├── task/
│   └── tpch/
│       └── q09/
│           ├── query.py
│           ├── reference.py
│           ├── query.sql
│           ├── ITERATIONS.md
│           ├── solution/
│           │   └── query.py
│           ├── scripts/         # generated on demand
│           │   └── bench.sh
│           └── trajectory/      # generated on demand
├── bench/                       # Custom benchmark, or built-in polars_tpch/
├── HINTS.md
├── TASK.md
├── ITERATIONS.md                # Root template copied into new task directories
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

1. Pick a task under `task/tpch/`.
2. Initialize the task-local benchmark.
3. Run the task baseline once.
4. Start a fresh coding-agent session in a clean worktree.
5. Ask it to read `TASK.md` and optimize that task.

Example:

```bash
cd adf
python3 scripts/setup_default_bench.py \
  --task-dir task/tpch/q06 \
  --dataset-root /Users/luweizheng/dataset/tpch/SF10
bash task/tpch/q06/scripts/bench.sh baseline
```

Recommended first comparison tasks after `q09`: `q16`, `q19`, `q21`, `q18`, `q08`.

Minimal agent prompt:

```text
Read TASK.md and optimize task/tpch/q16 using the built-in Polars TPC-H benchmark on /Users/luweizheng/dataset/tpch/SF10.
```

## Notes

- ADF is designed around **trajectory-first** optimization. Every iteration should save the query source, benchmark output, plans, and profiler artifacts.
- For TPC-H style workloads, prefer `polars.LazyFrame`; it exposes plan rewrites and node-level profiling directly.
