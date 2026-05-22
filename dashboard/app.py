from pathlib import Path

import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parents[1]
REPORTS_DIR = ROOT / "reports"
TABLES_DIR = REPORTS_DIR / "tables"
FIGURES_DIR = REPORTS_DIR / "figures"


st.set_page_config(
    page_title="DAproject Dashboard",
    layout="wide",
)


@st.cache_data
def load_tables() -> dict[str, pd.DataFrame]:
    return {
        "monthly_sales": pd.read_csv(TABLES_DIR / "monthly_sales.csv"),
        "top_country_sales": pd.read_csv(TABLES_DIR / "top_country_sales.csv"),
        "top_product_sales": pd.read_csv(TABLES_DIR / "top_product_sales.csv"),
        "rfm_segment_summary": pd.read_csv(TABLES_DIR / "rfm_segment_summary.csv"),
        "association_rules": pd.read_csv(TABLES_DIR / "association_rules.csv"),
        "model_metrics": pd.read_csv(TABLES_DIR / "purchase_model_metrics.csv"),
        "feature_importance": pd.read_csv(TABLES_DIR / "purchase_feature_importance.csv"),
        "visitor_conversion": pd.read_csv(TABLES_DIR / "visitor_conversion.csv"),
    }


def money(value: float) -> str:
    return f"{value:,.2f}"


def pct(value: float) -> str:
    return f"{value:.2%}"


tables = load_tables()

st.title("DAproject 电商数据分析与数据挖掘看板")

tabs = st.tabs(["总览", "销售分析", "用户分群", "商品关联", "购买预测"])

with tabs[0]:
    monthly_sales = tables["monthly_sales"]
    rfm = tables["rfm_segment_summary"]
    metrics = tables["model_metrics"]

    total_sales = monthly_sales["total_sales"].sum()
    total_orders = monthly_sales["orders"].sum()
    avg_order_value = total_sales / total_orders
    core_segment = rfm.sort_values("total_monetary", ascending=False).iloc[0]
    best_model = metrics.sort_values("roc_auc", ascending=False).iloc[0]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("总销售额", money(total_sales))
    c2.metric("订单数", f"{int(total_orders):,}")
    c3.metric("平均订单金额", money(avg_order_value))
    c4.metric("最佳模型 ROC-AUC", f"{best_model['roc_auc']:.4f}")

    c5, c6 = st.columns(2)
    with c5:
        st.subheader("核心高价值客户贡献")
        st.metric("客户数", f"{int(core_segment['customers']):,}")
        st.metric("销售贡献占比", pct(core_segment["monetary_rate"]))
    with c6:
        st.subheader("项目产出")
        st.write("已完成数据获取、质量检查、清洗、EDA、RFM、关联规则和购买预测模型。")
        st.write("当前 Dashboard 用于集中展示关键业务指标和模型结果。")

with tabs[1]:
    st.subheader("月度销售趋势")
    st.line_chart(
        tables["monthly_sales"].set_index("InvoiceMonth")[["total_sales", "orders"]],
        use_container_width=True,
    )

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("国家销售额 Top 10")
        st.dataframe(tables["top_country_sales"], use_container_width=True, hide_index=True)
    with c2:
        st.subheader("商品销售额 Top 10")
        st.dataframe(
            tables["top_product_sales"][["StockCode", "Description", "total_sales", "quantity", "orders"]],
            use_container_width=True,
            hide_index=True,
        )

with tabs[2]:
    st.subheader("RFM 用户分群")
    st.image(str(FIGURES_DIR / "rfm_segment_sales.png"), use_container_width=True)
    st.dataframe(tables["rfm_segment_summary"], use_container_width=True, hide_index=True)

with tabs[3]:
    st.subheader("商品关联规则")
    rules = tables["association_rules"].copy()
    display_rules = rules[
        ["if_bought", "also_bought", "support", "confidence", "lift"]
    ].head(20)
    st.dataframe(display_rules, use_container_width=True, hide_index=True)
    st.caption("解释：confidence 表示买了前项商品后也买后项商品的比例；lift 大于 1 表示关联强于随机水平。")

with tabs[4]:
    st.subheader("购买意向预测模型")
    st.dataframe(tables["model_metrics"], use_container_width=True, hide_index=True)

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("特征重要性 Top 15")
        st.bar_chart(
            tables["feature_importance"].head(15).set_index("feature")["importance"],
            use_container_width=True,
        )
    with c2:
        st.subheader("访客类型转化率")
        visitor_conversion = tables["visitor_conversion"].set_index("VisitorType")["conversion_rate"]
        st.bar_chart(visitor_conversion, use_container_width=True)

    st.caption("注意：特征重要性说明模型依赖哪些字段，不等于因果关系。")
