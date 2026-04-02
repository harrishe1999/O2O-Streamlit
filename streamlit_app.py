from __future__ import annotations

import os
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from pharmacy_o2o_streamlit.data_store import MemoryStore
from pharmacy_o2o_streamlit.insights import InsightService


st.set_page_config(
    page_title="中国连锁药房 O2O 高管分析平台",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded",
)


PERIOD_ORDER = {"q1": 1, "h1": 2, "q3": 3, "annual": 4}
PERIOD_LABELS = {"annual": "年度", "h1": "半年度", "q1": "Q1", "q3": "Q3"}
PERIOD_FAMILY_MAP = {"年度": ["annual"], "半年度": ["h1"], "季度": ["q1", "q3"]}
OVERVIEW_MODE_MAP = {"最新半年度": "h1", "最新年度": "annual", "最新季度": "q1"}
COMPARE_PERIOD_OPTIONS = [
    ("annual", "年度"),
    ("h1", "半年度"),
    ("q1", "Q1"),
    ("q3", "Q3"),
]
PERCENT_METRICS = {
    "gross_margin",
    "net_margin",
    "online_revenue_share",
    "o2o_revenue_share",
    "o2o_share_of_online",
    "active_member_ratio",
    "revenue_growth_yoy",
    "profit_growth_yoy",
    "operating_cashflow_margin",
    "direct_store_ratio",
    "franchise_store_ratio",
    "closure_pressure",
}
INTEGER_METRICS = {
    "store_count",
    "direct_store_count",
    "franchise_store_count",
    "new_store_count",
    "closed_store_count",
    "member_count",
    "active_member_count",
}
METRIC_OPTIONS = [
    ("revenue", "营业收入", "亿元"),
    ("net_profit", "归母净利润", "亿元"),
    ("online_revenue", "线上收入", "亿元"),
    ("o2o_revenue", "O2O收入", "亿元"),
    ("store_count", "门店总数", "家"),
    ("member_count", "会员数量", "万人"),
    ("active_member_ratio", "活跃会员占比", "%"),
    ("online_revenue_share", "线上收入占比", "%"),
    ("revenue_per_store", "单店产出", "百万元/店"),
    ("member_monetization", "会员货币化效率", "元/会员"),
    ("cash_conversion", "现金流质量", "x"),
    ("resilience_score", "经营韧性评分", "分"),
]


def inject_theme() -> None:
    st.markdown(
        """
        <style>
          :root {
            --bg: #efe4d6;
            --bg-soft: #f6efe5;
            --panel: rgba(255, 249, 242, .78);
            --ink: #13211d;
            --muted: #5f6f68;
            --line: rgba(19, 33, 29, .10);
            --accent: #17584e;
            --accent-strong: #0f4139;
            --warm: #b86f3d;
            --warm-soft: #ead2bb;
            --shadow: 0 18px 45px rgba(40, 55, 49, .08);
          }

          html, body, [data-testid="stAppViewContainer"] {
            background:
              radial-gradient(circle at top right, rgba(23, 88, 78, .18), transparent 24%),
              radial-gradient(circle at left 10%, rgba(184, 111, 61, .10), transparent 20%),
              linear-gradient(180deg, #f8f1e7 0%, #f1e7db 50%, #eee5d9 100%);
            color: var(--ink);
            font-family: "Avenir Next", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
          }

          h1, h2, h3, h4 {
            font-family: "Source Serif 4", "Georgia", "Songti SC", serif !important;
            color: var(--ink);
            letter-spacing: -.02em;
          }

          .block-container {
            padding-top: 1.2rem;
            padding-bottom: 2.5rem;
            max-width: 1400px;
          }

          [data-testid="stSidebar"] {
            background: linear-gradient(180deg, rgba(251, 244, 235, .98), rgba(244, 235, 225, .92));
            border-right: 1px solid var(--line);
          }

          [data-testid="stSidebar"] * {
            color: var(--ink);
          }

          [data-testid="stRadio"] > div,
          [data-testid="stHorizontalBlock"] {
            gap: .7rem;
          }

          .hero-shell {
            padding: 1.4rem 1.5rem;
            border: 1px solid rgba(19, 33, 29, .08);
            border-radius: 28px;
            background:
              linear-gradient(135deg, rgba(255, 250, 244, .92), rgba(239, 230, 216, .82)),
              linear-gradient(120deg, rgba(23, 88, 78, .10), transparent 58%);
            box-shadow: var(--shadow);
            overflow: hidden;
          }

          .hero-kicker {
            font-size: .8rem;
            text-transform: uppercase;
            letter-spacing: .14em;
            color: var(--accent);
            font-weight: 700;
            margin-bottom: .55rem;
          }

          .hero-title {
            font-size: 2rem;
            line-height: 1.05;
            margin: 0;
          }

          .hero-subtitle {
            margin-top: .55rem;
            color: var(--muted);
            max-width: 820px;
            font-size: .98rem;
          }

          .chip-row {
            display: flex;
            flex-wrap: wrap;
            gap: .45rem;
            margin-top: .85rem;
          }

          .chip {
            display: inline-flex;
            align-items: center;
            padding: .38rem .75rem;
            border-radius: 999px;
            background: rgba(255, 255, 255, .65);
            border: 1px solid rgba(19, 33, 29, .08);
            color: var(--ink);
            font-size: .82rem;
          }

          .metric-tile {
            padding: 1rem 1rem .95rem;
            border-radius: 22px;
            background: var(--panel);
            border: 1px solid rgba(19, 33, 29, .08);
            box-shadow: 0 10px 28px rgba(24, 38, 33, .05);
            min-height: 138px;
          }

          .metric-label {
            color: var(--muted);
            font-size: .84rem;
            margin-bottom: .55rem;
          }

          .metric-value {
            font-size: 1.75rem;
            font-family: "Source Serif 4", "Georgia", serif;
            line-height: 1;
            margin-bottom: .55rem;
          }

          .metric-helper {
            color: var(--muted);
            font-size: .82rem;
            line-height: 1.4;
          }

          .section-head {
            margin: .35rem 0 .8rem;
          }

          .section-kicker {
            font-size: .76rem;
            text-transform: uppercase;
            letter-spacing: .12em;
            color: var(--warm);
            font-weight: 700;
            margin-bottom: .15rem;
          }

          .section-title {
            font-size: 1.2rem;
            margin: 0;
          }

          .section-copy {
            color: var(--muted);
            margin-top: .22rem;
            font-size: .92rem;
          }

          .note-panel {
            padding: 1rem 1.05rem;
            border-radius: 22px;
            background: rgba(255, 248, 240, .72);
            border: 1px solid rgba(184, 111, 61, .14);
          }

          .note-title {
            font-weight: 700;
            margin-bottom: .4rem;
          }

          .mini-list {
            margin: 0;
            padding-left: 1rem;
            color: var(--ink);
          }

          .mini-list li {
            margin-bottom: .36rem;
          }

          .stDataFrame, .stTable {
            border-radius: 20px;
            overflow: hidden;
          }
        </style>
        """,
        unsafe_allow_html=True,
    )


