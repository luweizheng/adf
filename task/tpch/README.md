# TPC-H Tasks

Each query lives in its own task directory:

- `task/tpch/qxx/query.py`: canonical baseline query
- `task/tpch/qxx/reference.py`: frozen correctness reference
- `task/tpch/qxx/solution/query.py`: working optimization candidate
- `task/tpch/qxx/ITERATIONS.md`: per-task optimization log
- `task/tpch/qxx/scripts/bench.sh`: generated benchmark entrypoint
- `task/tpch/qxx/trajectory/`: generated benchmark artifacts per run

Only canonical task files should be committed by default:

- `query.py`
- `reference.py`
- `query.sql`
- `solution/query.py`
- `ITERATIONS.md`

Generated files and directories should stay untracked:

- `scripts/bench.sh`
- `trajectory/`
- `__pycache__/`

Task-specific assets stay under `task/`; repository-root files stay generic.
