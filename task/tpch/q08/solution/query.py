from datetime import date

import polars as pl

QUERY_NAME = "q08"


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
                "L_PARTKEY",
                "L_SUPPKEY",
            ],
        )
        .rename({
                "L_DISCOUNT": "l_discount",
                "L_EXTENDEDPRICE": "l_extendedprice",
                "L_ORDERKEY": "l_orderkey",
                "L_PARTKEY": "l_partkey",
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

    var1 = "BRAZIL"
    var2 = "AMERICA"
    var3 = "ECONOMY ANODIZED STEEL"
    var4 = date(1995, 1, 1)
    var5 = date(1996, 12, 31)

    n1 = nation.select("n_nationkey", "n_regionkey")
    n2 = nation.select("n_nationkey", "n_name")

    q_final = (
        part.join(lineitem, left_on="p_partkey", right_on="l_partkey")
        .join(supplier, left_on="l_suppkey", right_on="s_suppkey")
        .join(orders, left_on="l_orderkey", right_on="o_orderkey")
        .join(customer, left_on="o_custkey", right_on="c_custkey")
        .join(n1, left_on="c_nationkey", right_on="n_nationkey")
        .join(region, left_on="n_regionkey", right_on="r_regionkey")
        .filter(pl.col("r_name") == var2)
        .join(n2, left_on="s_nationkey", right_on="n_nationkey")
        .filter(pl.col("o_orderdate").is_between(var4, var5))
        .filter(pl.col("p_type") == var3)
        .with_columns(
            pl.col("o_orderdate").dt.year().alias("o_year"),
            (pl.col("l_extendedprice") * (1 - pl.col("l_discount"))).alias("volume"),
        )
        .group_by("o_year")
        .agg(
            (
                pl.when(pl.col("n_name") == var1)
                .then(pl.col("volume"))
                .otherwise(0)
                .sum()
                / pl.col("volume").sum()
            ).alias("mkt_share")
        )
        .sort("o_year")
    )

    return q_final

