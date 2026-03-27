import polars as pl

QUERY_NAME = "q02"


def build_query(ctx):
    nation = (
        ctx.scan(
            "nation",
            columns=[
                "N_NAME",
                "N_NATIONKEY",
                "N_REGIONKEY",
            ],
        )
        .rename({
                "N_NAME": "n_name",
                "N_NATIONKEY": "n_nationkey",
                "N_REGIONKEY": "n_regionkey",
        })
    )
    part = (
        ctx.scan(
            "part",
            columns=[
                "P_MFGR",
                "P_PARTKEY",
                "P_SIZE",
                "P_TYPE",
            ],
        )
        .rename({
                "P_MFGR": "p_mfgr",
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
                "PS_SUPPLYCOST",
            ],
        )
        .rename({
                "PS_PARTKEY": "ps_partkey",
                "PS_SUPPKEY": "ps_suppkey",
                "PS_SUPPLYCOST": "ps_supplycost",
        })
    )
    region = (
        ctx.scan(
            "region",
            columns=[
                "R_NAME",
                "R_REGIONKEY",
            ],
        )
        .rename({
                "R_NAME": "r_name",
                "R_REGIONKEY": "r_regionkey",
        })
    )
    supplier = (
        ctx.scan(
            "supplier",
            columns=[
                "S_ACCTBAL",
                "S_ADDRESS",
                "S_COMMENT",
                "S_NAME",
                "S_NATIONKEY",
                "S_PHONE",
                "S_SUPPKEY",
            ],
        )
        .rename({
                "S_ACCTBAL": "s_acctbal",
                "S_ADDRESS": "s_address",
                "S_COMMENT": "s_comment",
                "S_NAME": "s_name",
                "S_NATIONKEY": "s_nationkey",
                "S_PHONE": "s_phone",
                "S_SUPPKEY": "s_suppkey",
        })
    )

    var1 = 15
    var2 = "BRASS"
    var3 = "EUROPE"

    q1 = (
        part.join(partsupp, left_on="p_partkey", right_on="ps_partkey")
        .join(supplier, left_on="ps_suppkey", right_on="s_suppkey")
        .join(nation, left_on="s_nationkey", right_on="n_nationkey")
        .join(region, left_on="n_regionkey", right_on="r_regionkey")
        .filter(pl.col("p_size") == var1)
        .filter(pl.col("p_type").str.ends_with(var2))
        .filter(pl.col("r_name") == var3)
    )

    q_final = (
        q1.group_by("p_partkey")
        .agg(pl.min("ps_supplycost"))
        .join(q1, on=["p_partkey", "ps_supplycost"])
        .select(
            "s_acctbal",
            "s_name",
            "n_name",
            "p_partkey",
            "p_mfgr",
            "s_address",
            "s_phone",
            "s_comment",
        )
        .sort(
            by=["s_acctbal", "n_name", "s_name", "p_partkey"],
            descending=[True, False, False, False],
        )
        .head(100)
    )

    return q_final

