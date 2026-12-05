from pathlib import Path

import pandas as pd
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier


ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = ROOT / "data" / "processed"
REPORTS_DIR = ROOT / "reports"
TABLES_DIR = REPORTS_DIR / "tables"


TARGET = "Revenue"
RANDOM_STATE = 42


def load_data() -> pd.DataFrame:
    return pd.read_csv(PROCESSED_DIR / "shoppers_clean.csv")


def split_features_target(data: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    x = data.drop(columns=[TARGET])
    y = data[TARGET].astype(bool)
    return x, y


def build_preprocessor(x: pd.DataFrame) -> ColumnTransformer:
    categorical_features = ["Month", "VisitorType", "Weekend"]
    numeric_features = [column for column in x.columns if column not in categorical_features]

    return ColumnTransformer(
        transformers=[
            ("numeric", StandardScaler(), numeric_features),
            ("categorical", OneHotEncoder(handle_unknown="ignore"), categorical_features),
        ]
    )


def build_models(preprocessor: ColumnTransformer) -> dict[str, Pipeline]:
    return {
        "Logistic Regression": Pipeline(
            steps=[
                ("preprocess", clone(preprocessor)),
                (
                    "model",
                    LogisticRegression(
                        max_iter=1000,
                        class_weight="balanced",
                        random_state=RANDOM_STATE,
                    ),
                ),
            ]
        ),
        "Decision Tree": Pipeline(
            steps=[
                ("preprocess", clone(preprocessor)),
                (
                    "model",
                    DecisionTreeClassifier(
                        max_depth=6,
                        class_weight="balanced",
                        random_state=RANDOM_STATE,
                    ),
                ),
            ]
        ),
        "Random Forest": Pipeline(
            steps=[
                ("preprocess", clone(preprocessor)),
                (
                    "model",
                    RandomForestClassifier(
                        n_estimators=200,
                        max_depth=10,
                        class_weight="balanced",
                        random_state=RANDOM_STATE,
                        n_jobs=-1,
                    ),
                ),
            ]
        ),
    }


def evaluate_model(model: Pipeline, x_test: pd.DataFrame, y_test: pd.Series) -> dict:
    y_pred = model.predict(x_test)
    y_proba = model.predict_proba(x_test)[:, 1]
    tn, fp, fn, tp = confusion_matrix(y_test, y_pred).ravel()
    return {
        "accuracy": accuracy_score(y_test, y_pred),
        "precision": precision_score(y_test, y_pred, zero_division=0),
        "recall": recall_score(y_test, y_pred, zero_division=0),
        "f1": f1_score(y_test, y_pred, zero_division=0),
        "roc_auc": roc_auc_score(y_test, y_proba),
        "average_precision": average_precision_score(y_test, y_proba),
        "true_negative": tn,
        "false_positive": fp,
        "false_negative": fn,
        "true_positive": tp,
    }


def get_feature_names(model: Pipeline, x: pd.DataFrame) -> list[str]:
    preprocessor = model.named_steps["preprocess"]
    categorical_features = ["Month", "VisitorType", "Weekend"]
    numeric_features = [column for column in x.columns if column not in categorical_features]
    categorical_names = (
        preprocessor.named_transformers_["categorical"]
        .get_feature_names_out(categorical_features)
        .tolist()
    )
    return numeric_features + categorical_names


def export_feature_importance(model: Pipeline, x: pd.DataFrame) -> pd.DataFrame:
    feature_names = get_feature_names(model, x)
    estimator = model.named_steps["model"]
    importances = estimator.feature_importances_
    result = pd.DataFrame({"feature": feature_names, "importance": importances})
    return result.sort_values("importance", ascending=False)


def write_report(metrics: pd.DataFrame, baseline_accuracy: float, best_model_name: str) -> None:
    best = metrics.loc[metrics["model"] == best_model_name].iloc[0]
    report = f"""# 购买意向预测模型报告 v1

日期：2026-05-22

## 1. 这一步解决什么问题

本阶段要回答：

```text
能否根据一次访问会话的行为特征，预测用户最后是否购买？
```

注意：这里预测的是“是否购买”，不是预测“买什么商品”。

## 2. 使用的数据

输入文件：

```text
data/processed/shoppers_clean.csv
```

标签字段：

```text
Revenue
```

`Revenue=True` 表示这个访问会话最终产生购买。

## 3. 为什么不能只看 Accuracy

这个数据集中，大多数会话没有购买。未购买占比约：

```text
{baseline_accuracy:.2%}
```

如果模型永远预测“不购买”，也能得到接近这个比例的准确率。但这种模型找不出真正会购买的人，所以业务价值很低。

因此本项目重点看：

| 指标 | 中文理解 |
|---|---|
| Precision | 预测会买的人里面，有多少真的买了 |
| Recall | 真正会买的人里面，模型找出来了多少 |
| F1 | Precision 和 Recall 的平衡 |
| ROC-AUC | 模型区分购买和未购买的能力 |
| Average precision | 汇总各个阈值下的精确率和召回率，便于评估稀少的购买事件 |

## 4. 模型对比

模型评估结果见：

```text
reports/tables/purchase_model_metrics.csv
```

本次综合选择的模型：

```text
{best_model_name}
```

该模型结果：

| 指标 | 数值 |
|---|---:|
| Accuracy | {best["accuracy"]:.4f} |
| Precision | {best["precision"]:.4f} |
| Recall | {best["recall"]:.4f} |
| F1 | {best["f1"]:.4f} |
| ROC-AUC | {best["roc_auc"]:.4f} |
| Average precision | {best["average_precision"]:.4f} |

混淆矩阵：

| 类型 | 数量 |
|---|---:|
| True Negative，正确预测未购买 | {int(best["true_negative"])} |
| False Positive，误判为购买 | {int(best["false_positive"])} |
| False Negative，漏掉真实购买 | {int(best["false_negative"])} |
| True Positive，正确预测购买 | {int(best["true_positive"])} |

## 5. 特征重要性

随机森林特征重要性见：

```text
reports/tables/purchase_feature_importance.csv
```

特征重要性用于观察模型主要依赖哪些字段做判断。它能帮助解释模型，但不能直接证明因果关系。

## 6. 技术边界

这个模型只能基于访问会话字段预测购买概率，不能解释完整购买原因。

它无法回答：

- 用户为什么喜欢某个商品
- 广告是否带来购买
- 优惠券是否有效
- 商品价格是否合理

如果企业实战要进一步提升模型，需要补充：

- 用户历史购买记录
- 商品信息
- 营销渠道
- 优惠券使用
- 广告触达
- 搜索和加购行为

## 7. 下一步

下一步可以做 Streamlit Dashboard，把销售分析、RFM、关联规则和模型结果整合成一个可展示页面。
"""
    (REPORTS_DIR / "purchase_prediction_report.md").write_text(report, encoding="utf-8")


def main() -> None:
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    data = load_data()
    x, y = split_features_target(data)
    x_train, x_test, y_train, y_test = train_test_split(
        x,
        y,
        test_size=0.2,
        random_state=RANDOM_STATE,
        stratify=y,
    )

    preprocessor = build_preprocessor(x_train)
    models = build_models(preprocessor)

    rows = []
    fitted_models = {}
    for name, model in models.items():
        model.fit(x_train, y_train)
        fitted_models[name] = model
        rows.append({"model": name, **evaluate_model(model, x_test, y_test)})

    metrics = pd.DataFrame(rows).sort_values("roc_auc", ascending=False)
    metrics.to_csv(TABLES_DIR / "purchase_model_metrics.csv", index=False)

    rf_importance = export_feature_importance(fitted_models["Random Forest"], x_train)
    rf_importance.to_csv(TABLES_DIR / "purchase_feature_importance.csv", index=False)

    baseline_accuracy = 1 - y_test.mean()
    best_model_name = metrics.iloc[0]["model"]
    write_report(metrics, baseline_accuracy, best_model_name)

    print(f"train rows: {len(x_train):,}")
    print(f"test rows: {len(x_test):,}")
    print(f"baseline not-purchase accuracy: {baseline_accuracy:.4f}")
    print(metrics.to_string(index=False))
    print(f"metrics -> {TABLES_DIR / 'purchase_model_metrics.csv'}")
    print(f"feature importance -> {TABLES_DIR / 'purchase_feature_importance.csv'}")
    print(f"report -> {REPORTS_DIR / 'purchase_prediction_report.md'}")


if __name__ == "__main__":
    main()
