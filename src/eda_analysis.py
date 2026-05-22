from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = ROOT / "data" / "processed"
REPORTS_DIR = ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
TABLES_DIR = REPORTS_DIR / "tables"


def prepare_dirs() -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    TABLES_DIR.mkdir(parents=True, exist_ok=True)


def load_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    retail_sales = pd.read_csv(
        PROCESSED_DIR / "retail_sales_clean.csv",
        parse_dates=["InvoiceDate"],
        dtype={"InvoiceNo": "string", "StockCode": "string"},
        low_memory=False,
    )
    retail_customer = pd.read_csv(
        PROCESSED_DIR / "retail_customer_clean.csv",
        parse_dates=["InvoiceDate"],
        dtype={"InvoiceNo": "string", "StockCode": "string", "CustomerID": "string"},
        low_memory=False,
    )
    shoppers = pd.read_csv(PROCESSED_DIR / "shoppers_clean.csv")
    return retail_sales, retail_customer, shoppers


def save_bar_chart(data: pd.DataFrame, x: str, y: str, title: str, output_name: str) -> None:
    plt.figure(figsize=(11, 6))
    sns.barplot(data=data, x=x, y=y, color="#4C78A8")
    plt.title(title)
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / output_name, dpi=160)
    plt.close()


def save_line_chart(data: pd.DataFrame, x: str, y: str, title: str, output_name: str) -> None:
    plt.figure(figsize=(11, 6))
    sns.lineplot(data=data, x=x, y=y, marker="o", color="#2F855A")
    plt.title(title)
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / output_name, dpi=160)
    plt.close()


def analyze_retail_sales(retail_sales: pd.DataFrame) -> dict:
    monthly_sales = (
        retail_sales.groupby("InvoiceMonth", as_index=False)
        .agg(
            total_sales=("TotalAmount", "sum"),
            orders=("InvoiceNo", "nunique"),
            items_sold=("Quantity", "sum"),
        )
        .sort_values("InvoiceMonth")
    )
    monthly_sales["avg_order_value"] = monthly_sales["total_sales"] / monthly_sales["orders"]
    monthly_sales.to_csv(TABLES_DIR / "monthly_sales.csv", index=False)
    save_line_chart(monthly_sales, "InvoiceMonth", "total_sales", "Monthly Sales", "monthly_sales.png")

    country_sales = (
        retail_sales.groupby("Country", as_index=False)
        .agg(total_sales=("TotalAmount", "sum"), orders=("InvoiceNo", "nunique"))
        .sort_values("total_sales", ascending=False)
        .head(10)
    )
    country_sales.to_csv(TABLES_DIR / "top_country_sales.csv", index=False)
    save_bar_chart(country_sales, "Country", "total_sales", "Top 10 Countries by Sales", "top_country_sales.png")

    product_sales = (
        retail_sales.groupby(["StockCode", "Description"], as_index=False)
        .agg(total_sales=("TotalAmount", "sum"), quantity=("Quantity", "sum"), orders=("InvoiceNo", "nunique"))
        .sort_values("total_sales", ascending=False)
        .head(10)
    )
    product_sales.to_csv(TABLES_DIR / "top_product_sales.csv", index=False)

    hourly_orders = (
        retail_sales.groupby("InvoiceHour", as_index=False)
        .agg(orders=("InvoiceNo", "nunique"), total_sales=("TotalAmount", "sum"))
        .sort_values("InvoiceHour")
    )
    hourly_orders.to_csv(TABLES_DIR / "hourly_orders.csv", index=False)
    save_bar_chart(hourly_orders, "InvoiceHour", "orders", "Orders by Hour", "hourly_orders.png")

    return {
        "total_sales": retail_sales["TotalAmount"].sum(),
        "orders": retail_sales["InvoiceNo"].nunique(),
        "countries": retail_sales["Country"].nunique(),
        "products": retail_sales["StockCode"].nunique(),
        "avg_order_value": retail_sales["TotalAmount"].sum() / retail_sales["InvoiceNo"].nunique(),
    }


def analyze_customer(retail_customer: pd.DataFrame) -> dict:
    customer_summary = (
        retail_customer.groupby("CustomerID", as_index=False)
        .agg(
            orders=("InvoiceNo", "nunique"),
            total_spent=("TotalAmount", "sum"),
            last_purchase=("InvoiceDate", "max"),
        )
        .sort_values("total_spent", ascending=False)
    )
    customer_summary.to_csv(TABLES_DIR / "customer_summary.csv", index=False)
    customer_summary.head(10).to_csv(TABLES_DIR / "top_customers.csv", index=False)

    return {
        "customers": retail_customer["CustomerID"].nunique(),
        "avg_customer_spend": customer_summary["total_spent"].mean(),
        "median_customer_spend": customer_summary["total_spent"].median(),
        "avg_customer_orders": customer_summary["orders"].mean(),
    }


