from __future__ import annotations

import pandas as pd
from sqlalchemy import create_engine, text

from .config import POSTGRES_URL, DATA_PATH, TABLE_NAME, STAGING_SCHEMA, MART_SCHEMA,\
    MART_TABLES_TO_KEEP, MART_COLUMNS_TO_EXCLUDE, MART_COLUMNS_TO_ENCODE, \
    MART_COLUMNS_AGG, MART_COLUMNS_KEEP, MART_TOPK, MART_DELTA, MART_WEIGHTS
from .mart_analytics_computation import MartComputations


def main() -> None:
    engine = create_engine(POSTGRES_URL)

    with engine.begin() as conn:
        conn.execute(text(f"CREATE SCHEMA IF NOT EXISTS {MART_SCHEMA};"))

        for table_name in MART_TABLES_TO_KEEP:
            df = pd.read_sql_table(
                table_name=table_name,
                con=conn,
                schema=STAGING_SCHEMA
            )
            df.to_sql(
                name=table_name,
                con=engine,
                schema=MART_SCHEMA,
                if_exists="replace",
                index=False,
                method="multi",
                chunksize=10_000,
            )

        df = pd.read_sql_table(
            table_name=TABLE_NAME,
            con=conn,
            schema=STAGING_SCHEMA
        )

    print(df.head())
    print(df.columns)

    mart_scores_calculator = MartComputations(df, columns_to_exclude=MART_COLUMNS_TO_EXCLUDE, columns_to_encode=MART_COLUMNS_TO_ENCODE,
        k=MART_TOPK, delta=MART_DELTA, weights=MART_WEIGHTS)
    
    mart_df = mart_scores_calculator.compute_listings_scores()

    print(mart_df.head())

    mart_df.to_sql(
        name=TABLE_NAME,
        con=engine,
        schema=MART_SCHEMA,
        if_exists="replace",
        index=False,
        method="multi",
        chunksize=10_000,
    )
    print(f"Loaded {MART_SCHEMA}.{TABLE_NAME} ({len(mart_df):,} rows) from {DATA_PATH}")


    for col in MART_COLUMNS_AGG:
        df = mart_df.groupby(col, as_index=False).agg(MART_COLUMNS_KEEP)
        df.columns = ["_".join(col) for col in df.columns]
        df.to_sql(
            name=f"{TABLE_NAME}_{col}",
            con=engine,
            schema=MART_SCHEMA,
            if_exists="replace",
            index=False,
            method="multi",
            chunksize=10_000,
        )
        print(f"Loaded {MART_SCHEMA}.{TABLE_NAME}_{col} ({len(df):,} rows) from {DATA_PATH}")



    print(f"\nDone. Tables are in schema: {MART_SCHEMA}")

if __name__ == "__main__":
    main()
