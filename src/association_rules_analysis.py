from pathlib import Path

import pandas as pd
from mlxtend.frequent_patterns import apriori, association_rules


ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = ROOT / "data" / "processed"
REPORTS_DIR = ROOT / "reports"
TABLES_DIR = REPORTS_DIR / "tables"


MIN_PRODUCT_ORDERS = 80
MIN_SUPPORT = 0.015
MIN_CONFIDENCE = 0.30
TOP_RULES = 50


def load_customer_data() -> pd.DataFrame:
    return pd.read_csv(
        PROCESSED_DIR / "retail_customer_clean.csv",
        usecols=["InvoiceNo", "StockCode", "Description", "Quantity"],
        dtype={"InvoiceNo": "string", "StockCode": "string"},
        low_memory=False,
    )


def build_product_names(data: pd.DataFrame) -> dict[str, str]:
    names = (
        data.dropna(subset=["Description"])
        .groupby("StockCode")["Description"]
        .agg(lambda values: values.mode().iloc[0] if not values.mode().empty else values.iloc[0])
    )
    return names.to_dict()


def filter_popular_products(data: pd.DataFrame) -> pd.DataFrame:
    product_order_counts = data.groupby("StockCode")["InvoiceNo"].nunique()
    popular_products = product_order_counts[product_order_counts >= MIN_PRODUCT_ORDERS].index
    return data[data["StockCode"].isin(popular_products)].copy()


def build_basket(data: pd.DataFrame) -> pd.DataFrame:
    basket = (
        data.assign(purchased=1)
        .pivot_table(
            index="InvoiceNo",
            columns="StockCode",
            values="purchased",
            aggfunc="max",
            fill_value=0,
        )
        .astype(bool)
    )
    return basket


def itemset_to_names(itemset: frozenset, product_names: dict[str, str]) -> str:
    return " + ".join(product_names.get(item, item) for item in sorted(itemset))


def mine_rules(basket: pd.DataFrame, product_names: dict[str, str]) -> tuple[pd.DataFrame, pd.DataFrame]:
    frequent_itemsets = apriori(basket, min_support=MIN_SUPPORT, use_colnames=True)
    frequent_itemsets["itemset_size"] = frequent_itemsets["itemsets"].apply(len)
    frequent_itemsets["itemset_names"] = frequent_itemsets["itemsets"].apply(
        lambda itemset: itemset_to_names(itemset, product_names)
    )

    rules = association_rules(frequent_itemsets, metric="confidence", min_threshold=MIN_CONFIDENCE)
    rules = rules.sort_values(["lift", "confidence", "support"], ascending=False).head(TOP_RULES).copy()
    rules["antecedent_names"] = rules["antecedents"].apply(lambda itemset: itemset_to_names(itemset, product_names))
    rules["consequent_names"] = rules["consequents"].apply(lambda itemset: itemset_to_names(itemset, product_names))

    readable_columns = [
        "antecedent_names",
        "consequent_names",
        "support",
        "confidence",
        "lift",
        "antecedent support",
        "consequent support",
    ]
    readable_rules = rules[readable_columns].rename(
        columns={
            "antecedent_names": "if_bought",
            "consequent_names": "also_bought",
            "antecedent support": "if_bought_support",
            "consequent support": "also_bought_support",
        }
    )
    return frequent_itemsets, readable_rules