def analyze_shoppers(shoppers: pd.DataFrame) -> dict:
    revenue_distribution = (
        shoppers["Revenue"]
        .value_counts()
        .rename_axis("Revenue")
        .reset_index(name="sessions")
    )
    revenue_distribution["rate"] = revenue_distribution["sessions"] / revenue_distribution["sessions"].sum()
    revenue_distribution.to_csv(TABLES_DIR / "shoppers_revenue_distribution.csv", index=False)
    save_bar_chart(revenue_distribution, "Revenue", "sessions", "Revenue Distribution", "shoppers_revenue_distribution.png")

    visitor_conversion = (
        shoppers.groupby("VisitorType", as_index=False)
        .agg(sessions=("Revenue", "size"), conversion_rate=("Revenue", "mean"))
        .sort_values("conversion_rate", ascending=False)
    )
    visitor_conversion.to_csv(TABLES_DIR / "visitor_conversion.csv", index=False)
    save_bar_chart(visitor_conversion, "VisitorType", "conversion_rate", "Conversion Rate by Visitor Type", "visitor_conversion.png")

    weekend_conversion = (
        shoppers.groupby("Weekend", as_index=False)
        .agg(sessions=("Revenue", "size"), conversion_rate=("Revenue", "mean"))
        .sort_values("Weekend")
    )
    weekend_conversion.to_csv(TABLES_DIR / "weekend_conversion.csv", index=False)

    return {
        "sessions": len(shoppers),
        "purchase_sessions": int(shoppers["Revenue"].sum()),
        "conversion_rate": shoppers["Revenue"].mean(),
    }


def write_report(retail_metrics: dict, customer_metrics: dict, shopper_metrics: dict) -> None:
    report = f"""# EDA 探索性数据分析报告 v1

日期：2026-05-22

## 1. 本阶段目标

EDA 的目标是从清洗后的数据中建立第一层业务直觉。它不是直接下最终结论，而是先回答：

1. 整体销售规模多大？
2. 销售随时间如何变化？
3. 哪些国家和商品贡献更高？
4. 客户消费是否集中？
5. 购买预测数据的转化率是多少？

## 2. 销售总览

| 指标 | 数值 |
|---|---:|
| 总销售额 | {retail_metrics["total_sales"]:,.2f} |
| 订单数 | {retail_metrics["orders"]:,.0f} |
| 国家数量 | {retail_metrics["countries"]:,.0f} |
| 商品数量 | {retail_metrics["products"]:,.0f} |
| 平均订单金额 | {retail_metrics["avg_order_value"]:,.2f} |

技术说明：

- 总销售额来自 `TotalAmount = Quantity * UnitPrice`
- 订单数使用 `InvoiceNo` 去重计数
- 平均订单金额等于总销售额除以订单数

## 3. 客户总览

| 指标 | 数值 |
|---|---:|
| 有效客户数 | {customer_metrics["customers"]:,.0f} |
| 客户平均消费 | {customer_metrics["avg_customer_spend"]:,.2f} |
| 客户消费中位数 | {customer_metrics["median_customer_spend"]:,.2f} |
| 客户平均订单数 | {customer_metrics["avg_customer_orders"]:,.2f} |

技术说明：

平均值容易被大客户拉高，所以客户消费要同时看平均数和中位数。

## 4. 购买预测数据总览

| 指标 | 数值 |
|---|---:|
| 访问会话数 | {shopper_metrics["sessions"]:,.0f} |
| 购买会话数 | {shopper_metrics["purchase_sessions"]:,.0f} |
| 转化率 | {shopper_metrics["conversion_rate"]:.2%} |

技术说明：

转化率等于 `Revenue=True` 的会话数除以总会话数。由于购买会话占比较低，后续模型评估不能只看 Accuracy。

## 5. 已生成的统计表

| 文件 | 内容 |
|---|---|
| `monthly_sales.csv` | 月度销售额、订单数、销量、客单价 |
| `top_country_sales.csv` | 销售额最高的国家 |
| `top_product_sales.csv` | 销售额最高的商品 |
| `hourly_orders.csv` | 每小时订单量 |
| `customer_summary.csv` | 客户维度汇总 |
| `top_customers.csv` | 消费最高客户 |
| `shoppers_revenue_distribution.csv` | 购买/未购买分布 |
| `visitor_conversion.csv` | 不同访客类型转化率 |
| `weekend_conversion.csv` | 周末和非周末转化率 |

## 6. 已生成的图表

图表保存在：

```text
reports/figures/
```

包括：

- `monthly_sales.png`
- `top_country_sales.png`
- `hourly_orders.png`
- `shoppers_revenue_distribution.png`
- `visitor_conversion.png`

## 7. 下一步

下一步建议做两件事：

1. 人工阅读 EDA 表格和图表，写出业务发现。
2. 进入 RFM 用户分群，识别高价值客户和流失风险客户。
"""
    (REPORTS_DIR / "eda_report.md").write_text(report, encoding="utf-8")


def main() -> None:
    prepare_dirs()
    retail_sales, retail_customer, shoppers = load_data()
    retail_metrics = analyze_retail_sales(retail_sales)
    customer_metrics = analyze_customer(retail_customer)
    shopper_metrics = analyze_shoppers(shoppers)
    write_report(retail_metrics, customer_metrics, shopper_metrics)
    print("EDA finished.")
    print(f"tables -> {TABLES_DIR}")
    print(f"figures -> {FIGURES_DIR}")
    print(f"report -> {REPORTS_DIR / 'eda_report.md'}")


if __name__ == "__main__":
    main()
