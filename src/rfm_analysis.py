from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = ROOT / "data" / "processed"
REPORTS_DIR = ROOT / "reports"
TABLES_DIR = REPORTS_DIR / "tables"
FIGURES_DIR = REPORTS_DIR / "figures"


def load_customer_data() -> pd.DataFrame:
    return pd.read_csv(
        PROCESSED_DIR / "retail_customer_clean.csv",
        parse_dates=["InvoiceDate"],
        dtype={"InvoiceNo": "string", "StockCode": "string", "CustomerID": "string"},
        low_memory=False,
    )


def score_by_quantile(series: pd.Series, higher_is_better: bool) -> pd.Series:
    ranks = series.rank(method="first")
    labels = [1, 2, 3, 4, 5]
    if higher_is_better:
        return pd.qcut(ranks, 5, labels=labels).astype(int)
    return pd.qcut(ranks, 5, labels=list(reversed(labels))).astype(int)


def assign_segment(row: pd.Series) -> str:
    r = row["R_Score"]
    f = row["F_Score"]
    m = row["M_Score"]
    fm_avg = (f + m) / 2

    if r >= 4 and fm_avg >= 4:
        return "核心高价值客户"
    if r >= 4 and fm_avg >= 3:
        return "潜力成长客户"
    if r <= 2 and fm_avg >= 4:
        return "流失风险高价值客户"
    if r <= 2 and fm_avg <= 2:
        return "低活跃低价值客户"
    if r >= 4 and fm_avg <= 2:
        return "近期新/轻度客户"
    if r <= 2 and fm_avg >= 3:
        return "需要唤回客户"
    return "一般客户"


def build_rfm(customer_data: pd.DataFrame) -> tuple[pd.DataFrame, pd.Timestamp]:
    analysis_date = customer_data["InvoiceDate"].max() + pd.Timedelta(days=1)
    rfm = (
        customer_data.groupby("CustomerID", as_index=False)
        .agg(
            last_purchase=("InvoiceDate", "max"),
            frequency=("InvoiceNo", "nunique"),
            monetary=("TotalAmount", "sum"),
        )
    )
    rfm["recency"] = (analysis_date - rfm["last_purchase"]).dt.days
    rfm["R_Score"] = score_by_quantile(rfm["recency"], higher_is_better=False)
    rfm["F_Score"] = score_by_quantile(rfm["frequency"], higher_is_better=True)
    rfm["M_Score"] = score_by_quantile(rfm["monetary"], higher_is_better=True)
    rfm["RFM_Score"] = (
        rfm["R_Score"].astype(str) + rfm["F_Score"].astype(str) + rfm["M_Score"].astype(str)
    )
    rfm["RFM_Total"] = rfm["R_Score"] + rfm["F_Score"] + rfm["M_Score"]
    rfm["segment"] = rfm.apply(assign_segment, axis=1)
    return rfm.sort_values(["RFM_Total", "monetary"], ascending=False), analysis_date


def summarize_segments(rfm: pd.DataFrame) -> pd.DataFrame:
    summary = (
        rfm.groupby("segment", as_index=False)
        .agg(
            customers=("CustomerID", "nunique"),
            avg_recency=("recency", "mean"),
            avg_frequency=("frequency", "mean"),
            avg_monetary=("monetary", "mean"),
            total_monetary=("monetary", "sum"),
        )
        .sort_values("total_monetary", ascending=False)
    )
    summary["customer_rate"] = summary["customers"] / summary["customers"].sum()
    summary["monetary_rate"] = summary["total_monetary"] / summary["total_monetary"].sum()
    return summary


def save_segment_chart(segment_summary: pd.DataFrame) -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    segment_labels = {
        "核心高价值客户": "Core high-value",
        "潜力成长客户": "Growth potential",
        "流失风险高价值客户": "At-risk high-value",
        "低活跃低价值客户": "Low activity/value",
        "近期新/轻度客户": "Recent light",
        "需要唤回客户": "Win-back",
        "一般客户": "General",
    }
    chart_data = segment_summary.sort_values("total_monetary", ascending=True).copy()
    chart_data["segment_label"] = chart_data["segment"].map(segment_labels).fillna(chart_data["segment"])
    plt.figure(figsize=(10, 6))
    sns.barplot(data=chart_data, x="total_monetary", y="segment_label", color="#4C78A8")
    plt.title("RFM Segment Sales Contribution")
    plt.xlabel("Total Monetary")
    plt.ylabel("Segment")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "rfm_segment_sales.png", dpi=160)
    plt.close()


