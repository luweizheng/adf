import polars as pl

QUERY_NAME = "q11"


def build_query(ctx):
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
    partsupp = (
        ctx.scan(
            "partsupp",
            columns=[
                "PS_AVAILQTY",
                "PS_PARTKEY",
                "PS_SUPPKEY",
                "PS_SUPPLYCOST",
            ],
        )
        .rename({
                "PS_AVAILQTY": "ps_availqty",
                "PS_PARTKEY": "ps_partkey",
                "PS_SUPPKEY": "ps_suppkey",
                "PS_SUPPLYCOST": "ps_supplycost",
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

    var1 = "GERMANY"
    var2 = 0.0001

    q1 = (
        partsupp.join(supplier, left_on="ps_suppkey", right_on="s_suppkey")
        .join(nation, left_on="s_nationkey", right_on="n_nationkey")
        .filter(pl.col("n_name") == var1)
    )
    q2 = q1.select(
        (pl.col("ps_supplycost") * pl.col("ps_availqty")).sum().round(2).alias("tmp")
        * var2
    )

    q_final = (
        q1.group_by("ps_partkey")
        .agg(
            (pl.col("ps_supplycost") * pl.col("ps_availqty"))
            .sum()
            .round(2)
            .alias("value")
        )
        .join(q2, how="cross")
        .filter(pl.col("value") > pl.col("tmp"))
        .select("ps_partkey", "value")
        .sort("value", descending=True)
    )

    return q_final

