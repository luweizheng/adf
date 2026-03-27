import polars as pl

QUERY_NAME = "q16"


def build_query(ctx):
    part = (
        ctx.scan(
            "part",
            columns=[
                "P_BRAND",
                "P_PARTKEY",
                "P_SIZE",
                "P_TYPE",
            ],
        )
        .rename({
                "P_BRAND": "p_brand",
                "P_PARTKEY": "p_partkey",
                "P_SIZE": "p_size",
                "P_TYPE": "p_type",
        })
    )
    partsupp = (
        ctx.scan(
            "partsupp",
            columns=[
                "PS_PARTKEY",
                "PS_SUPPKEY",
            ],
        )
        .rename({
                "PS_PARTKEY": "ps_partkey",
                "PS_SUPPKEY": "ps_suppkey",
        })
    )
    supplier = (
        ctx.scan(
            "supplier",
            columns=[
                "S_COMMENT",
                "S_SUPPKEY",
            ],
        )
        .rename({
                "S_COMMENT": "s_comment",
                "S_SUPPKEY": "s_suppkey",
        })
    )

    var1 = "Brand#45"

    supplier = supplier.filter(
        pl.col("s_comment").str.contains(".*Customer.*Complaints.*")
    ).select(pl.col("s_suppkey"), pl.col("s_suppkey").alias("ps_suppkey"))

    q_final = (
        part.join(partsupp, left_on="p_partkey", right_on="ps_partkey")
        .filter(pl.col("p_brand") != var1)
        .filter(pl.col("p_type").str.contains("MEDIUM POLISHED*").not_())
        .filter(pl.col("p_size").is_in([49, 14, 23, 45, 19, 3, 36, 9]))
        .join(supplier, left_on="ps_suppkey", right_on="s_suppkey", how="left")
        .filter(pl.col("ps_suppkey_right").is_null())
        .group_by("p_brand", "p_type", "p_size")
        .agg(pl.col("ps_suppkey").n_unique().alias("supplier_cnt"))
        .sort(
            by=["supplier_cnt", "p_brand", "p_type", "p_size"],
            descending=[True, False, False, False],
        )
    )

    return q_final

