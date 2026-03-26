import polars as pl

QUERY_NAME = "q06"
SORT_BY = ["revenue"]


def build_query(ctx):
    lineitem = ctx.scan(
        "lineitem",
        columns=[
            "L_SHIPDATE",
            "L_DISCOUNT",
            "L_QUANTITY",
            "L_EXTENDEDPRICE",
        ],
    )

    return (
        lineitem
        .filter(pl.col("L_SHIPDATE") >= pl.date(1994, 1, 1))
        .filter(pl.col("L_SHIPDATE") < pl.date(1995, 1, 1))
        .filter(pl.col("L_DISCOUNT") >= 0.05)
        .filter(pl.col("L_DISCOUNT") <= 0.07)
        .filter(pl.col("L_QUANTITY") < 24)
        .select((pl.col("L_EXTENDEDPRICE") * pl.col("L_DISCOUNT")).sum().alias("revenue"))
    )
