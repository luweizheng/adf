from datetime import date

import polars as pl

QUERY_NAME = "q04"


def build_query(ctx):
    lineitem = (
        ctx.scan(
            "lineitem",
            columns=[
                "L_COMMITDATE",
                "L_ORDERKEY",
                "L_RECEIPTDATE",
            ],
        )
        .rename({
                "L_COMMITDATE": "l_commitdate",
                "L_ORDERKEY": "l_orderkey",
                "L_RECEIPTDATE": "l_receiptdate",
        })
    )
    orders = (
        ctx.scan(
            "orders",
            columns=[
                "O_ORDERDATE",
                "O_ORDERKEY",
                "O_ORDERPRIORITY",
            ],
        )
        .rename({
                "O_ORDERDATE": "o_orderdate",
                "O_ORDERKEY": "o_orderkey",
                "O_ORDERPRIORITY": "o_orderpriority",
        })
    )

    var1 = date(1993, 7, 1)
    var2 = date(1993, 10, 1)

    q_final = (
        # SQL exists translates to semi join in Polars API
        orders.join(
            (lineitem.filter(pl.col("l_commitdate") < pl.col("l_receiptdate"))),
            left_on="o_orderkey",
            right_on="l_orderkey",
            how="semi",
        )
        .filter(pl.col("o_orderdate").is_between(var1, var2, closed="left"))
        .group_by("o_orderpriority")
        .agg(pl.len().alias("order_count"))
        .sort("o_orderpriority")
    )

    return q_final

