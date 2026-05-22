# 下一步执行清单

## 第一步：安装依赖

在 `DAproject` 目录执行：

```bash
python3 -m pip install -r requirements.txt
```

如果你后续想更规范，可以再建立虚拟环境。第一阶段先跑通项目即可。

## 第二步：下载公开数据

在 `DAproject` 目录执行：

```bash
python3 src/download_data.py
```

脚本会尝试通过 UCI 官方 Python 接口下载：

- Online Retail，保存为 `data/raw/online_retail.csv`
- Online Shoppers，保存为 `data/raw/online_shoppers.csv`

如果接口下载失败，就从 UCI 页面手动下载并放到 `data/raw/`：

- https://archive.ics.uci.edu/dataset/352/online%2Bretail
- https://archive.ics.uci.edu/dataset/468/online%2Bshoppers%2Bpurchasing%2Bintention%2Bdataset

## 第三步：做第一版数据检查

要回答：

1. 每个数据集有多少行、多少列？
2. 每列的数据类型是什么？
3. 哪些列有缺失值？
4. 哪些列有异常值？
5. 哪些列可以作为分析维度？
6. 哪些列可以作为建模特征？
7. 哪一列是预测标签？

## 第四步：写数据质量报告

报告保存到：

```text
reports/data_quality_report.md
```

报告至少包括：

- 数据来源
- 数据规模
- 字段解释
- 缺失值情况
- 重复值情况
- 异常值情况
- 清洗策略
- 清洗前后行数变化
