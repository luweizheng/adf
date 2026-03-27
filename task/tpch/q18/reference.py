import polars as pl

QUERY_NAME = "q18"


def build_query(ctx):
    customer = (
        ctx.scan(
            "customer",
            columns=[
                "C_CUSTKEY",
                "C_NAME",
            ],
        )
        .rename({
                "C_CUSTKEY": "c_custkey",
                "C_NAME": "c_name",
        })
    )
    lineitem = (
        ctx.scan(
            "lineitem",
            columns=[
                "L_ORDERKEY",
                "L_QUANTITY",
            ],
        )
        .rename({
                "L_ORDERKEY": "l_orderkey",
                "L_QUANTITY": "l_quantity",
        })
    )
    orders = (
        ctx.scan(
            "orders",
            columns=[
                "O_CUSTKEY",
                "O_ORDERDATE",
                "O_ORDERKEY",
                "O_TOTALPRICE",
            ],
        )
        .rename({
                "O_CUSTKEY": "o_custkey",
                "O_ORDERDATE": "o_orderdate",
                "O_ORDERKEY": "o_orderkey",
                "O_TOTALPRICE": "o_totalprice",
        })
    )

    var1 = 300

    q1 = (
        lineitem.group_by("l_orderkey")
        .agg(pl.col("l_quantity").sum().alias("sum_quantity"))
        .filter(pl.col("sum_quantity") > var1)
    )

    q_final = (
        orders.join(q1, left_on="o_orderkey", right_on="l_orderkey", how="semi")
        .join(lineitem, left_on="o_orderkey", right_on="l_orderkey")
        .join(customer, left_on="o_custkey", right_on="c_custkey")
        .group_by("c_name", "o_custkey", "o_orderkey", "o_orderdate", "o_totalprice")
        .agg(pl.col("l_quantity").sum().alias("sum_quantity"))
        .select(
            pl.col("c_name"),
            pl.col("o_custkey").alias("c_custkey"),
            pl.col("o_orderkey"),
            pl.col("o_orderdate"),
            pl.col("o_totalprice"),
            pl.col("sum_quantity"),
        )
        .sort(by=["o_totalprice", "o_orderdate"], descending=[True, False])
        .head(100)
    )

    return q_final

