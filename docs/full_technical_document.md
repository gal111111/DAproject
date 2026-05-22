# DAproject 全流程技术文档

## 1. 项目概述

本项目是一个数据分析与数据挖掘综合实战项目，主题为：

> 基于公开电商数据集的交易分析、用户价值分群、商品关联规则挖掘与购买意向预测。

注意：本项目使用两个公开数据集，它们都属于电商/在线购物场景，但不是同一家公司、不是同一批用户，也不能通过用户 ID 或订单 ID 直接关联。

两个数据集的分工是：

| 数据集 | 作用 | 主要任务 |
|---|---|---|
| Online Retail | 订单交易分析 | 销售分析、商品分析、RFM、关联规则 |
| Online Shoppers | 访问转化预测 | 购买意向预测、分类模型、特征解释 |

## 2. 技术路线

完整流程：

```text
项目定义
-> 数据获取
-> 数据理解
-> 数据质量检查
-> 数据清洗
-> 探索性数据分析
-> 用户分群
-> 关联规则挖掘
-> 购买预测建模
-> Dashboard 展示
-> 最终报告与复盘
```

## 3. 项目结构

```text
DAproject/
├── data/
│   ├── raw/
│   └── processed/
├── docs/
├── notebooks/
├── reports/
├── src/
├── dashboard/
├── README.md
└── requirements.txt
```

目录含义：

| 目录 | 作用 |
|---|---|
| `data/raw/` | 原始数据，不直接修改 |
| `data/processed/` | 清洗后的可分析数据 |
| `docs/` | 技术文档、方案文档 |
| `reports/` | 数据报告、分析报告、复盘 |
| `src/` | 可复用 Python 脚本 |
| `notebooks/` | 分析过程 Notebook |
| `dashboard/` | Streamlit 看板 |

## 4. 数据获取

原始数据文件：

| 文件 | 行数 | 列数 |
|---|---:|---:|
| `Online Retail.xlsx` | 541,909 | 8 |
| `online_shoppers_intention.csv` | 12,330 | 18 |

数据下载脚本：

```text
src/download_data.py
```

本项目已实际下载并验证两个数据集可以被 pandas 正常读取。

## 5. 数据理解

### 5.1 Online Retail

核心字段：

| 字段 | 业务含义 | 技术用途 |
|---|---|---|
| InvoiceNo | 订单号 | 识别订单、取消订单 |
| StockCode | 商品编码 | 商品分析、关联规则 |
| Description | 商品名称 | 商品解释 |
| Quantity | 商品数量 | 销量、销售额 |
| InvoiceDate | 下单时间 | 时间趋势、RFM |
| UnitPrice | 单价 | 销售额 |
| CustomerID | 客户 ID | 用户分析、RFM |
| Country | 国家 | 地域分析 |

### 5.2 Online Shoppers

核心字段：

| 字段 | 业务含义 | 技术用途 |
|---|---|---|
| ProductRelated | 商品页访问数量 | 行为特征 |
| ProductRelated_Duration | 商品页停留时间 | 行为强度 |
| BounceRates | 跳出率 | 流失信号 |
| ExitRates | 退出率 | 流失信号 |
| PageValues | 页面价值 | 转化相关特征 |
| VisitorType | 访客类型 | 用户类型 |
| Weekend | 是否周末 | 时间特征 |
| Revenue | 是否购买 | 预测标签 |

## 6. 数据质量检查

数据质量检查回答的问题：

1. 数据能否读取？
2. 数据规模是否合理？
3. 是否有缺失值？
4. 是否有重复值？
5. 是否存在异常或特殊业务记录？
6. 标签分布是否均衡？

### 6.1 Online Retail 质量问题

| 问题 | 数量 | 处理思路 |
|---|---:|---|
| `Description` 缺失 | 1,454 | 商品展示时注意 |
| `CustomerID` 缺失 | 135,080 | 用户分析/RFM 中删除 |
| 完全重复行 | 5,268 | 后续对比是否影响销售额 |
| 取消订单 | 9,288 | 正向销售分析中排除 |
| 负数量 | 10,624 | 正向销售分析中排除 |
| 非正价格 | 2,517 | 正向销售分析中排除 |

### 6.2 Online Shoppers 质量问题

| 问题 | 数量 | 处理思路 |
|---|---:|---|
| 缺失值 | 0 | 无需处理 |
| 完全重复行 | 125 | 建模前删除 |
| 购买样本占比 | 15.5% | 不能只看 Accuracy |