@st.cache_resource
def get_store() -> MemoryStore:
    return MemoryStore.build()


def get_openai_config() -> tuple[str | None, str]:
    api_key = None
    model = "gpt-5-mini"
    try:
        api_key = st.secrets.get("OPENAI_API_KEY")
        model = st.secrets.get("OPENAI_MODEL", model)
    except Exception:
        pass
    api_key = api_key or os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", model)
    return api_key, model


def format_number(value: float | None, digits: int = 2) -> str:
    if value is None or pd.isna(value):
        return "--"
    return f"{value:,.{digits}f}"


def format_metric(value: float | None, unit: str, digits: int = 2) -> str:
    if value is None or pd.isna(value):
        return "--"
    if unit == "家":
        digits = 0
    return f"{format_number(value, digits)}{unit}"


def format_percent(value: float | None) -> str:
    if value is None or pd.isna(value):
        return "--"
    return f"{value:+.2f}%"


def format_plain_delta(metric_id: str, current: float | None, previous: float | None) -> str:
    if current is None or previous is None or pd.isna(current) or pd.isna(previous):
        return "无可比口径"
    diff = current - previous
    if metric_id in PERCENT_METRICS:
        return f"{diff:+.2f}pct"
    if metric_id in INTEGER_METRICS:
        return f"{diff:+,.0f}"
    return f"{diff:+.2f}"


def metric_value(snapshot: dict, metric_id: str) -> float | None:
    return snapshot["metric_map"].get(metric_id, snapshot["derived_map"].get(metric_id))


