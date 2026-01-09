from __future__ import annotations

import pandas as pd
from sqlalchemy import create_engine, text

from .config import POSTGRES_URL, DATA_PATH, TABLE_NAME, STAGING_SCHEMA, \
    STAGING_COLUMN_DROP_IFNAN, STAGING_DATA_VALIDATION, STAGING_COLUMN_RENAME, STAGING_COLUMN_PIVOTS

def main() -> None:
    engine = create_engine(POSTGRES_URL)

    with engine.begin() as conn:
        conn.execute(text(f"CREATE SCHEMA IF NOT EXISTS {STAGING_SCHEMA};"))

    if not DATA_PATH.exists():
        raise SystemExit(f"Missing {DATA_PATH}. Check file path.")

    df = pd.read_csv(DATA_PATH)

    df.columns = [c.strip() for c in df.columns]

    df.dropna(axis=0, subset=STAGING_COLUMN_DROP_IFNAN, inplace=True)

    for col, fn in STAGING_DATA_VALIDATION:
        df[col] = df[col].apply(fn)
    
    df.rename(columns=STAGING_COLUMN_RENAME, inplace=True)


    for col in STAGING_COLUMN_PIVOTS:
        exploded_col = df[col].explode()
        dummies = pd.get_dummies(exploded_col, dtype=bool)
        boolean_cols = dummies.groupby(level=0).max()

        element_counts = boolean_cols.sum().to_frame().reset_index()
        element_counts.columns = ["Amenities", "Count"]
        element_counts.to_sql(
            name=col,
            con=engine,
            schema=STAGING_SCHEMA,
            if_exists="replace",
            index=False,
            method="multi",
            chunksize=10_000,
        )

        df = df.join(boolean_cols)
        df.drop(col, axis=1, inplace=True)

    df.to_sql(
        name=TABLE_NAME,
        con=engine,
        schema=STAGING_SCHEMA,
        if_exists="replace",
        index=False,
        method="multi",
        chunksize=10_000,
    )
    print(f"Loaded {STAGING_SCHEMA}.{TABLE_NAME} ({len(df):,} rows) from {DATA_PATH}")

    print(f"\nDone. Tables are in schema: {STAGING_SCHEMA}")

if __name__ == "__main__":
    main()
