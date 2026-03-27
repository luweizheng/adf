# Hints

- Before Iter 1, inspect both the unoptimized and optimized Polars plans.
- Before Iter 1, run the built-in Polars profile on the baseline query to identify the hottest execution nodes.
- If 3 consecutive iterations show no improvement, review the current task's `ITERATIONS.md`, inspect plan diffs, and search for alternative rewrite strategies before continuing.

<!-- Add directives below, for example:
- Query rewrite constraints or focus areas
- Strategies to try or avoid
- Agent behavior controls
- Dependency policies (for example: "Do not install any packages")
-->
