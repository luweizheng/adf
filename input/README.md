# Input

Place the baseline query module here. For the built-in benchmark, the module should define:

```python
def build_query(ctx):
    ...
```

If you provide `reference.py`, it is used as the correctness golden. Otherwise the original query module in `input/` acts as the reference.

See `example_q06.py` for a minimal Polars TPC-H example.
