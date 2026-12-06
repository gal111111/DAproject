from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"


def load_retail() -> pd.DataFrame:
    csv_path = RAW_DIR / "online_retail.csv"
    if csv_path.exists():
        return pd.read_csv(csv_path, dtype={"InvoiceNo": str, "StockCode": str})
    return pd.read_excel(RAW_DIR / "Online Retail.xlsx")


def load_shoppers() -> pd.DataFrame:
    path = RAW_DIR / "online_shoppers.csv"
    if not path.exists():
        path = RAW_DIR / "online_shoppers_intention.csv"
    return pd.read_csv(path)


def clean_retail_for_sales(retail: pd.DataFrame) -> pd.DataFrame:
    cleaned = retail.copy()
    cleaned["InvoiceNo"] = cleaned["InvoiceNo"].astype(str)
    cleaned["InvoiceDate"] = pd.to_datetime(cleaned["InvoiceDate"], format="mixed")

    cleaned = cleaned[~cleaned["InvoiceNo"].str.startswith("C")]
    cleaned = cleaned[cleaned["Quantity"] > 0]
    cleaned = cleaned[cleaned["UnitPrice"] > 0]
    cleaned = cleaned.copy()

    cleaned["TotalAmount"] = cleaned["Quantity"] * cleaned["UnitPrice"]
    cleaned["InvoiceDateOnly"] = cleaned["InvoiceDate"].dt.date
    cleaned["InvoiceMonth"] = cleaned["InvoiceDate"].dt.to_period("M").astype(str)
    cleaned["InvoiceHour"] = cleaned["InvoiceDate"].dt.hour

    return cleaned


def clean_retail_for_customer(sales: pd.DataFrame) -> pd.DataFrame:
    customer = sales.dropna(subset=["CustomerID"]).copy()
    customer["CustomerID"] = customer["CustomerID"].astype(int).astype(str)
    return customer


def clean_shoppers(shoppers: pd.DataFrame) -> pd.DataFrame:
    cleaned = shoppers.drop_duplicates().copy()
    cleaned["Revenue"] = cleaned["Revenue"].astype(bool)
    cleaned["Weekend"] = cleaned["Weekend"].astype(bool)
    return cleaned


def summarize_change(name: str, before: pd.DataFrame, after: pd.DataFrame) -> dict:
    return {
        "dataset": name,
        "before_rows": len(before),
        "after_rows": len(after),
        "removed_rows": len(before) - len(after),
        "before_columns": before.shape[1],
        "after_columns": after.shape[1],
    }


def write_summary(summary: list[dict]) -> None:
    output_path = PROCESSED_DIR / "cleaning_summary.csv"
    pd.DataFrame(summary).to_csv(output_path, index=False)


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    retail_raw = load_retail()
    shoppers_raw = load_shoppers()

    retail_sales = clean_retail_for_sales(retail_raw)
    retail_customer = clean_retail_for_customer(retail_sales)
    shoppers_clean = clean_shoppers(shoppers_raw)

    retail_sales.to_csv(PROCESSED_DIR / "retail_sales_clean.csv", index=False)
    retail_customer.to_csv(PROCESSED_DIR / "retail_customer_clean.csv", index=False)
    shoppers_clean.to_csv(PROCESSED_DIR / "shoppers_clean.csv", index=False)

    summary = [
        summarize_change("retail_sales_clean", retail_raw, retail_sales),
        summarize_change("retail_customer_clean", retail_raw, retail_customer),
        summarize_change("shoppers_clean", shoppers_raw, shoppers_clean),
    ]
    write_summary(summary)

    for item in summary:
        print(
            f"{item['dataset']}: "
            f"{item['before_rows']} -> {item['after_rows']} rows, "
            f"{item['before_columns']} -> {item['after_columns']} columns"
        )


if __name__ == "__main__":
    main()
