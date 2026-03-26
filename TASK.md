# ADF

Optimize the dataframe query in `solution/` for maximum performance, measured by `bash scripts/bench.sh`. The optimized query must produce results identical to the golden reference.

## Setup

Ensure the user has populated:

- `input/` - query files and optionally a reference implementation
- `context/` - reference materials **(optional)**
- `bench/` - benchmark script and its dependencies **(optional - if empty, uses the built-in Polars TPC-H evaluator)**

Then:

1. **Analyze inputs:** Read `input/`, `context/`, `bench/`, and `HINTS.md`. Detect bench mode - if `bench/` contains files besides `polars_tpch/`, use the user-provided benchmark; otherwise use default bench mode (see `bench/polars_tpch/GUIDE.md`). Confirm the dataset root and query contract are clear; if not, stop and ask the user.
2. **Create branch:** Create and switch to a new branch (for example `opt/q06-polars`).
3. **Initialize solution:** Create `solution/` and `scripts/`. Copy the query files from `input/` to `solution/`.
4. **Generate bench.sh:** Build the bench command with adjusted paths, pipe through `2>&1 | tee _bench_output.txt`, and replace `{{BENCH_COMMAND}}` in `bench-wrapper.sh` to produce `scripts/bench.sh`. You can use `python3 scripts/setup_default_bench.py ...` for the built-in evaluator.
5. **Verify environment:** Run `bash scripts/bench.sh baseline`. Expected: `CORRECT: True`. If it fails, diagnose and fix before proceeding. Then `git add -A && git commit -m "[baseline] Initialize solution and benchmark"`.

## Optimization

- Use `bash scripts/bench.sh iter-N` to measure performance.
- Use the built-in plans and Polars profile before changing the query - do not optimize blindly.
- Leverage `context/`, `HINTS.md`, prior attempts, and web search when progress stalls.
- Follow stall rules defined in `HINTS.md`.

### Iteration Protocol

Every modification to `solution/` followed by a benchmark run counts as one iteration - regardless of whether the result is an improvement, regression, or failure. Number iterations sequentially (`iter-1`, `iter-2`, ...).

Do not start the next iteration until all steps below are completed:

1. **Run benchmark** - `bash scripts/bench.sh iter-N`
2. **Update `ITERATIONS.md`**
3. **Git commit** - `[iter N] Short description of optimization direction`
