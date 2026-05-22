# 公开数据集选择

## 1. 推荐组合

本项目推荐使用两个公开数据集：

1. 主数据集：UCI Online Retail
2. 辅助数据集：UCI Online Shoppers Purchasing Intention Dataset

选择理由：

- 两个数据集都来自 UCI Machine Learning Repository，来源清晰
- 都属于电商或在线购物场景，主题统一
- 一个偏交易分析，一个偏访问转化预测
- 能覆盖数据分析、数据挖掘和机器学习三个方向

## 2. 主数据集：UCI Online Retail

数据来源：

- UCI 页面：https://archive.ics.uci.edu/dataset/352/online%2Bretail
- DOI：https://doi.org/10.24432/C5BW33
- 许可证：CC BY 4.0

官方描述：

这是一个英国线上零售商从 2010-12-01 到 2011-12-09 的交易数据集。公司主要销售礼品，许多客户是批发商。

数据规模：

- 541,909 行
- 8 个字段
- 文件：`Online Retail.xlsx`
- 大小约 22.6 MB

适合做：

- 销售趋势分析
- 国家/地区销售分析
- 商品销量和销售额分析
- 客户购买行为分析
- RFM 用户分群
- 关联规则挖掘
- 复购分析

### 字段说明

| 字段 | 含义 | 技术用途 |
|---|---|---|
| InvoiceNo | 发票号/订单号，若以 C 开头表示取消订单 | 识别订单、识别退货或取消 |
| StockCode | 商品编码 | 商品维度分析、关联规则 |
| Description | 商品名称 | 商品展示、结果解释 |
| Quantity | 商品数量 | 计算销量、识别异常和退货 |
| InvoiceDate | 交易时间 | 时间序列分析、RFM 的 Recency |
| UnitPrice | 商品单价 | 计算销售额、识别异常价格 |
| CustomerID | 客户编号 | 用户分析、RFM 分群 |
| Country | 客户所在国家 | 地域分析 |

### 需要注意的问题

- `InvoiceNo` 以 `C` 开头表示取消订单
- `Quantity` 可能出现负数
- `UnitPrice` 可能出现 0 或异常值
- `CustomerID` 可能缺失
- 数据中没有浏览、收藏、加购行为，只有交易行为
- 数据中没有明确成本字段，所以不能直接计算利润

## 3. 辅助数据集：UCI Online Shoppers Purchasing Intention Dataset

数据来源：

- UCI 页面：https://archive.ics.uci.edu/dataset/468/online%2Bshoppers%2Bpurchasing%2Bintention%2Bdataset
- DOI：https://doi.org/10.24432/C5F88Q
- 许可证：CC BY 4.0

官方描述：

该数据集由 12,330 个在线购物访问会话组成，每个会话来自不同用户，覆盖一年时间，以避免过度偏向某个活动、节日、用户或时期。

数据规模：

- 12,330 行
- 18 个字段
- 无缺失值
- 文件：`online_shoppers_intention.csv`

类别分布：

- 未购买：10,422 条，约 84.5%
- 购买：1,908 条，约 15.5%

适合做：

- 购买意向预测
- 分类模型训练
- 转化行为分析
- 类别不平衡问题学习
- 特征重要性分析

### 关键字段说明

| 字段 | 含义 | 技术用途 |
|---|---|---|
| Administrative | 访问行政类页面数量 | 行为特征 |
| Administrative_Duration | 行政类页面停留时长 | 行为强度 |
| Informational | 访问信息类页面数量 | 行为特征 |
| Informational_Duration | 信息类页面停留时长 | 行为强度 |
| ProductRelated | 访问商品相关页面数量 | 商品兴趣 |
| ProductRelated_Duration | 商品相关页面停留时长 | 商品兴趣强度 |
| BounceRates | 跳出率 | 访问质量 |
| ExitRates | 退出率 | 流失信号 |
| PageValues | 页面价值 | 转化相关特征 |
| SpecialDay | 距离特殊节日的接近程度 | 节日影响 |
| Month | 月份 | 时间特征 |
| OperatingSystems | 操作系统 | 用户环境 |
| Browser | 浏览器 | 用户环境 |
| Region | 地区 | 用户环境 |
| TrafficType | 流量来源类型 | 渠道特征 |
| VisitorType | 访客类型 | 新老用户 |
| Weekend | 是否周末 | 时间特征 |
| Revenue | 是否购买 | 预测标签 |

### 需要注意的问题

- `Revenue` 是标签，不能作为输入特征
- 数据类别不平衡，不能只看 Accuracy
- `PageValues` 可能与转化高度相关，需要讨论是否存在业务上的“信息泄漏”
- 这个数据集是会话级，不是用户级，不适合直接做 RFM

## 4. 为什么不用单一数据集

单一数据集很难同时满足所有学习目标：

- Online Retail 有交易明细，适合交易分析、RFM、关联规则，但没有浏览行为和明确购买预测标签
- Online Shoppers 有访问行为和购买标签，适合分类预测，但没有订单明细和商品明细

所以本项目采用“双数据集策略”：

- 用 Online Retail 学业务分析和数据挖掘
- 用 Online Shoppers 学机器学习分类预测

## 5. 数据下载建议

优先方式：使用 UCI 页面手动下载。

也可以后续用 Python 的 `ucimlrepo` 包下载：

```python
from ucimlrepo import fetch_ucirepo

online_retail = fetch_ucirepo(id=352)
online_shoppers = fetch_ucirepo(id=468)
```

原始数据建议放在：

```text
data/raw/
```

清洗后的数据建议放在：

```text
data/processed/
```

## 6. 第一版结论

最合适的项目主题是：

> 电商交易数据分析、用户价值分群、商品关联规则挖掘与购买意向预测。

它的优点是：

- 场景真实
- 数据公开
- 难度适中
- 能做出完整作品集
- 可以逐步深入，不需要一开始就掌握所有技术
