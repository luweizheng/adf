import polars as pl

QUERY_NAME = "q13"


def build_query(ctx):
    customer = (
        ctx.scan(
            "customer",
            columns=[
                "C_CUSTKEY",
            ],
        )
        .rename({
                "C_CUSTKEY": "c_custkey",
        })
    )
    orders = (
        ctx.scan(
            "orders",
            columns=[
                "O_COMMENT",
                "O_CUSTKEY",
                "O_ORDERKEY",
            ],
        )
        .rename({
                "O_COMMENT": "o_comment",
                "O_CUSTKEY": "o_custkey",
                "O_ORDERKEY": "o_orderkey",
        })
    )

    var1 = "special"
    var2 = "requests"

    orders = orders.filter(pl.col("o_comment").str.contains(f"{var1}.*{var2}").not_())
    q_final = (
        customer.join(orders, left_on="c_custkey", right_on="o_custkey", how="left")
        .group_by("c_custkey")
        .agg(pl.col("o_orderkey").count().alias("c_count"))
        .group_by("c_count")
        .len()
        .select(pl.col("c_count"), pl.col("len").alias("custdist"))
        .sort(by=["custdist", "c_count"], descending=[True, True])
    )

    return q_final

