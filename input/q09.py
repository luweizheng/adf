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
    orders = ctx.scan(
        "orders",
        columns=[
            "O_ORDERKEY",
            "O_ORDERDATE",
        ],
    )
    nation = ctx.scan(
        "nation",
        columns=[
            "N_NATIONKEY",
            "N_NAME",
        ],
    )
    supplier = ctx.scan(
        "supplier",
        columns=[
            "S_SUPPKEY",
            "S_NATIONKEY",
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

    profit_expr = (
        pl.col("L_EXTENDEDPRICE") * (1.0 - pl.col("L_DISCOUNT"))
        - pl.col("PS_SUPPLYCOST") * pl.col("L_QUANTITY")
    )

    return (
        lineitem
        .join(partsupp, left_on=["L_PARTKEY", "L_SUPPKEY"], right_on=["PS_PARTKEY", "PS_SUPPKEY"], how="inner")
        .join(part.filter(pl.col("P_NAME").str.contains("green")), left_on="L_PARTKEY", right_on="P_PARTKEY", how="inner")
        .join(supplier, left_on="L_SUPPKEY", right_on="S_SUPPKEY", how="inner")
        .join(nation, left_on="S_NATIONKEY", right_on="N_NATIONKEY", how="inner")
        .join(orders, left_on="L_ORDERKEY", right_on="O_ORDERKEY", how="inner")
        .with_columns(
            pl.col("O_ORDERDATE").dt.year().alias("o_year"),
            profit_expr.alias("amount"),
        )
        .group_by(["N_NAME", "o_year"])
        .agg(pl.col("amount").sum().alias("sum_profit"))
        .rename({"N_NAME": "nation"})
        .sort(["nation", "o_year"])
    )
