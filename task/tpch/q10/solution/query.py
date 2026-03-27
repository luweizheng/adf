from datetime import date

import polars as pl

QUERY_NAME = "q10"


def build_query(ctx):
    customer = (
        ctx.scan(
            "customer",
            columns=[
                "C_ACCTBAL",
                "C_ADDRESS",
                "C_COMMENT",
                "C_CUSTKEY",
                "C_NAME",
                "C_NATIONKEY",
                "C_PHONE",
            ],
        )
        .rename({
                "C_ACCTBAL": "c_acctbal",
                "C_ADDRESS": "c_address",
                "C_COMMENT": "c_comment",
                "C_CUSTKEY": "c_custkey",
                "C_NAME": "c_name",
                "C_NATIONKEY": "c_nationkey",
                "C_PHONE": "c_phone",
        })
    )
    lineitem = (
        ctx.scan(
            "lineitem",
            columns=[
                "L_DISCOUNT",
                "L_EXTENDEDPRICE",
                "L_ORDERKEY",
                "L_RETURNFLAG",
            ],
        )
        .rename({
                "L_DISCOUNT": "l_discount",
                "L_EXTENDEDPRICE": "l_extendedprice",
                "L_ORDERKEY": "l_orderkey",
                "L_RETURNFLAG": "l_returnflag",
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

    var1 = date(1993, 10, 1)
    var2 = date(1994, 1, 1)

    q_final = (
        customer.join(orders, left_on="c_custkey", right_on="o_custkey")
        .join(lineitem, left_on="o_orderkey", right_on="l_orderkey")
        .join(nation, left_on="c_nationkey", right_on="n_nationkey")
        .filter(pl.col("o_orderdate").is_between(var1, var2, closed="left"))
        .filter(pl.col("l_returnflag") == "R")
        .group_by(
            "c_custkey",
            "c_name",
            "c_acctbal",
            "c_phone",
            "n_name",
            "c_address",
            "c_comment",
        )
        .agg(
            (pl.col("l_extendedprice") * (1 - pl.col("l_discount")))
            .sum()
            .round(2)
            .alias("revenue")
        )
        .select(
            "c_custkey",
            "c_name",
            "revenue",
            "c_acctbal",
            "n_name",
            "c_address",
            "c_phone",
            "c_comment",
        )
        .sort(by="revenue", descending=True)
        .head(20)
    )

    return q_final

