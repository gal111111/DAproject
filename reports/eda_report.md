# EDA 探索性数据分析报告 v1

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
| 总销售额 | 10,666,684.54 |
| 订单数 | 19,960 |
| 国家数量 | 38 |
| 商品数量 | 3,922 |
| 平均订单金额 | 534.40 |

技术说明：

- 总销售额来自 `TotalAmount = Quantity * UnitPrice`
- 订单数使用 `InvoiceNo` 去重计数
- 平均订单金额等于总销售额除以订单数

## 3. 客户总览

| 指标 | 数值 |
|---|---:|
| 有效客户数 | 4,338 |
| 客户平均消费 | 2,054.27 |
| 客户消费中位数 | 674.49 |
| 客户平均订单数 | 4.27 |

技术说明：

平均值容易被大客户拉高，所以客户消费要同时看平均数和中位数。

## 4. 购买预测数据总览

| 指标 | 数值 |
|---|---:|
| 访问会话数 | 12,205 |
| 购买会话数 | 1,908 |
| 转化率 | 15.63% |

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