## 7. 数据清洗

数据清洗脚本：

```text
src/data_cleaning.py
```

清洗输出：

```text
data/processed/retail_sales_clean.csv
data/processed/retail_customer_clean.csv
data/processed/shoppers_clean.csv
data/processed/cleaning_summary.csv
```

### 7.1 `retail_sales_clean.csv`

用途：

- 销售趋势分析
- 商品销售分析
- 国家销售分析

清洗逻辑：

1. `InvoiceNo` 转成字符串
2. `InvoiceDate` 转成时间类型
3. 排除 `InvoiceNo` 以 `C` 开头的取消订单
4. 保留 `Quantity > 0`
5. 保留 `UnitPrice > 0`
6. 新增 `TotalAmount = Quantity * UnitPrice`
7. 新增日期辅助字段：`InvoiceDateOnly`、`InvoiceMonth`、`InvoiceHour`

技术原理：

销售分析只应该统计正向有效销售记录。取消订单、负数量、非正价格会扭曲销售额，所以第一版先从正向销售分析中排除。

### 7.2 `retail_customer_clean.csv`

用途：

- 用户分析
- 复购分析
- RFM 用户分群

清洗逻辑：

1. 基于 `retail_sales_clean.csv`
2. 删除 `CustomerID` 缺失记录
3. 将 `CustomerID` 转成字符串

技术原理：

RFM 的分析对象是客户。如果没有 `CustomerID`，就无法知道某笔交易属于哪个客户，因此不能用于用户分群。

### 7.3 `shoppers_clean.csv`

用途：

- 购买意向预测
- 分类模型训练

清洗逻辑：

1. 删除完全重复记录
2. 将 `Revenue` 转成布尔类型
3. 将 `Weekend` 转成布尔类型

技术原理：

建模数据中完全重复记录可能让模型过度记住样本。删除重复记录可以减少训练偏差。`Revenue` 是标签，只能作为预测目标，不能作为输入特征。

## 8. 探索性数据分析

EDA 要解决的问题：

1. 销售额随月份如何变化？
2. 订单量随月份如何变化？
3. 哪些国家贡献销售额最高？
4. 哪些商品销量最高？
5. 哪些用户消费最多？
6. 用户购买频次如何分布？

常用指标：

| 指标 | 计算方法 |
|---|---|
| 销售额 | `sum(TotalAmount)` |
| 订单数 | `nunique(InvoiceNo)` |
| 客户数 | `nunique(CustomerID)` |
| 商品数 | `nunique(StockCode)` |
| 客单价 | `销售额 / 订单数` |

技术原理：

EDA 不是为了画很多图，而是通过图表建立对业务的直觉。每张图都应该对应一个明确问题。

## 9. RFM 用户分群

RFM 指标：

| 指标 | 含义 |
|---|---|
| Recency | 最近一次购买距分析日的天数 |
| Frequency | 购买频率 |
| Monetary | 消费总金额 |

计算逻辑：

```text
Recency = 分析日期 - 用户最近购买日期
Frequency = 用户订单数
Monetary = 用户消费总金额
```

技术原理：

RFM 是业务规则模型，不是机器学习模型。它的价值在于解释性强，适合回答“谁是高价值用户，谁可能流失”。

本项目已生成：

| 文件 | 内容 |
|---|---|
| `src/rfm_analysis.py` | RFM 计算脚本 |
| `data/processed/retail_rfm_segments.csv` | 客户级 RFM 分群结果 |
| `reports/tables/rfm_segment_summary.csv` | 分群统计汇总 |
| `reports/tables/top_rfm_customers.csv` | RFM 排名前 20 客户 |
| `reports/figures/rfm_segment_sales.png` | 分群销售贡献图 |
| `reports/rfm_report.md` | RFM 分析报告 |

第一版关键发现：

- 核心高价值客户有 977 人，占客户数约 22.5%
- 核心高价值客户贡献销售额约 5,981,632.75，占总客户消费约 67.1%
- 这说明客户价值明显集中，后续可以围绕高价值客户维护和流失风险客户唤回设计运营动作

## 10. 关联规则挖掘

使用数据：

```text
retail_customer_clean.csv
```

目标：

> 找出经常一起购买的商品组合。

核心指标：

