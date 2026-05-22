# 学习日志

## Day 1

日期：2026-05-22

今天目标：

- 建立项目目录
- 明确项目主题
- 选择公开数据集
- 写第一版项目文档

完成内容：

- 创建 `DAproject` 项目结构
- 确定项目主题为电商交易分析、用户分群、关联规则与购买预测
- 初步选择 UCI Online Retail 和 UCI Online Shoppers 两个公开数据集

我理解了什么：

- 数据分析项目要先定义问题，再写代码
- 交易数据适合做 RFM 和关联规则
- 会话行为数据适合做购买预测

AI 帮我做了什么：

- 搭建项目文档结构
- 对比公开数据集
- 编写项目计划和 AI 协作流程

我验证了什么：

- 主数据集和辅助数据集均来自 UCI Machine Learning Repository
- 两个数据集都属于电商或在线购物业务场景

我还不懂什么：

- 数据下载后每个字段的实际分布
- 清洗时哪些异常值应该删除，哪些应该保留

下一步：

- 下载数据到 `data/raw/`
- 读取数据并输出字段、行数、缺失值、重复值
- 编写第一版数据质量报告

## Day 1 更新

完成内容：

- 已下载两个公开数据集到 `data/raw/`
- 已完成第一轮数据质量检查
- 已生成 `reports/data_quality_report.md`

关键发现：

- Online Retail 有 541,909 行、8 列
- Online Retail 中 `CustomerID` 缺失 135,080 条，后续用户分析需要处理
- Online Retail 中有取消订单、负数量、非正价格，需要区分业务含义
- Online Shoppers 有 12,330 行、18 列，无缺失值
- Online Shoppers 的购买样本占比约 15.5%，属于类别不平衡问题

下一步：

- 编写清洗脚本 `src/data_cleaning.py`
- 生成 `data/processed/` 下的清洗版本数据

## Day 1 清洗阶段更新

完成内容：

- 已编写 `src/data_cleaning.py`
- 已生成三个清洗后的数据文件
- 已生成 `reports/data_cleaning_report.md`
- 已生成 `docs/full_technical_document.md`

清洗结果：

- `retail_sales_clean.csv`：541,909 行 -> 530,104 行
- `retail_customer_clean.csv`：541,909 行 -> 397,884 行
- `shoppers_clean.csv`：12,330 行 -> 12,205 行

我理解的新概念：

- 同一份原始数据可以根据不同任务生成不同清洗版本
- 用户分析必须有客户 ID
- 建模数据中重复样本可能影响模型评估

下一步：

- 做 EDA 探索性数据分析
- 生成第一批统计结果和图表

## Day 1 EDA 阶段更新

完成内容：

- 已编写 `src/eda_analysis.py`
- 已生成 `reports/eda_report.md`
- 已生成 EDA 统计表到 `reports/tables/`
- 已生成 EDA 图表到 `reports/figures/`

关键发现：

- 清洗后的销售数据总销售额约 10,666,684.54
- 清洗后的销售订单数为 19,962
- 平均订单金额约 534.35
- 有效客户数为 4,338
- 客户平均消费约 2,054.27，但中位数只有 674.49，说明客户消费可能明显不均衡
- Online Shoppers 清洗后转化率约 15.63%
- 新访客转化率约 24.93%，高于老访客约 14.09%

我理解的新概念：

- EDA 是为了建立业务直觉，不是为了堆图表
- 平均数和中位数要一起看，否则可能被大客户影响
- 转化率可以按访客类型、周末等维度拆开看

下一步：

- 阅读 EDA 图表和统计表，写业务发现
- 进入 RFM 用户分群

## Day 1 RFM 阶段更新

完成内容：

- 已编写 `src/rfm_analysis.py`
- 已生成 `data/processed/retail_rfm_segments.csv`
- 已生成 `reports/tables/rfm_segment_summary.csv`
- 已生成 `reports/tables/top_rfm_customers.csv`
- 已生成 `reports/figures/rfm_segment_sales.png`
- 已生成 `reports/rfm_report.md`

关键发现：

- 总有效客户数为 4,338
- 核心高价值客户有 977 人，占客户数约 22.5%
- 核心高价值客户贡献销售额约 5,981,632.75，占总客户消费约 67.1%
- 低活跃低价值客户有 947 人，占客户数约 21.8%，但销售贡献只有约 2.8%

我理解的新概念：

- RFM 用最近购买、购买频率、消费金额三个指标刻画客户价值
- R 分数越高代表越近期购买，F/M 分数越高代表越频繁、越高消费
- RFM 是业务规则模型，不是机器学习模型，优点是容易解释

下一步：

- 做商品关联规则挖掘
- 回答“哪些商品经常一起被购买”

## Day 1 关联规则阶段更新

完成内容：

- 已编写 `src/association_rules_analysis.py`
- 已生成 `reports/tables/frequent_itemsets.csv`
- 已生成 `reports/tables/association_rules.csv`
- 已生成 `reports/association_rules_report.md`

关键发现：

- 用于挖掘的订单-商品矩阵规模为 18,231 个订单 x 1,387 个商品
- 挖出 481 个频繁项集
- 输出 50 条关联规则
- 示例规则：购买 `WOODEN HEART CHRISTMAS SCANDINAVIAN` 的订单，也购买 `WOODEN STAR CHRISTMAS SCANDINAVIAN` 的置信度约 68.90%，提升度约 29.01

我理解的新概念：

- Support 是商品组合在所有订单中出现的比例
- Confidence 是买了 A 的订单中也买 B 的比例
- Lift 用来判断 A 和 B 的共同出现是否高于随机水平

下一步：

- 做购买意向预测模型
- 理解分类模型和评估指标

## Day 1 购买预测阶段更新

完成内容：

- 已编写 `src/purchase_prediction.py`
- 已训练 Logistic Regression、Decision Tree、Random Forest 三个模型
- 已生成 `reports/tables/purchase_model_metrics.csv`
- 已生成 `reports/tables/purchase_feature_importance.csv`
- 已生成 `reports/purchase_prediction_report.md`

关键发现：

- 数据中未购买会话占比约 84.37%，不能只看 Accuracy
- Random Forest 综合表现最好
- Random Forest 的 Accuracy 约 0.8783
- Random Forest 的 Recall 约 0.7749，说明能找出约 77.5% 的真实购买会话
- Random Forest 的 ROC-AUC 约 0.9298，说明区分购买/未购买的能力较强
- `PageValues` 是模型中最重要的特征，但这不直接代表因果关系

我理解的新概念：

- Accuracy 是整体预测正确率，但类别不平衡时容易误导
- Precision 是预测会买的人里有多少真的买
- Recall 是真正会买的人里模型找出来多少
- ROC-AUC 是模型区分正负样本的能力

下一步：

- 做 Streamlit Dashboard
- 整合销售、RFM、关联规则和模型结果

## Day 1 Dashboard 阶段更新

完成内容：

- 已编写 `dashboard/app.py`
- 已生成 `reports/dashboard_report.md`
- 已启动 Streamlit 服务
- 已确认服务返回 HTTP 200

Dashboard 地址：

```text
http://127.0.0.1:8501
```

页面内容：

- 总览
- 销售分析
- 用户分群
- 商品关联
- 购买预测

我理解的新概念：

- Dashboard 不是重新分析数据，而是集中展示关键结果
- 分析脚本和展示页面分开，项目结构更清晰
- 给别人看项目时，看板比单纯 CSV 和脚本更直观
