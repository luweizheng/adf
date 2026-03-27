import polars as pl

QUERY_NAME = "q09"
SORT_BY = ["nation", "o_year"]


def build_query(ctx):
    lineitem = ctx.scan(
        "lineitem",
        columns=[
            "L_ORDERKEY",
            "L_PARTKEY",
            "L_SUPPKEY",
            "L_EXTENDEDPRICE",
            "L_DISCOUNT",
            "L_QUANTITY",
        ],
    )
    nation = ctx.scan(
        "nation",
        columns=[
            "N_NATIONKEY",
            "N_NAME",
        ],
    )
    orders = ctx.scan(
        "orders",
        columns=[
            "O_ORDERKEY",
            "O_ORDERDATE",
        ],
    )
    part = ctx.scan(
        "part",
        columns=[
            "P_PARTKEY",
            "P_NAME",
        ],
    )
    partsupp = ctx.scan(
        "partsupp",
        columns=[
            "PS_PARTKEY",
            "PS_SUPPKEY",
            "PS_SUPPLYCOST",
        ],
    )
    supplier = ctx.scan(
        "supplier",
        columns=[
            "S_SUPPKEY",
            "S_NATIONKEY",
        ],
    )

    return (
        part
        .join(partsupp, left_on="P_PARTKEY", right_on="PS_PARTKEY")
        .join(supplier, left_on="PS_SUPPKEY", right_on="S_SUPPKEY")
        .join(
            lineitem,
            left_on=["P_PARTKEY", "PS_SUPPKEY"],
            right_on=["L_PARTKEY", "L_SUPPKEY"],
        )
        .join(orders, left_on="L_ORDERKEY", right_on="O_ORDERKEY")
        .join(nation, left_on="S_NATIONKEY", right_on="N_NATIONKEY")
        .filter(pl.col("P_NAME").str.contains("green"))
        .select(
            pl.col("N_NAME").alias("nation"),
            pl.col("O_ORDERDATE").dt.year().alias("o_year"),
            (
                pl.col("L_EXTENDEDPRICE") * (1 - pl.col("L_DISCOUNT"))
                - pl.col("PS_SUPPLYCOST") * pl.col("L_QUANTITY")
            ).alias("amount"),
        )
        .group_by("nation", "o_year")
        .agg(pl.sum("amount").round(2).alias("sum_profit"))
        .sort(by=["nation", "o_year"], descending=[False, True])
    )
