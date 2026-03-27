import polars as pl

QUERY_NAME = "q21"


def build_query(ctx):
    lineitem = (
        ctx.scan(
            "lineitem",
            columns=[
                "L_COMMITDATE",
                "L_ORDERKEY",
                "L_RECEIPTDATE",
                "L_SUPPKEY",
            ],
        )
        .rename({
                "L_COMMITDATE": "l_commitdate",
                "L_ORDERKEY": "l_orderkey",
                "L_RECEIPTDATE": "l_receiptdate",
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
                "O_ORDERKEY",
                "O_ORDERSTATUS",
            ],
        )
        .rename({
                "O_ORDERKEY": "o_orderkey",
                "O_ORDERSTATUS": "o_orderstatus",
        })
    )
    supplier = (
        ctx.scan(
            "supplier",
            columns=[
                "S_NAME",
                "S_NATIONKEY",
                "S_SUPPKEY",
            ],
        )
        .rename({
                "S_NAME": "s_name",
                "S_NATIONKEY": "s_nationkey",
                "S_SUPPKEY": "s_suppkey",
        })
    )

    var1 = "SAUDI ARABIA"

    q1 = (
        lineitem.group_by("l_orderkey")
        .agg(pl.col("l_suppkey").len().alias("n_supp_by_order"))
        .filter(pl.col("n_supp_by_order") > 1)
        .join(
            lineitem.filter(pl.col("l_receiptdate") > pl.col("l_commitdate")),
            on="l_orderkey",
        )
    )

    q_final = (
        q1.group_by("l_orderkey")
        .agg(pl.col("l_suppkey").len().alias("n_supp_by_order"))
        .join(q1, on="l_orderkey")
        .join(supplier, left_on="l_suppkey", right_on="s_suppkey")
        .join(nation, left_on="s_nationkey", right_on="n_nationkey")
        .join(orders, left_on="l_orderkey", right_on="o_orderkey")
        .filter(pl.col("n_supp_by_order") == 1)
        .filter(pl.col("n_name") == var1)
        .filter(pl.col("o_orderstatus") == "F")
        .group_by("s_name")
        .len()
        .select(pl.col("s_name"), pl.col("len").alias("numwait"))
        .sort(by=["numwait", "s_name"], descending=[True, False])
        .head(100)
    )

    return q_final

