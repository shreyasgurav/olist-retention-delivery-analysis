"""All file paths in one place, so scripts do not hard-code them."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw"
WAREHOUSE = ROOT / "warehouse" / "olist.duckdb"
SQL_DIR = ROOT / "sql" / "analysis"
TABLES_DIR = ROOT / "outputs" / "tables"
IMAGES_DIR = ROOT / "docs" / "images"
BI_EXPORTS = ROOT / "bi" / "exports"

# Raw CSV file name -> table name in the raw schema
RAW_FILES = {
    "olist_customers_dataset.csv": "customers",
    "olist_geolocation_dataset.csv": "geolocation",
    "olist_order_items_dataset.csv": "order_items",
    "olist_order_payments_dataset.csv": "order_payments",
    "olist_order_reviews_dataset.csv": "order_reviews",
    "olist_orders_dataset.csv": "orders",
    "olist_products_dataset.csv": "products",
    "olist_sellers_dataset.csv": "sellers",
    "product_category_name_translation.csv": "category_translation",
}
