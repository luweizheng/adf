import polars as pl

QUERY_NAME = "q17"


def build_query(ctx):
    lineitem = (
        ctx.scan(
            "lineitem",
            columns=[
                "L_EXTENDEDPRICE",
                "L_PARTKEY",
                "L_QUANTITY",
            ],
        )
        .rename({
                "L_EXTENDEDPRICE": "l_extendedprice",
                "L_PARTKEY": "l_partkey",
                "L_QUANTITY": "l_quantity",
        })
    )
    part = (
        ctx.scan(
            "part",
            columns=[
                "P_BRAND",
                "P_CONTAINER",
                "P_PARTKEY",
            ],
        )
        .rename({
                "P_BRAND": "p_brand",
                "P_CONTAINER": "p_container",
                "P_PARTKEY": "p_partkey",
        })
    )

    var1 = "Brand#23"
    var2 = "MED BOX"

    q1 = (
        part.filter(pl.col("p_brand") == var1)
        .filter(pl.col("p_container") == var2)
        .join(lineitem, how="left", left_on="p_partkey", right_on="l_partkey")
    )

    q_final = (
        q1.group_by("p_partkey")
        .agg((0.2 * pl.col("l_quantity").mean()).alias("avg_quantity"))
        .select(pl.col("p_partkey").alias("key"), pl.col("avg_quantity"))
        .join(q1, left_on="key", right_on="p_partkey")
        .filter(pl.col("l_quantity") < pl.col("avg_quantity"))
        .select((pl.col("l_extendedprice").sum() / 7.0).round(2).alias("avg_yearly"))
    )

    return q_final