def render_page_header(title: str, subtitle: str, chips: list[str], kicker: str) -> None:
    chip_html = "".join(f"<span class='chip'>{item}</span>" for item in chips if item)
    st.markdown(
        f"""
        <div class="hero-shell">
          <div class="hero-kicker">{kicker}</div>
          <h1 class="hero-title">{title}</h1>
          <div class="hero-subtitle">{subtitle}</div>
          <div class="chip-row">{chip_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_header(title: str, subtitle: str, kicker: str | None = None) -> None:
    st.markdown(
        f"""
        <div class="section-head">
          {'<div class="section-kicker">' + kicker + '</div>' if kicker else ''}
          <div class="section-title">{title}</div>
          <div class="section-copy">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_metric_tiles(items: list[dict[str, str]]) -> None:
    columns = st.columns(len(items))
    for column, item in zip(columns, items):
        with column:
            st.markdown(
                f"""
                <div class="metric-tile">
                  <div class="metric-label">{item['label']}</div>
                  <div class="metric-value">{item['value']}</div>
                  <div class="metric-helper">{item['helper']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def chart_layout(figure: go.Figure, height: int = 380) -> go.Figure:
    figure.update_layout(
        height=height,
        margin={"l": 12, "r": 12, "t": 12, "b": 12},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(255,255,255,0)",
        font={"family": "Avenir Next, PingFang SC, sans-serif", "color": "#13211d"},
        hoverlabel={"bgcolor": "#fff9f2", "font_color": "#13211d"},
    )
    figure.update_xaxes(showgrid=False, zeroline=False)
    figure.update_yaxes(gridcolor="rgba(19,33,29,.09)", zeroline=False)
    return figure


def series_frame(detail: dict, metric_id: str, period_types: list[str]) -> pd.DataFrame:
    rows = []
    for snapshot in detail["period_snapshots"]:
        if snapshot["period_type"] not in period_types:
            continue
        value = metric_value(snapshot, metric_id)
        if value is None or pd.isna(value):
            continue
        rows.append(
            {
                "period_id": snapshot["period_id"],
                "label": snapshot["label"],
                "period_type": snapshot["period_type"],
                "fiscal_year": snapshot["fiscal_year"],
                "value": float(value),
            }
        )
    if not rows:
        return pd.DataFrame(columns=["period_id", "label", "period_type", "fiscal_year", "value"])
    frame = pd.DataFrame(rows)
    frame["period_order"] = frame["period_type"].map(PERIOD_ORDER)
    return frame.sort_values(["fiscal_year", "period_order"])


def snapshots_for_family(detail: dict, family: str) -> list[dict]:
    allowed = PERIOD_FAMILY_MAP[family]
    return [snapshot for snapshot in detail["period_snapshots"] if snapshot["period_type"] in allowed]


def previous_snapshot(detail: dict, current_snapshot: dict) -> dict | None:
    for snapshot in detail["period_snapshots"]:
        if snapshot["period_id"] == current_snapshot["period_id"]:
            continue
        if snapshot["period_type"] == current_snapshot["period_type"]:
            return snapshot
    return None


def build_dual_chart(bar_frame: pd.DataFrame, line_frame: pd.DataFrame, bar_name: str, line_name: str) -> go.Figure:
    figure = go.Figure()
    if not bar_frame.empty:
        figure.add_trace(go.Bar(x=bar_frame["label"], y=bar_frame["value"], name=bar_name, marker_color="#17584e"))
    if not line_frame.empty:
        figure.add_trace(
            go.Scatter(
                x=line_frame["label"],
                y=line_frame["value"],
                name=line_name,
                mode="lines+markers",
                yaxis="y2",
                line={"color": "#b86f3d", "width": 3},
            )
        )
    figure.update_layout(
        yaxis={"title": bar_name},
        yaxis2={"title": line_name, "overlaying": "y", "side": "right"},
        legend={"orientation": "h"},
    )
    return chart_layout(figure)


def build_financial_trend_chart(
    revenue_frame: pd.DataFrame,
    profit_frame: pd.DataFrame,
    profit_yoy_frame: pd.DataFrame,
) -> go.Figure:
    figure = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.16,
        row_heights=[0.62, 0.38],
    )
    if not revenue_frame.empty:
        figure.add_trace(
            go.Scatter(
                x=revenue_frame["label"],
                y=revenue_frame["value"],
                mode="lines+markers",
                name="营业收入",
                line={"color": "#17584e", "width": 3},
                marker={"size": 7},
                fill="tozeroy",
                fillcolor="rgba(23, 88, 78, .10)",
            )
        , row=1, col=1)
    if not profit_frame.empty:
        yoy_map = {}
        if not profit_yoy_frame.empty:
            yoy_map = {
                row["label"]: row["value"]
                for _, row in profit_yoy_frame.iterrows()
                if row["value"] is not None and not pd.isna(row["value"])
            }
        bar_text = []
        for _, row in profit_frame.iterrows():
            yoy_value = yoy_map.get(row["label"])
            if yoy_value is None:
                bar_text.append(f"{row['value']:.2f}")
            else:
                bar_text.append(f"{row['value']:.2f}<br>{yoy_value:+.1f}%")
        figure.add_trace(
            go.Bar(
                x=profit_frame["label"],
                y=profit_frame["value"],
                name="归母净利润",
                marker={"color": "rgba(184, 111, 61, .85)", "line": {"color": "#9f5b2e", "width": 1}},
                text=bar_text,
                textposition="outside",
                cliponaxis=False,
                textfont={"size": 12, "color": "#3f3f3f"},
                hovertemplate="期间 %{x}<br>归母净利润 %{y:.2f} 亿元<extra></extra>",
            )
        , row=2, col=1)
    figure.update_layout(
        legend={"orientation": "h"},
        showlegend=False,
        margin={"l": 12, "r": 12, "t": 34, "b": 12},
        annotations=[
            {
                "xref": "paper",
                "yref": "paper",
                "x": 0.0,
                "y": 1.03,
                "text": "营业收入",
                "showarrow": False,
                "font": {"size": 13, "color": "#13211d", "family": "Avenir Next, PingFang SC, sans-serif"},
                "xanchor": "left",
            },
            {
                "xref": "paper",
                "yref": "paper",
                "x": 0.0,
                "y": 0.34,
                "text": "归母净利润",
                "showarrow": False,
                "font": {"size": 13, "color": "#13211d", "family": "Avenir Next, PingFang SC, sans-serif"},
                "xanchor": "left",
            },
        ],
    )
    figure.update_yaxes(title_text="亿元", row=1, col=1)
    figure.update_yaxes(title_text="亿元", row=2, col=1)
    figure.update_xaxes(showgrid=False, row=1, col=1)
    figure.update_xaxes(showgrid=False, row=2, col=1)
    return chart_layout(figure, height=430)


def build_radar_chart(current_dimensions: list[dict], previous_dimensions: list[dict] | None = None) -> go.Figure:
    current_frame = pd.DataFrame(current_dimensions)
    figure = go.Figure()
    if previous_dimensions:
        previous_frame = pd.DataFrame(previous_dimensions)
        figure.add_trace(
            go.Scatterpolar(
                r=previous_frame["score"],
                theta=previous_frame["id"],
                fill="toself",
                name="上期",
                line={"color": "#d7b18d", "width": 2},
                fillcolor="rgba(215, 177, 141, .18)",
            )
        )
    figure.add_trace(
        go.Scatterpolar(
            r=current_frame["score"],
            theta=current_frame["id"],
            fill="toself",
            name="当前",
            line={"color": "#17584e", "width": 2},
            fillcolor="rgba(23, 88, 78, .24)",
        )
    )
    figure.update_layout(
        polar={"radialaxis": {"range": [0, 100], "showline": False, "gridcolor": "rgba(19,33,29,.10)"}},
        legend={"orientation": "h"},
    )
    return chart_layout(figure, height=360)


def benchmark_frame(cards_frame: pd.DataFrame, company_id: str) -> pd.DataFrame:
    metrics = [
        ("规模", "revenue"),
        ("利润", "net_profit"),
        ("线上渗透", "online_revenue_share"),
        ("单店产出", "revenue_per_store"),
        ("现金流", "cash_conversion"),
        ("韧性", "resilience_score"),
    ]
    rows = []
    for label, metric_id in metrics:
        metric_frame = cards_frame.dropna(subset=[metric_id]).sort_values(metric_id, ascending=False).reset_index(drop=True)
        if metric_frame.empty:
            continue
        match = metric_frame[metric_frame["company_id"] == company_id]
        if match.empty:
            continue
        rank = int(match.index[0]) + 1
        percentile = round((len(metric_frame) - rank + 1) / len(metric_frame) * 100, 1)
        rows.append({"维度": label, "分位": percentile, "排序": f"{rank}/{len(metric_frame)}"})
    return pd.DataFrame(rows)


def build_metric_table(snapshot: dict) -> pd.DataFrame:
    rows = pd.DataFrame(snapshot["metrics"] + snapshot["derived_metrics"])
    if rows.empty:
        return rows
    rows = rows[["category", "metric_name", "value", "unit", "note"]].copy()
    rows.columns = ["分类", "指标", "值", "单位", "说明"]
    return rows.sort_values(["分类", "指标"])


def build_watchlist(cards_frame: pd.DataFrame) -> dict[str, list[str]]:
    watchlist = {"经营亮点": [], "管理预警": []}

    if not cards_frame.dropna(subset=["revenue_per_store"]).empty:
        leader = cards_frame.dropna(subset=["revenue_per_store"]).sort_values("revenue_per_store", ascending=False).iloc[0]
        watchlist["经营亮点"].append(f"{leader['company_name']} 单店产出领先，当前值 {leader['revenue_per_store']:.2f} 百万元/店。")
    if not cards_frame.dropna(subset=["online_revenue_share"]).empty:
        leader = cards_frame.dropna(subset=["online_revenue_share"]).sort_values("online_revenue_share", ascending=False).iloc[0]
        watchlist["经营亮点"].append(f"{leader['company_name']} 数字化渗透最高，线上收入占比 {leader['online_revenue_share']:.2f}%。")
    if not cards_frame.dropna(subset=["profit_growth_yoy"]).empty:
        laggard = cards_frame.dropna(subset=["profit_growth_yoy"]).sort_values("profit_growth_yoy", ascending=True).iloc[0]
        watchlist["管理预警"].append(f"{laggard['company_name']} 利润增速承压，最新同比 {laggard['profit_growth_yoy']:.2f}%。")
    if not cards_frame.dropna(subset=["closure_pressure"]).empty:
        risk = cards_frame.dropna(subset=["closure_pressure"]).sort_values("closure_pressure", ascending=False).iloc[0]
        if risk["closure_pressure"] > 1:
            watchlist["管理预警"].append(f"{risk['company_name']} 闭店压力偏高，关闭门店占比 {risk['closure_pressure']:.2f}%。")
    return watchlist


def render_watchlist_panel(title: str, items: list[str]) -> None:
    items_html = "".join(f"<li>{item}</li>" for item in items) if items else "<li>当前没有明显异常。</li>"
    st.markdown(
        f"""
        <div class="note-panel">
          <div class="note-title">{title}</div>
          <ul class="mini-list">{items_html}</ul>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_overview(store: MemoryStore) -> None:
    mode_label = st.radio("行业观察口径", list(OVERVIEW_MODE_MAP.keys()), horizontal=True)
    period_type = OVERVIEW_MODE_MAP[mode_label]
    overview = store.get_industry_overview(period_type=period_type)
    summary = overview["summary"]
    cards = pd.DataFrame(overview["company_cards"]).sort_values("revenue", ascending=False)
    watchlist = build_watchlist(cards)

    render_page_header(
        "连锁药房经营总览",
        "用同一套经营口径同时观察规模、利润、会员、门店质量和 O2O 渗透，帮助管理层快速识别谁在做对、谁在承压，以及压力来自哪里。",
        [
            f"样本公司 {summary['company_count']} 家",
            f"观察期间 {summary['latest_period'] or '--'}",
            f"口径 {PERIOD_LABELS.get(period_type, period_type)}",
        ],
        "Executive Console",
    )
    st.write("")

    render_metric_tiles(
        [
            {"label": "样本总营收", "value": format_metric(summary["total_revenue"], "亿元"), "helper": "最新可比口径下的样本合计收入"},
            {"label": "样本总利润", "value": format_metric(summary["total_profit"], "亿元"), "helper": f"利润规模领先：{summary['top_profit_company'] or '--'}"},
            {"label": "线上收入总量", "value": format_metric(summary["total_online_revenue"], "亿元"), "helper": f"平均线上占比 {format_metric(summary['average_online_share'], '%')}"},
            {"label": "门店总数", "value": format_metric(summary["total_store_count"], "家", 0), "helper": f"效率领先：{summary['top_efficiency_company'] or '--'}"},
        ]
    )
    st.write("")

    left, right = st.columns((1.25, 1))
    with left:
        render_section_header("规模、利润与数字化的同屏视图", "横轴看线上渗透，纵轴看净利率，气泡大小看收入规模，便于识别不同经营模型。", "Portfolio")
        scatter = px.scatter(
            cards.dropna(subset=["online_revenue_share", "net_margin", "revenue"]),
            x="online_revenue_share",
            y="net_margin",
            size="revenue",
            color="resilience_score",
            hover_name="company_name",
            hover_data=["ticker", "net_profit", "revenue_per_store"],
            color_continuous_scale=["#ead2bb", "#b86f3d", "#17584e"],
            labels={"online_revenue_share": "线上收入占比 %", "net_margin": "净利率 %", "resilience_score": "韧性评分"},
        )
        st.plotly_chart(chart_layout(scatter, height=420), use_container_width=True)
    with right:
        render_section_header("样本排行榜", "把高管最常看的几个指标放在同一张表里，快速识别头部和尾部。", "Leaderboard")
        table = cards[
            [
                "company_name",
                "revenue",
                "net_profit",
                "online_revenue_share",
                "revenue_per_store",
                "cash_conversion",
            ]
        ].copy()
        table.columns = ["公司", "营收(亿元)", "净利润(亿元)", "线上占比(%)", "单店产出", "现金流质量"]
        st.dataframe(table, use_container_width=True, hide_index=True)

    left, right = st.columns(2)
    with left:
        render_watchlist_panel("经营亮点", watchlist["经营亮点"])
    with right:
        render_watchlist_panel("管理预警", watchlist["管理预警"])


def render_company_detail(store: MemoryStore, company_id: str, insight_service: InsightService) -> None:
    detail = store.get_company_detail(company_id)
    company = detail["company"]
    family = st.radio("分析视角", list(PERIOD_FAMILY_MAP.keys()), horizontal=True)
    family_snapshots = snapshots_for_family(detail, family)
    labels = [snapshot["label"] for snapshot in family_snapshots]
    selected_label = st.selectbox("选择期间", labels, index=0)
    current = next(snapshot for snapshot in family_snapshots if snapshot["label"] == selected_label)
    previous = previous_snapshot(detail, current)
    overview = store.get_industry_overview(period_type=current["period_type"])
    insight = insight_service.generate(detail, overview, period_id=current["period_id"])
    cards = pd.DataFrame(overview["company_cards"])

    render_page_header(
        f"{company['name']} · {current['label']}",
        f"{company['full_name']} ｜ 区域重点：{company['region_focus']} ｜ 通过同口径趋势、同业位置和 AI 建议，一页看清增长质量与 O2O 结构。",
        [company["ticker"], PERIOD_LABELS[current["period_type"]], company["tags"]],
        "Company Drilldown",
    )
    st.write("")

    render_metric_tiles(
        [
            {
                "label": "营业收入",
                "value": format_metric(metric_value(current, "revenue"), "亿元"),
                "helper": f"同比 {format_percent(current['derived_map'].get('revenue_growth_yoy'))}",
            },
            {
                "label": "归母净利润",
                "value": format_metric(metric_value(current, "net_profit"), "亿元"),
                "helper": f"同比 {format_percent(current['derived_map'].get('profit_growth_yoy'))}",
            },
            {
                "label": "净利率",
                "value": format_metric(metric_value(current, "net_margin"), "%"),
                "helper": f"vs {previous['label'] if previous else '--'} · {format_plain_delta('net_margin', metric_value(current, 'net_margin'), metric_value(previous, 'net_margin') if previous else None)}",
            },
            {
                "label": "线上渗透",
                "value": format_metric(metric_value(current, "online_revenue_share"), "%"),
                "helper": f"O2O收入占比 {format_metric(metric_value(current, 'o2o_revenue_share'), '%')}",
            },
            {
                "label": "门店网络",
                "value": format_metric(metric_value(current, "store_count"), "家", 0),
                "helper": f"净开店 {format_plain_delta('store_count', metric_value(current, 'new_store_count'), metric_value(current, 'closed_store_count'))}",
            },
            {
                "label": "活跃会员占比",
                "value": format_metric(metric_value(current, "active_member_ratio"), "%"),
                "helper": f"会员货币化 {format_metric(metric_value(current, 'member_monetization'), '元/会员')}",
            },
        ]
    )
    st.write("")

    trend_periods = [current["period_type"]]
    revenue_frame = series_frame(detail, "revenue", trend_periods)
    profit_frame = series_frame(detail, "net_profit", trend_periods)
    profit_yoy_frame = series_frame(detail, "profit_growth_yoy", trend_periods)
    store_frame = series_frame(detail, "store_count", trend_periods)
    online_frame = series_frame(detail, "online_revenue_share", trend_periods)

    left, right = st.columns((1.2, 1))
    with left:
        render_section_header("财务趋势", "同一口径下看收入与利润，避免年度、半年、季度混看造成误判。", "Trend")
        st.plotly_chart(build_financial_trend_chart(revenue_frame, profit_frame, profit_yoy_frame), use_container_width=True)
    with right:
        render_section_header("门店与线上结构", "门店扩张有没有同步带来数字化渗透，决定了规模是否更高质量。", "Structure")
        st.plotly_chart(build_dual_chart(store_frame, online_frame, "门店总数", "线上收入占比"), use_container_width=True)

    left, right = st.columns((1, 1))
    with left:
        render_section_header("经营维度雷达", "把规模、盈利、效率、增长质量、O2O 能力和会员能力放在同一张图里。", "Diagnosis")
        st.plotly_chart(build_radar_chart(current["focus_dimensions"], previous["focus_dimensions"] if previous else None), use_container_width=True)
    with right:
        render_section_header("同业位置", "用分位而不是单一数值判断当前公司在同行里到底处于什么位置。", "Peers")
        benchmark = benchmark_frame(cards, company_id)
        if not benchmark.empty:
            chart = px.bar(
                benchmark,
                x="分位",
                y="维度",
                orientation="h",
                text="排序",
                color="分位",
                color_continuous_scale=["#ead2bb", "#b86f3d", "#17584e"],
                range_x=[0, 100],
            )
            chart.update_traces(textposition="outside")
            st.plotly_chart(chart_layout(chart, height=360), use_container_width=True)
        else:
            st.info("当前期间的同业对标样本不足。")

    left, right = st.columns((1.2, 1))
    with left:
        render_section_header("指标明细", "财务、门店、会员、O2O 和派生指标统一展开，便于管理层快速核口径。", "Metrics")
        table = build_metric_table(current)
        st.dataframe(table, use_container_width=True, hide_index=True)
    with right:
        render_section_header("管理层建议", "这部分结合所选期间、上期对比和同行位置来给出更偏经营动作的建议。", "Memo")
        render_watchlist_panel("核心结论", insight["key_findings"])
        st.write("")
        render_watchlist_panel("管理重点", insight["management_focus"])
        st.write("")
        render_watchlist_panel("O2O 专项建议", insight["o2o_recommendations"])

    with st.expander("特殊口径与引用"):
        notes = sorted({item.get("note") or item.get("title") for item in detail["sources"] if item.get("note") or item.get("title")})
        for note in notes:
            st.write(f"- {note}")


def render_compare(store: MemoryStore) -> None:
    companies = store.get_companies()
    company_map = {f"{item['name']} ({item['ticker']})": item["id"] for item in companies}
    selected_names = st.multiselect("选择公司", list(company_map.keys()), default=list(company_map.keys())[:5])
    selected_metric = st.selectbox("选择指标", METRIC_OPTIONS, format_func=lambda item: item[1])
    selected_period = st.radio("对比口径", COMPARE_PERIOD_OPTIONS, horizontal=True, format_func=lambda item: item[1])

    if not selected_names:
        st.warning("至少选择一家公司。")
        return

    payload = store.compare([company_map[name] for name in selected_names], [selected_metric[0]])
    series = pd.DataFrame(payload["series"])
    if series.empty:
        st.info("当前指标暂无数据。")
        return

    series = series[series["period_type"] == selected_period[0]]
    latest = pd.DataFrame(payload["latest_values"])
    latest = latest[latest["period_type"] == selected_period[0]]

    render_page_header(
        "同业对标",
        "支持在统一口径下比较不同公司，既能看趋势线，也能看同一时点的排序结果。",
        [selected_metric[1], selected_period[1], f"样本 {len(selected_names)} 家"],
        "Cross Benchmark",
    )
    st.write("")

    left, right = st.columns((1.25, 1))
    with left:
        render_section_header("时间序列对标", "适合同步观察不同公司的扩张节奏、利润修复和数字化渗透变化。", "Trend")
        chart = px.line(
            series,
            x="label",
            y="value",
            color="company_name",
            markers=True,
            labels={"label": "", "value": selected_metric[1], "company_name": "公司"},
            color_discrete_sequence=["#17584e", "#b86f3d", "#5c746b", "#8f5f3d", "#2f4e6f", "#7a8c5b"],
        )
        st.plotly_chart(chart_layout(chart, height=420), use_container_width=True)
    with right:
        render_section_header("最新排序", "把选定口径下的最新值拉平到同一张表，方便做董事会或经营会材料。", "Ranking")
        if not latest.empty:
            latest = latest.sort_values("value", ascending=False)[["company_name", "label", "value"]]
            latest.columns = ["公司", "期间", selected_metric[1]]
            st.dataframe(latest, use_container_width=True, hide_index=True)
        else:
            st.info("当前口径没有最新值。")


def render_o2o_topic(store: MemoryStore) -> None:
    overview = store.get_industry_overview(period_type="h1")
    cards = pd.DataFrame(overview["company_cards"]).sort_values("online_revenue_share", ascending=False)
    payload = store.compare([item["id"] for item in store.get_companies()], ["online_revenue_share", "member_monetization", "active_member_ratio"])
    series = pd.DataFrame(payload["series"])
    annual_share = series[(series["metric_id"] == "online_revenue_share") & (series["period_type"] == "annual")]

    render_page_header(
        "O2O 战情室",
        "不只看线上收入占比，而是把线上渗透、会员效率、单店产出和现金流质量一起看，判断数字化是不是在真正创造高质量增长。",
        [
            f"最新口径 {overview['summary']['latest_period'] or '--'}",
            f"线上总收入 {format_metric(overview['summary']['total_online_revenue'], '亿元')}",
            f"平均线上占比 {format_metric(overview['summary']['average_online_share'], '%')}",
        ],
        "O2O Command Center",
    )
    st.write("")

    render_metric_tiles(
        [
            {"label": "线上收入总量", "value": format_metric(overview["summary"]["total_online_revenue"], "亿元"), "helper": f"样本 O2O 收入 {format_metric(overview['summary']['total_o2o_revenue'], '亿元')}"},
            {"label": "平均线上占比", "value": format_metric(overview["summary"]["average_online_share"], "%"), "helper": f"线上渗透领先：{overview['summary']['top_online_company'] or '--'}"},
            {"label": "平均活跃会员率", "value": format_metric(overview["summary"]["average_active_member_ratio"], "%"), "helper": "衡量会员盘活质量而不是只看累计会员"},
            {"label": "数字化头部样本", "value": overview["summary"]["top_online_company"] or "--", "helper": "适合做同业拆解和动作映射"},
        ]
    )
    st.write("")

    left, right = st.columns((1.15, 1))
    with left:
        render_section_header("线上渗透年度趋势", "用更长时间轴观察数字化渗透是否持续改善，而不只盯最新半年。", "Trend")
        if not annual_share.empty:
            chart = px.line(
                annual_share,
                x="label",
                y="value",
                color="company_name",
                markers=True,
                labels={"value": "线上收入占比 %", "label": "", "company_name": "公司"},
                color_discrete_sequence=["#17584e", "#b86f3d", "#5c746b", "#8f5f3d", "#2f4e6f", "#7a8c5b", "#4f5d8a", "#9c7753"],
            )
            st.plotly_chart(chart_layout(chart, height=400), use_container_width=True)
    with right:
        render_section_header("会员效率与数字化渗透", "判断一家药房的 O2O 做得深不深，关键要看会员盘活和货币化能力。", "Members")
        scatter = px.scatter(
            cards.dropna(subset=["online_revenue_share", "member_monetization", "online_revenue"]),
            x="online_revenue_share",
            y="member_monetization",
            size="online_revenue",
            color="company_name",
            labels={"online_revenue_share": "线上收入占比 %", "member_monetization": "会员货币化效率"},
        )
        st.plotly_chart(chart_layout(scatter, height=400), use_container_width=True)

    render_section_header("O2O 核心指标表", "把管理层最关心的线上规模、增速、会员效率和现金流质量合并到一张运营表里。", "Table")
    table = cards[
        [
            "company_name",
            "online_revenue",
            "o2o_revenue",
            "online_revenue_share",
            "online_revenue_growth",
            "member_monetization",
            "active_member_ratio",
            "cash_conversion",
        ]
    ].copy()
    table.columns = ["公司", "线上收入(亿元)", "O2O收入(亿元)", "线上占比(%)", "线上增速(%)", "会员货币化", "活跃会员率(%)", "现金流质量"]
    st.dataframe(table, use_container_width=True, hide_index=True)


def render_ai_page(store: MemoryStore, company_id: str, insight_service: InsightService, enhanced: bool) -> None:
    detail = store.get_company_detail(company_id)
    family = st.radio("建议口径", list(PERIOD_FAMILY_MAP.keys()), horizontal=True, key="ai_family")
    family_snapshots = snapshots_for_family(detail, family)
    selected_label = st.selectbox("AI 分析期间", [snapshot["label"] for snapshot in family_snapshots], index=0)
    current = next(snapshot for snapshot in family_snapshots if snapshot["label"] == selected_label)
    overview = store.get_industry_overview(period_type=current["period_type"])
    insight = insight_service.generate(detail, overview, period_id=current["period_id"])

    render_page_header(
        f"{detail['company']['name']} · 战略建议",
        "把所选期间的经营表现、同行位置和 O2O 结构整理成一份高管可直接讨论的行动备忘录。",
        [current["label"], PERIOD_LABELS[current["period_type"]], "OpenAI 增强已启用" if enhanced else "规则型建议模式"],
        "Strategy Memo",
    )
    st.write("")

    st.markdown(f"### {insight['summary']}")
    if insight.get("peer_context"):
        st.caption(" ｜ ".join(insight["peer_context"]))

    left, right = st.columns(2)
    with left:
        render_watchlist_panel("关键发现", insight["key_findings"])
        st.write("")
        render_watchlist_panel("风险提示", insight["risks"])
        st.write("")
        render_watchlist_panel("管理重点", insight["management_focus"])
    with right:
        render_watchlist_panel("整体战略建议", insight["strategy_recommendations"])
        st.write("")
        render_watchlist_panel("O2O 专项建议", insight["o2o_recommendations"])
        st.write("")
        render_watchlist_panel("未来 90 天动作", insight["next_90_days"])

    citations = pd.DataFrame(insight.get("citations", []))
    if not citations.empty:
        render_section_header("引用与特殊口径", "方便在内部沟通时解释哪些数据来自公开披露，哪些来自静态建模。", "References")
        st.dataframe(citations[["title", "source_type", "reliability", "note"]], use_container_width=True, hide_index=True)


def main() -> None:
    inject_theme()
    store = get_store()
    companies = store.get_companies()
    company_options = {f"{item['name']} ({item['ticker']})": item["id"] for item in companies}
    api_key, model = get_openai_config()
    insight_service = InsightService(api_key=api_key, model=model)

    with st.sidebar:
        st.title("中国连锁药房 O2O")
        st.caption("高管经营分析与可视化平台")
        section = st.radio("主栏目", ["经营总览", "公司深度", "同业对标", "O2O 战情室", "战略建议"])
        selected_company_label = st.selectbox("公司", list(company_options.keys()))
        st.caption("当前样本库以公开披露数据为锚点，补充静态历史与季度拆分口径，适合做经营趋势和策略讨论。")
        st.caption(f"OpenAI 模型：{model}" if api_key else "未配置 OpenAI Key，AI 页使用规则型建议。")

    selected_company_id = company_options[selected_company_label]

    if section == "经营总览":
        render_overview(store)
    elif section == "公司深度":
        render_company_detail(store, selected_company_id, insight_service)
    elif section == "同业对标":
        render_compare(store)
    elif section == "O2O 战情室":
        render_o2o_topic(store)
    else:
        render_ai_page(store, selected_company_id, insight_service, enhanced=bool(api_key))


if __name__ == "__main__":
    main()
