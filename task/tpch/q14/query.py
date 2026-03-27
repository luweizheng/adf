from datetime import date

import polars as pl

QUERY_NAME = "q14"


def build_query(ctx):
    lineitem = (
        ctx.scan(
            "lineitem",
            columns=[
                "L_DISCOUNT",
                "L_EXTENDEDPRICE",
                "L_PARTKEY",
                "L_SHIPDATE",
            ],
        )
        .rename({
                "L_DISCOUNT": "l_discount",
                "L_EXTENDEDPRICE": "l_extendedprice",
                "L_PARTKEY": "l_partkey",
                "L_SHIPDATE": "l_shipdate",
        })
    )
    part = (
        ctx.scan(
            "part",
            columns=[
                "P_PARTKEY",
                "P_TYPE",
            ],
        )
        .rename({
                "P_PARTKEY": "p_partkey",
                "P_TYPE": "p_type",
        })
    )

    var1 = date(1995, 9, 1)
    var2 = date(1995, 10, 1)

    q_final = (
        lineitem.join(part, left_on="l_partkey", right_on="p_partkey")
        .filter(pl.col("l_shipdate").is_between(var1, var2, closed="left"))
        .select(
            (
                100.00
                * pl.when(pl.col("p_type").str.contains("PROMO*"))
                .then(pl.col("l_extendedprice") * (1 - pl.col("l_discount")))
                .otherwise(0)
                .sum()
                / (pl.col("l_extendedprice") * (1 - pl.col("l_discount"))).sum()
            )
            .round(2)
            .alias("promo_revenue")
        )
    )

    return q_final

