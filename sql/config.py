from pathlib import Path
import os


DATA_PATH = Path(os.getenv("DATA_PATH", "data/hipflat_listings.csv"))
POSTGRES_USER = os.getenv("POSTGRES_USER", "admin")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "password")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")
POSTGRES_DB = os.getenv("POSTGRES_DB", "housing")

RAW_SCHEMA = "raw"
STAGING_SCHEMA = "staging"
MART_SCHEMA = "mart"

TABLE_NAME = "listings"

POSTGRES_URL = (
    f"postgresql+psycopg2://{POSTGRES_USER}:{POSTGRES_PASSWORD}"
    f"@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
)




### STAGING SCHEMA CONFIG
from .staging_data_validation import StagingValidation as sv
STAGING_COLUMN_DROP_IFNAN = ["size", "district"]

STAGING_DATA_VALIDATION = [
    ("url", lambda text: sv.remove_substrings_from_str(text, ["https://www.hipflat.co.th/en/ads/"])),
    ("rent_price", lambda text: sv.to_float(sv.remove_substrings_from_str(text, ["USD", ",", "/month"]))),
    ("bedrooms", lambda text: 0 if text.lower() in ["studio"] else sv.to_int(text)),
    ("bathrooms", lambda text: sv.to_int(text)),
    ("size", lambda text: sv.to_int(sv.remove_substrings_from_str(text, [" m²", ","]))),
    ("floor", lambda text: sv.to_int(sv.remove_substrings_from_str(text, ["-", "33", "A", "th", "High", "nd"]))),
    ("completed", lambda text: sv.to_date(text)),
    ("features_amenities", lambda text: sv.split_str(text, ";")),
    ("date_listed", lambda text: sv.to_date(text)),
    ("furnished", lambda text: sv.to_self(text)),
    ("district", lambda text: sv.to_self(text)),
    ("province", lambda text: sv.to_self(text))
]

STAGING_COLUMN_RENAME = {
    "url": "url_id",
    "completed": "built"
}

STAGING_COLUMN_PIVOTS = ["features_amenities"]

### MART SCHEMA CONFIG
MART_TABLES_TO_KEEP = ["features_amenities"]
MART_COLUMNS_TO_EXCLUDE = ["built", "url_id", "district", "rent_price", "province", "date_listed"]
MART_COLUMNS_TO_ENCODE = {"furnished": {"Unfurnished": 1, "Partly furnished": 2, "Fully furnished": 3}}

MART_COLUMNS_AGG = ["district"]
MART_COLUMNS_KEEP = {"rent_price": ["min", "max", "mean"],
                     "price_efficiency_score": ["min", "max", "mean"],
                     "demand_score": ["min", "max", "mean"],
                     "price_uncertainty_score": ["min", "max", "mean"],
                     "choice_availability_score": ["min", "max", "mean"],
                     "negotiation_leverage_score": ["min", "max", "mean"],
                     "price_per_sqm": ["min", "max", "mean"]
                }

MART_TOPK = 25
MART_DELTA = 25
MART_WEIGHTS = [1/3, 1/3, 1/3]

