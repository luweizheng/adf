# ADF

Read this file, then optimize the selected task's `solution/query.py` for maximum performance. Benchmark with that task's `bash task/.../scripts/bench.sh`. The optimized query must remain result-identical to the task's reference query.

## Setup

Each task lives under `task/{task_name}/q{query_number}/`.

Task-specific assets should live under that task directory:

- `query.py` - canonical baseline query
- `reference.py` - correctness golden **(optional; defaults to the baseline query)**
- `solution/query.py` - working optimization candidate
- `ITERATIONS.md` - per-task optimization log
- `context/` - reference materials **(optional)**
- `scripts/bench.sh` - generated benchmark entrypoint
- `trajectory/` - generated benchmark artifacts

Repository-level assets remain shared:

- `bench/` - benchmark implementation
- `scripts/setup_default_bench.py` - task benchmark initializer
- `bench-wrapper.sh` - trajectory-aware bench wrapper

Then:

1. **Select task:** Pick a task such as `task/tpch/q16/`.
2. **Analyze task:** Read the selected task directory, task-local `context/` if present, root `HINTS.md`, and `bench/polars_tpch/GUIDE.md`. Confirm the dataset root and query contract are clear; if not, stop and ask the user.
3. **Initialize bench:** Run `$ADF_PYTHON scripts/setup_default_bench.py --python $ADF_PYTHON --task-dir task/tpch/q16 --dataset-root $TPCH_DATASET_ROOT`.
Use `--reset-solution` only if you intentionally want to replace `solution/query.py` with the canonical baseline.
4. **Verify baseline:** Run `bash task/tpch/q16/scripts/bench.sh baseline`. Expected: `CORRECT: True`.
5. **Start optimizing:** Only edit `task/tpch/q16/solution/query.py` unless explicitly changing the baseline.

## Optimization

- Use the selected task's `bash task/tpch/q16/scripts/bench.sh iter-N` to measure performance.
- Use the built-in plans and Polars profile before changing the query - do not optimize blindly.
- Leverage `context/`, `HINTS.md`, prior attempts, and web search when progress stalls.
- Follow stall rules defined in `HINTS.md`.

### Iteration Protocol

Every modification to `task/.../solution/query.py` followed by a benchmark run counts as one iteration - regardless of whether the result is an improvement, regression, or failure. Number iterations sequentially (`iter-1`, `iter-2`, ...).

Do not start the next iteration until all steps below are completed:

1. **Run benchmark** - `bash task/tpch/q16/scripts/bench.sh iter-N`
2. **Update the task-local `ITERATIONS.md`**
3. **Git commit** - `[iter N] Short description of optimization direction`

## Minimal Prompt

Use this exact prompt for a fresh coding-agent session:

```text
Read TASK.md and optimize task/tpch/q16 using the built-in Polars TPC-H benchmark on $TPCH_DATASET_ROOT.
```