def write_report(
    raw_rows: int,
    raw_orders: int,
    raw_products: int,
    filtered_rows: int,
    filtered_products: int,
    frequent_itemsets: pd.DataFrame,
    rules: pd.DataFrame,
) -> None:
    top_rule = rules.iloc[0] if not rules.empty else None
    top_rule_text = "暂无规则"
    if top_rule is not None:
        top_rule_text = (
            f"如果购买 `{top_rule['if_bought']}`，也购买 `{top_rule['also_bought']}`；"
            f"confidence={top_rule['confidence']:.2%}，lift={top_rule['lift']:.2f}"
        )

    report = f"""# 商品关联规则挖掘报告 v1

日期：2026-05-22

## 1. 这一步解决什么问题

商品关联规则要回答：

```text
买了 A 的订单，是否也经常买 B？
```

它适合用于：

- 商品搭配推荐
- 组合促销
- 购物篮分析
- 交叉销售

## 2. 使用的数据

输入文件：

```text
data/processed/retail_customer_clean.csv
```

原始用户交易数据：

| 指标 | 数值 |
|---|---:|
| 明细行数 | {raw_rows:,} |
| 订单数 | {raw_orders:,} |
| 商品数 | {raw_products:,} |

为了避免矩阵过大，本次只保留出现在至少 {MIN_PRODUCT_ORDERS} 个订单中的商品。

过滤后：

| 指标 | 数值 |
|---|---:|
| 明细行数 | {filtered_rows:,} |
| 商品数 | {filtered_products:,} |

## 3. 核心概念

### Support 支持度

某个商品组合在所有订单中出现的比例。

```text
support(A, B) = 同时包含 A 和 B 的订单数 / 总订单数
```

### Confidence 置信度

买了 A 的订单中，也买了 B 的比例。

```text
confidence(A -> B) = 同时包含 A 和 B 的订单数 / 包含 A 的订单数
```

### Lift 提升度

A 和 B 同时出现的概率，是否高于随机情况下的概率。

```text
lift > 1：正向关联
lift = 1：基本无关联
lift < 1：负向关联
```

## 4. 本项目参数

| 参数 | 数值 | 含义 |
|---|---:|---|
| MIN_PRODUCT_ORDERS | {MIN_PRODUCT_ORDERS} | 商品至少出现在多少订单中 |
| MIN_SUPPORT | {MIN_SUPPORT} | 频繁项集最低支持度 |
| MIN_CONFIDENCE | {MIN_CONFIDENCE} | 规则最低置信度 |
| TOP_RULES | {TOP_RULES} | 输出规则数量 |

## 5. 输出结果

频繁项集数量：

```text
{len(frequent_itemsets):,}
```

关联规则数量：

```text
{len(rules):,}
```

最强规则示例：

```text
{top_rule_text}
```

完整结果见：

```text
reports/tables/association_rules.csv
reports/tables/frequent_itemsets.csv
```

## 6. 如何解释结果

看一条规则时，不要只看 confidence，也要看 lift。

如果某个商品本来就非常热门，那么很多商品都会“关联”到它。Lift 可以帮助判断这种关联是否真的超过随机水平。

## 7. 技术边界

关联规则只能说明商品经常一起出现，不能证明用户为什么一起买。

它不能回答：

- 用户购买动机是什么
- 商品是否有因果关系
- 搭配促销一定会提升利润

如果要进一步验证，需要结合 A/B 测试、商品利润、库存和营销活动数据。
"""
    (REPORTS_DIR / "association_rules_report.md").write_text(report, encoding="utf-8")


def main() -> None:
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    data = load_customer_data()
    product_names = build_product_names(data)
    filtered = filter_popular_products(data)
    basket = build_basket(filtered)
    frequent_itemsets, rules = mine_rules(basket, product_names)

    frequent_itemsets.sort_values("support", ascending=False).to_csv(
        TABLES_DIR / "frequent_itemsets.csv", index=False
    )
    rules.to_csv(TABLES_DIR / "association_rules.csv", index=False)
    write_report(
        raw_rows=len(data),
        raw_orders=data["InvoiceNo"].nunique(),
        raw_products=data["StockCode"].nunique(),
        filtered_rows=len(filtered),
        filtered_products=filtered["StockCode"].nunique(),
        frequent_itemsets=frequent_itemsets,
        rules=rules,
    )

    print(f"basket shape: {basket.shape}")
    print(f"frequent itemsets: {len(frequent_itemsets)}")
    print(f"rules: {len(rules)}")
    print(f"rules -> {TABLES_DIR / 'association_rules.csv'}")
    print(f"report -> {REPORTS_DIR / 'association_rules_report.md'}")


if __name__ == "__main__":
    main()
