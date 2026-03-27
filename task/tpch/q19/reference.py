import polars as pl

QUERY_NAME = "q19"


def build_query(ctx):
    lineitem = (
        ctx.scan(
            "lineitem",
            columns=[
                "L_DISCOUNT",
                "L_EXTENDEDPRICE",
                "L_PARTKEY",
                "L_QUANTITY",
                "L_SHIPINSTRUCT",
                "L_SHIPMODE",
            ],
        )
        .rename({
                "L_DISCOUNT": "l_discount",
                "L_EXTENDEDPRICE": "l_extendedprice",
                "L_PARTKEY": "l_partkey",
                "L_QUANTITY": "l_quantity",
                "L_SHIPINSTRUCT": "l_shipinstruct",
                "L_SHIPMODE": "l_shipmode",
        })
    )
    part = (
        ctx.scan(
            "part",
            columns=[
                "P_BRAND",
                "P_CONTAINER",
                "P_PARTKEY",
                "P_SIZE",
            ],
        )
        .rename({
                "P_BRAND": "p_brand",
                "P_CONTAINER": "p_container",
                "P_PARTKEY": "p_partkey",
                "P_SIZE": "p_size",
        })
    )

    q_final = (
        part.join(lineitem, left_on="p_partkey", right_on="l_partkey")
        .filter(pl.col("l_shipmode").is_in(["AIR", "AIR REG"]))
        .filter(pl.col("l_shipinstruct") == "DELIVER IN PERSON")
        .filter(
            (
                (pl.col("p_brand") == "Brand#12")
                & pl.col("p_container").is_in(
                    ["SM CASE", "SM BOX", "SM PACK", "SM PKG"]
                )
                & (pl.col("l_quantity").is_between(1, 11))
                & (pl.col("p_size").is_between(1, 5))
            )
            | (
                (pl.col("p_brand") == "Brand#23")
                & pl.col("p_container").is_in(
                    ["MED BAG", "MED BOX", "MED PKG", "MED PACK"]
                )
                & (pl.col("l_quantity").is_between(10, 20))
                & (pl.col("p_size").is_between(1, 10))
            )
            | (
                (pl.col("p_brand") == "Brand#34")
                & pl.col("p_container").is_in(
                    ["LG CASE", "LG BOX", "LG PACK", "LG PKG"]
                )
                & (pl.col("l_quantity").is_between(20, 30))
                & (pl.col("p_size").is_between(1, 15))
            )
        )
        .select(
            (pl.col("l_extendedprice") * (1 - pl.col("l_discount")))
            .sum()
            .round(2)
            .alias("revenue")
        )
    )

    return q_final