| 指标 | 含义 |
|---|---|
| Support | 商品组合在所有订单中出现的比例 |
| Confidence | 买了 A 的订单中也买 B 的比例 |
| Lift | A 和 B 同时出现是否高于随机水平 |

技术原理：

高频商品不等于强关联。Lift 可以帮助判断商品之间是否真的存在超过随机水平的关系。

本项目已生成：

| 文件 | 内容 |
|---|---|
| `src/association_rules_analysis.py` | 关联规则挖掘脚本 |
| `reports/tables/frequent_itemsets.csv` | 频繁项集结果 |
| `reports/tables/association_rules.csv` | 商品关联规则结果 |
| `reports/association_rules_report.md` | 关联规则分析报告 |

第一版关键发现：

- 用于挖掘的订单-商品矩阵规模为 18,231 个订单 x 1,387 个商品
- 挖出 481 个频繁项集
- 输出 50 条关联规则
- 示例规则：购买 `WOODEN HEART CHRISTMAS SCANDINAVIAN` 的订单，也购买 `WOODEN STAR CHRISTMAS SCANDINAVIAN` 的置信度约 68.90%，提升度约 29.01

## 11. 购买意向预测

使用数据：

```text
shoppers_clean.csv
```

标签：

```text
Revenue
```

特征：

- 页面访问数量
- 页面停留时间
- 跳出率
- 退出率
- 页面价值
- 月份
- 访客类型
- 是否周末
- 流量来源

模型：

- Logistic Regression
- Decision Tree
- Random Forest

评估指标：

| 指标 | 关注点 |
|---|---|
| Accuracy | 总体预测正确率 |
| Precision | 预测会购买的人里，真正购买的比例 |
| Recall | 真正购买的人里，被模型找出来的比例 |
| F1 | Precision 和 Recall 的平衡 |
| ROC-AUC | 区分购买和未购买的能力 |

技术原理：

购买样本只有约 15.5%，属于类别不平衡问题。不能只看 Accuracy，否则“永远预测不购买”的模型也会看起来不错。

本项目已生成：

| 文件 | 内容 |
|---|---|
| `src/purchase_prediction.py` | 购买预测建模脚本 |
| `reports/tables/purchase_model_metrics.csv` | 模型评估结果 |
| `reports/tables/purchase_feature_importance.csv` | 随机森林特征重要性 |
| `reports/purchase_prediction_report.md` | 购买预测模型报告 |

第一版关键发现：

- Random Forest 综合表现最好
- Accuracy 约 0.8783
- Precision 约 0.5838
- Recall 约 0.7749
- F1 约 0.6659
- ROC-AUC 约 0.9298
- `PageValues` 是最重要特征，但特征重要性不等于因果关系

## 12. Dashboard

计划使用：

```text
Streamlit
```

页面设计：

1. 项目总览
2. 销售趋势
3. 商品分析
4. 用户分群
5. 商品关联规则
6. 购买预测

技术原理：

Dashboard 的目标不是展示所有过程，而是让别人快速理解核心结论和业务建议。

本项目已生成：

| 文件 | 内容 |
|---|---|
| `dashboard/app.py` | Streamlit 看板入口 |
| `reports/dashboard_report.md` | Dashboard 说明报告 |

运行方式：

```bash
.venv/bin/streamlit run dashboard/app.py
```

当前页面：

- 总览
- 销售分析
- 用户分群
- 商品关联
- 购买预测

## 13. AI 赋能方式

AI 在本项目中的作用：

| 阶段 | AI 可以做什么 | 你必须掌握什么 |
|---|---|---|
| 项目定义 | 拆解任务、写方案 | 业务问题 |
| 数据理解 | 解释字段 | 字段含义 |
| 数据清洗 | 写脚本、查错误 | 为什么删、为什么留 |
| EDA | 生成图表代码 | 图表解释 |
| RFM | 写计算逻辑 | R/F/M 的业务意义 |
| 关联规则 | 跑 Apriori | Support/Confidence/Lift |
| 建模 | 搭建训练流程 | 标签、特征、评估指标 |
| 报告 | 整理文字 | 结论是否可信 |

核心原则：

> AI 可以加速实现，但你要负责理解和判断。

## 14. 后续交付物

后续将继续补充：

1. 数据清洗报告
2. EDA Notebook
3. RFM 分群结果
4. 关联规则结果
5. 购买预测模型报告
6. Streamlit Dashboard
7. 最终项目复盘报告
