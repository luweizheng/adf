from datetime import date

import polars as pl

QUERY_NAME = "q15"


def build_query(ctx):
    lineitem = (
        ctx.scan(
            "lineitem",
            columns=[
                "L_DISCOUNT",
                "L_EXTENDEDPRICE",
                "L_SHIPDATE",
                "L_SUPPKEY",
            ],
        )
        .rename({
                "L_DISCOUNT": "l_discount",
                "L_EXTENDEDPRICE": "l_extendedprice",
                "L_SHIPDATE": "l_shipdate",
                "L_SUPPKEY": "l_suppkey",
        })
    )
    supplier = (
        ctx.scan(
            "supplier",
            columns=[
                "S_ADDRESS",
                "S_NAME",
                "S_PHONE",
                "S_SUPPKEY",
            ],
        )
        .rename({
                "S_ADDRESS": "s_address",
                "S_NAME": "s_name",
                "S_PHONE": "s_phone",
                "S_SUPPKEY": "s_suppkey",
        })
    )

    var1 = date(1996, 1, 1)
    var2 = date(1996, 4, 1)

    revenue = (
        lineitem.filter(pl.col("l_shipdate").is_between(var1, var2, closed="left"))
        .group_by("l_suppkey")
        .agg(
            (pl.col("l_extendedprice") * (1 - pl.col("l_discount")))
            .sum()
            .alias("total_revenue")
        )
        .select(pl.col("l_suppkey").alias("supplier_no"), pl.col("total_revenue"))
    )

    q_final = (
        supplier.join(revenue, left_on="s_suppkey", right_on="supplier_no")
        .filter(pl.col("total_revenue") == pl.col("total_revenue").max())
        .with_columns(pl.col("total_revenue").round(2))
        .select("s_suppkey", "s_name", "s_address", "s_phone", "total_revenue")
        .sort("s_suppkey")
    )

    return q_final

