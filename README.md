# DAproject: 电商数据分析、数据挖掘与购买预测

这是一个基于公开电商数据集的完整数据分析项目，覆盖数据获取、数据质量检查、数据清洗、探索性分析、RFM 用户分群、商品关联规则挖掘、购买意向预测模型和 Streamlit Dashboard。

项目定位：

> 基于 UCI Online Retail 和 Online Shoppers 两个公开数据集，完成电商交易分析、客户价值分群、商品共购挖掘与购买意向预测。

注意：两个数据集都属于电商/在线购物场景，但不是同一家公司、不是同一批用户，不能直接关联。

## 项目亮点

- 使用 Python 和 pandas 处理 54 万+ 订单明细和 1.2 万+ 访问会话数据
- 设计并实现数据质量检查、清洗、指标构造和自动化分析脚本
- 基于 RFM 模型识别核心高价值客户和流失风险客户
- 使用 Apriori 关联规则挖掘商品共购关系
- 使用 scikit-learn 训练购买意向预测模型，并对比 Accuracy、Precision、Recall、F1、ROC-AUC
- 使用 Streamlit 搭建可展示 Dashboard
- 输出完整技术文档、阶段报告和简历描述

## 核心结果

| 模块 | 结果 |
|---|---|
| 销售分析 | 清洗后总销售额约 10,666,684.54，订单数 19,962 |
| 客户分析 | 有效客户数 4,338，客户消费中位数 674.49 |
| RFM 分群 | 核心高价值客户 977 人，占客户数约 22.5%，贡献约 67.1% 客户销售额 |
| 关联规则 | 挖出 481 个频繁项集，输出 50 条商品关联规则 |
| 购买预测 | Random Forest ROC-AUC 约 0.9298，Recall 约 0.7749 |

## 项目结构

```text
DAproject/
├── dashboard/
│   └── app.py
├── docs/
│   ├── full_technical_document.md
│   ├── dataset_selection.md
│   ├── project_plan.md
│   └── ai_workflow.md
├── reports/
│   ├── data_quality_report.md
│   ├── data_cleaning_report.md
│   ├── eda_report.md
│   ├── rfm_report.md
│   ├── association_rules_report.md
│   ├── purchase_prediction_report.md
│   ├── final_project_report.md
│   ├── resume_project_summary.md
│   ├── figures/
│   └── tables/
├── src/
│   ├── download_data.py
│   ├── data_cleaning.py
│   ├── eda_analysis.py
│   ├── rfm_analysis.py
│   ├── association_rules_analysis.py
│   └── purchase_prediction.py
├── requirements.txt
└── README.md
```

## 数据来源

主数据集：

- UCI Online Retail
- https://archive.ics.uci.edu/dataset/352/online%2Bretail

辅助数据集：

- UCI Online Shoppers Purchasing Intention Dataset
- https://archive.ics.uci.edu/dataset/468/online%2Bshoppers%2Bpurchasing%2Bintention%2Bdataset

由于原始数据和清洗后数据文件较大，仓库不直接提交 `data/raw/` 和 `data/processed/` 中的数据文件。可通过脚本或 UCI 页面重新下载。

## 快速开始

创建环境并安装依赖：

```bash
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
```

下载数据：

```bash
.venv/bin/python src/download_data.py
```

如果 UCI Python 接口不可用，可从 UCI 页面手动下载数据并放入 `data/raw/`。

运行完整分析流程：

```bash
.venv/bin/python src/data_cleaning.py
.venv/bin/python src/eda_analysis.py
.venv/bin/python src/rfm_analysis.py
.venv/bin/python src/association_rules_analysis.py
.venv/bin/python src/purchase_prediction.py
```

启动 Dashboard：

```bash
.venv/bin/streamlit run dashboard/app.py
```

打开：

```text
http://127.0.0.1:8501
```

## 技术栈

- Python
- pandas / numpy
- matplotlib / seaborn
- scikit-learn
- mlxtend
- Streamlit

## 关键文档

- [全流程技术文档](docs/full_technical_document.md)
- [数据质量报告](reports/data_quality_report.md)
- [数据清洗报告](reports/data_cleaning_report.md)
- [EDA 报告](reports/eda_report.md)
- [RFM 用户分群报告](reports/rfm_report.md)
- [商品关联规则报告](reports/association_rules_report.md)
- [购买预测模型报告](reports/purchase_prediction_report.md)
- [最终项目报告](reports/final_project_report.md)
- [简历项目描述](reports/resume_project_summary.md)

## 项目边界

本项目基于公开数据集，适合作为个人数据分析作品集项目。当前数据可以分析交易结果、客户价值、商品共购和访问转化预测，但不能直接分析利润、广告 ROI、真实用户购买动机、物流体验或客服影响，因为缺少成本、广告、物流、客服和完整用户画像数据。
