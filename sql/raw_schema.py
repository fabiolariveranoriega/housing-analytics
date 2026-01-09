from __future__ import annotations

import pandas as pd
from sqlalchemy import create_engine, text

from .config import POSTGRES_URL, DATA_PATH, TABLE_NAME, RAW_SCHEMA


def main() -> None:
    engine = create_engine(POSTGRES_URL)

    with engine.begin() as conn:
        conn.execute(text(f"CREATE SCHEMA IF NOT EXISTS {RAW_SCHEMA};"))

    if not DATA_PATH.exists():
        raise SystemExit(f"Missing {DATA_PATH}. Check file path.")

    df = pd.read_csv(DATA_PATH)

    df.columns = [c.strip() for c in df.columns]

    df.to_sql(
        name=TABLE_NAME,
        con=engine,
        schema=RAW_SCHEMA,
        if_exists="replace",
        index=False,
        method="multi",
        chunksize=10_000,
    )
    print(f"Loaded {RAW_SCHEMA}.{TABLE_NAME} ({len(df):,} rows) from {DATA_PATH}")

    print(f"\nDone. Tables are in schema: {RAW_SCHEMA}")

if __name__ == "__main__":
    main()
