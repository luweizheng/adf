from datetime import date

import polars as pl

QUERY_NAME = "q05"


def build_query(ctx):
    customer = (
        ctx.scan(
            "customer",
            columns=[
                "C_CUSTKEY",
                "C_NATIONKEY",
            ],
        )
        .rename({
                "C_CUSTKEY": "c_custkey",
                "C_NATIONKEY": "c_nationkey",
        })
    )
    lineitem = (
        ctx.scan(
            "lineitem",
            columns=[
                "L_DISCOUNT",
                "L_EXTENDEDPRICE",
                "L_ORDERKEY",
                "L_SUPPKEY",
            ],
        )
        .rename({
                "L_DISCOUNT": "l_discount",
                "L_EXTENDEDPRICE": "l_extendedprice",
                "L_ORDERKEY": "l_orderkey",
                "L_SUPPKEY": "l_suppkey",
        })
    )
    nation = (
        ctx.scan(
            "nation",
            columns=[
                "N_NAME",
                "N_NATIONKEY",
                "N_REGIONKEY",
            ],
        )
        .rename({
                "N_NAME": "n_name",
                "N_NATIONKEY": "n_nationkey",
                "N_REGIONKEY": "n_regionkey",
        })
    )
    orders = (
        ctx.scan(
            "orders",
            columns=[
                "O_CUSTKEY",
                "O_ORDERDATE",
                "O_ORDERKEY",
            ],
        )
        .rename({
                "O_CUSTKEY": "o_custkey",
                "O_ORDERDATE": "o_orderdate",
                "O_ORDERKEY": "o_orderkey",
        })
    )
    region = (
        ctx.scan(
            "region",
            columns=[
                "R_NAME",
                "R_REGIONKEY",
            ],
        )
        .rename({
                "R_NAME": "r_name",
                "R_REGIONKEY": "r_regionkey",
        })
    )
    supplier = (
        ctx.scan(
            "supplier",
            columns=[
                "S_NATIONKEY",
                "S_SUPPKEY",
            ],
        )
        .rename({
                "S_NATIONKEY": "s_nationkey",
                "S_SUPPKEY": "s_suppkey",
        })
    )

    var1 = "ASIA"
    var2 = date(1994, 1, 1)
    var3 = date(1995, 1, 1)

    q_final = (
        region.join(nation, left_on="r_regionkey", right_on="n_regionkey")
        .join(customer, left_on="n_nationkey", right_on="c_nationkey")
        .join(orders, left_on="c_custkey", right_on="o_custkey")
        .join(lineitem, left_on="o_orderkey", right_on="l_orderkey")
        .join(
            supplier,
            left_on=["l_suppkey", "n_nationkey"],
            right_on=["s_suppkey", "s_nationkey"],
        )
        .filter(pl.col("r_name") == var1)
        .filter(pl.col("o_orderdate").is_between(var2, var3, closed="left"))
        .with_columns(
            (pl.col("l_extendedprice") * (1 - pl.col("l_discount"))).alias("revenue")
        )
        .group_by("n_name")
        .agg(pl.col("revenue").sum())
        .sort("revenue", descending=True)
    )

    return q_final