def write_report(rfm: pd.DataFrame, segment_summary: pd.DataFrame, analysis_date: pd.Timestamp) -> None:
    top_segment = segment_summary.iloc[0]
    report = f"""# RFM 用户分群报告 v1

日期：2026-05-22

## 1. RFM 是什么

RFM 是一种用户价值分群方法，用三个指标描述客户价值：

| 指标 | 中文理解 | 本项目计算方式 |
|---|---|---|
| Recency | 最近一次购买离现在多久 | 分析日期 - 用户最近购买日期 |
| Frequency | 买得频不频繁 | 用户订单数 |
| Monetary | 花了多少钱 | 用户总消费金额 |

简单理解：

```text
最近买过 + 买得多 + 花得多 = 更高价值客户
```

## 2. 本项目如何计算

分析日期：

```text
{analysis_date.date()}
```

这里的分析日期取数据中最后一笔订单的后一天。这样做是为了模拟“站在数据结束后的第二天看客户价值”。

打分方式：

- R、F、M 都分为 1 到 5 分
- R 分数越高，表示客户越近期购买
- F 分数越高，表示客户购买越频繁
- M 分数越高，表示客户消费金额越高

## 3. 分群结果概览

总客户数：

```text
{rfm["CustomerID"].nunique():,}
```

销售贡献最高的分群：

```text
{top_segment["segment"]}
```

该分群客户数：

```text
{int(top_segment["customers"]):,}
```

该分群销售额贡献：

```text
{top_segment["total_monetary"]:,.2f}
```

## 4. 分群统计表

完整统计表见：

```text
reports/tables/rfm_segment_summary.csv
```

分群销售贡献图见：

```text
reports/figures/rfm_segment_sales.png
```

核心字段说明：

| 字段 | 含义 |
|---|---|
| customers | 该分群客户数 |
| avg_recency | 平均最近购买间隔 |
| avg_frequency | 平均订单数 |
| avg_monetary | 平均消费金额 |
| total_monetary | 该分群总消费金额 |
| customer_rate | 该分群客户占比 |
| monetary_rate | 该分群销售贡献占比 |

## 5. 业务解释

不同分群的运营思路：

| 分群 | 业务含义 | 可做动作 |
|---|---|---|
| 核心高价值客户 | 最近买过、买得多、花得多 | 会员权益、专属优惠、重点维护 |
| 潜力成长客户 | 最近活跃，消费或频次有提升空间 | 推荐商品、交叉销售 |
| 流失风险高价值客户 | 曾经高价值，但最近没买 | 唤回活动、定向优惠 |
| 近期新/轻度客户 | 最近买过，但消费不高 | 新手礼包、复购引导 |
| 需要唤回客户 | 有一定历史价值，但近期不活跃 | 召回短信、优惠券 |
| 低活跃低价值客户 | 不近期、不频繁、消费低 | 低成本触达 |
| 一般客户 | 表现中等 | 常规运营 |

## 6. 技术边界

RFM 只能基于交易行为判断客户价值，不能解释客户为什么购买或为什么流失。

如果要解释原因，需要补充：

- 浏览行为
- 加购行为
- 营销触达记录
- 优惠券使用记录
- 用户画像
- 客服或售后数据

## 7. 下一步

下一步可以做商品关联规则挖掘，回答：

```text
哪些商品经常一起被购买？
```
"""
    (REPORTS_DIR / "rfm_report.md").write_text(report, encoding="utf-8")


def main() -> None:
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    customer_data = load_customer_data()
    rfm, analysis_date = build_rfm(customer_data)
    segment_summary = summarize_segments(rfm)
    save_segment_chart(segment_summary)

    rfm.to_csv(PROCESSED_DIR / "retail_rfm_segments.csv", index=False)
    segment_summary.to_csv(TABLES_DIR / "rfm_segment_summary.csv", index=False)
    rfm.head(20).to_csv(TABLES_DIR / "top_rfm_customers.csv", index=False)
    write_report(rfm, segment_summary, analysis_date)

    print(f"RFM customers: {len(rfm):,}")
    print(f"analysis date: {analysis_date.date()}")
    print(f"segments -> {TABLES_DIR / 'rfm_segment_summary.csv'}")
    print(f"customer segments -> {PROCESSED_DIR / 'retail_rfm_segments.csv'}")
    print(f"report -> {REPORTS_DIR / 'rfm_report.md'}")


if __name__ == "__main__":
    main()
