import polars as pl

QUERY_NAME = "q06"
SORT_BY = ["revenue"]


def build_query(ctx):
    lineitem = ctx.scan(
        "lineitem",
        columns=[
            "l_shipdate",
            "l_discount",
            "l_quantity",
            "l_extendedprice",
        ],
    )

    return (
        lineitem
        .filter(pl.col("l_shipdate") >= pl.date(1994, 1, 1))
        .filter(pl.col("l_shipdate") < pl.date(1995, 1, 1))
        .filter(pl.col("l_discount") >= 0.05)
        .filter(pl.col("l_discount") <= 0.07)
        .filter(pl.col("l_quantity") < 24)
        .select((pl.col("l_extendedprice") * pl.col("l_discount")).sum().alias("revenue"))
    )
