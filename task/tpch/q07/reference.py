from datetime import date

import polars as pl

QUERY_NAME = "q07"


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
                "L_SHIPDATE",
                "L_SUPPKEY",
            ],
        )
        .rename({
                "L_DISCOUNT": "l_discount",
                "L_EXTENDEDPRICE": "l_extendedprice",
                "L_ORDERKEY": "l_orderkey",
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
    orders = (
        ctx.scan(
            "orders",
            columns=[
                "O_CUSTKEY",
                "O_ORDERKEY",
            ],
        )
        .rename({
                "O_CUSTKEY": "o_custkey",
                "O_ORDERKEY": "o_orderkey",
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

    var1 = "FRANCE"
    var2 = "GERMANY"
    var3 = date(1995, 1, 1)
    var4 = date(1996, 12, 31)

    n1 = nation.filter(pl.col("n_name") == var1)
    n2 = nation.filter(pl.col("n_name") == var2)

    q1 = (
        customer.join(n1, left_on="c_nationkey", right_on="n_nationkey")
        .join(orders, left_on="c_custkey", right_on="o_custkey")
        .rename({"n_name": "cust_nation"})
        .join(lineitem, left_on="o_orderkey", right_on="l_orderkey")
        .join(supplier, left_on="l_suppkey", right_on="s_suppkey")
        .join(n2, left_on="s_nationkey", right_on="n_nationkey")
        .rename({"n_name": "supp_nation"})
    )

    q2 = (
        customer.join(n2, left_on="c_nationkey", right_on="n_nationkey")
        .join(orders, left_on="c_custkey", right_on="o_custkey")
        .rename({"n_name": "cust_nation"})
        .join(lineitem, left_on="o_orderkey", right_on="l_orderkey")
        .join(supplier, left_on="l_suppkey", right_on="s_suppkey")
        .join(n1, left_on="s_nationkey", right_on="n_nationkey")
        .rename({"n_name": "supp_nation"})
    )

    q_final = (
        pl.concat([q1, q2])
        .filter(pl.col("l_shipdate").is_between(var3, var4))
        .with_columns(
            pl.col("l_shipdate").dt.year().alias("l_year"),
            (pl.col("l_extendedprice") * (1 - pl.col("l_discount"))).alias("volume"),
        )
        .group_by("supp_nation", "cust_nation", "l_year")
        .agg(pl.sum("volume").alias("revenue"))
        .sort(by=["supp_nation", "cust_nation", "l_year"])
    )

    return q_final

