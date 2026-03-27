from datetime import date

import polars as pl

QUERY_NAME = "q20"


def build_query(ctx):
    lineitem = (
        ctx.scan(
            "lineitem",
            columns=[
                "L_PARTKEY",
                "L_QUANTITY",
                "L_SHIPDATE",
                "L_SUPPKEY",
            ],
        )
        .rename({
                "L_PARTKEY": "l_partkey",
                "L_QUANTITY": "l_quantity",
                "L_SHIPDATE": "l_shipdate",
                "L_SUPPKEY": "l_suppkey",
        })
    )
    nation = (
        ctx.scan(
            "nation",
            columns=[
                "N_NAME",
                "N_NATIONKEY",
            ],
        )
        .rename({
                "N_NAME": "n_name",
                "N_NATIONKEY": "n_nationkey",
        })
    )
    part = (
        ctx.scan(
            "part",
            columns=[
                "P_NAME",
                "P_PARTKEY",
            ],
        )
        .rename({
                "P_NAME": "p_name",
                "P_PARTKEY": "p_partkey",
        })
    )
    partsupp = (
        ctx.scan(
            "partsupp",
            columns=[
                "PS_AVAILQTY",
                "PS_PARTKEY",
                "PS_SUPPKEY",
            ],
        )
        .rename({
                "PS_AVAILQTY": "ps_availqty",
                "PS_PARTKEY": "ps_partkey",
                "PS_SUPPKEY": "ps_suppkey",
        })
    )
    supplier = (
        ctx.scan(
            "supplier",
            columns=[
                "S_ADDRESS",
                "S_NAME",
                "S_NATIONKEY",
                "S_SUPPKEY",
            ],
        )
        .rename({
                "S_ADDRESS": "s_address",
                "S_NAME": "s_name",
                "S_NATIONKEY": "s_nationkey",
                "S_SUPPKEY": "s_suppkey",
        })
    )

    var1 = date(1994, 1, 1)
    var2 = date(1995, 1, 1)
    var3 = "CANADA"
    var4 = "forest"

    q1 = (
        lineitem.filter(pl.col("l_shipdate").is_between(var1, var2, closed="left"))
        .group_by("l_partkey", "l_suppkey")
        .agg((pl.col("l_quantity").sum() * 0.5).alias("sum_quantity"))
    )
    q2 = nation.filter(pl.col("n_name") == var3)
    q3 = supplier.join(q2, left_on="s_nationkey", right_on="n_nationkey")

    q_final = (
        part.filter(pl.col("p_name").str.starts_with(var4))
        .select(pl.col("p_partkey").unique())
        .join(partsupp, left_on="p_partkey", right_on="ps_partkey")
        .join(
            q1,
            left_on=["ps_suppkey", "p_partkey"],
            right_on=["l_suppkey", "l_partkey"],
        )
        .filter(pl.col("ps_availqty") > pl.col("sum_quantity"))
        .join(q3, left_on="ps_suppkey", right_on="s_suppkey")
        .select("s_name", "s_address")
        .sort("s_name")
    )

    return q_final

