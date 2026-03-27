from datetime import date

import polars as pl

QUERY_NAME = "q03"


def build_query(ctx):
    customer = (
        ctx.scan(
            "customer",
            columns=[
                "C_CUSTKEY",
                "C_MKTSEGMENT",
            ],
        )
        .rename({
                "C_CUSTKEY": "c_custkey",
                "C_MKTSEGMENT": "c_mktsegment",
        })
    )
    lineitem = (
        ctx.scan(
            "lineitem",
            columns=[
                "L_DISCOUNT",
                "L_EXTENDEDPRICE",
                "L_ORDERKEY",
                "L_SHIPDATE",
            ],
        )
        .rename({
                "L_DISCOUNT": "l_discount",
                "L_EXTENDEDPRICE": "l_extendedprice",
                "L_ORDERKEY": "l_orderkey",
                "L_SHIPDATE": "l_shipdate",
        })
    )
    orders = (
        ctx.scan(
            "orders",
            columns=[
                "O_CUSTKEY",
                "O_ORDERDATE",
                "O_ORDERKEY",
                "O_SHIPPRIORITY",
            ],
        )
        .rename({
                "O_CUSTKEY": "o_custkey",
                "O_ORDERDATE": "o_orderdate",
                "O_ORDERKEY": "o_orderkey",
                "O_SHIPPRIORITY": "o_shippriority",
        })
    )

    var1 = "BUILDING"
    var2 = date(1995, 3, 15)

    q_final = (
        customer.filter(pl.col("c_mktsegment") == var1)
        .join(orders, left_on="c_custkey", right_on="o_custkey")
        .join(lineitem, left_on="o_orderkey", right_on="l_orderkey")
        .filter(pl.col("o_orderdate") < var2)
        .filter(pl.col("l_shipdate") > var2)
        .with_columns(
            (pl.col("l_extendedprice") * (1 - pl.col("l_discount"))).alias("revenue")
        )
        .group_by("o_orderkey", "o_orderdate", "o_shippriority")
        .agg(pl.sum("revenue"))
        .select(
            pl.col("o_orderkey").alias("l_orderkey"),
            "revenue",
            "o_orderdate",
            "o_shippriority",
        )
        .sort(by=["revenue", "o_orderdate"], descending=[True, False])
        .head(10)
    )

    return q_final

