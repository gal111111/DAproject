# 商品关联规则挖掘报告 v1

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
| 明细行数 | 397,884 |
| 订单数 | 18,532 |
| 商品数 | 3,665 |

为了避免矩阵过大，本次只保留出现在至少 80 个订单中的商品。

过滤后：

| 指标 | 数值 |
|---|---:|
| 明细行数 | 338,658 |
| 商品数 | 1,387 |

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
| MIN_PRODUCT_ORDERS | 80 | 商品至少出现在多少订单中 |
| MIN_SUPPORT | 0.015 | 频繁项集最低支持度 |
| MIN_CONFIDENCE | 0.3 | 规则最低置信度 |
| TOP_RULES | 50 | 输出规则数量 |

## 5. 输出结果

频繁项集数量：

```text
481
```

关联规则数量：

```text
50
```

最强规则示例：

```text
如果购买 `WOODEN HEART CHRISTMAS SCANDINAVIAN`，也购买 `WOODEN STAR CHRISTMAS SCANDINAVIAN`；confidence=68.90%，lift=29.01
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
