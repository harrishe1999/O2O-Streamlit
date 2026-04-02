from __future__ import annotations

from typing import Any

import pandas as pd


PERIOD_ORDER = {"q1": 1, "h1": 2, "q3": 3, "annual": 4}


def sort_periods(frame: pd.DataFrame) -> pd.DataFrame:
    ordered = frame.copy()
    ordered["period_order"] = ordered["period_type"].map(PERIOD_ORDER).fillna(9)
    ordered = ordered.sort_values(["fiscal_year", "period_order"], ascending=[True, True])
    return ordered


def compute_derived_metrics(metric_frame: pd.DataFrame) -> pd.DataFrame:
    if metric_frame.empty:
        return metric_frame

    pivot = metric_frame.pivot_table(
        index=["company_id", "period_id", "fiscal_year", "period_type", "label"],
        columns="metric_id",
        values="value",
        aggfunc="last",
    ).reset_index()

    pivot = sort_periods(pivot)
    derived_rows: list[dict[str, Any]] = []

    for company_id, company_frame in pivot.groupby("company_id"):
        company_frame = company_frame.sort_values(["fiscal_year", "period_order"])

        for _, row in company_frame.iterrows():
            revenue = row.get("revenue")
            profit = row.get("net_profit")
            stores = row.get("store_count")
            direct_stores = row.get("direct_store_count")
            franchise_stores = row.get("franchise_store_count")
            online_revenue = row.get("online_revenue")
            o2o_revenue = row.get("o2o_revenue")
            members = row.get("member_count")
            active_members = row.get("active_member_count")
            new_stores = row.get("new_store_count")
            closed_stores = row.get("closed_store_count")
            operating_cashflow = row.get("operating_cashflow")
            region_count = row.get("region_count")

            derived_rows.extend(
                _row_metrics(
                    company_id=company_id,
                    period_id=row["period_id"],
                    revenue=revenue,
                    profit=profit,
                    stores=stores,
                    direct_stores=direct_stores,
                    franchise_stores=franchise_stores,
                    online_revenue=online_revenue,
                    o2o_revenue=o2o_revenue,
                    members=members,
                    active_members=active_members,
                    new_stores=new_stores,
                    closed_stores=closed_stores,
                    operating_cashflow=operating_cashflow,
                    region_count=region_count,
                )
            )

        for metric_id, base_metric in (("revenue_growth_yoy", "revenue"), ("profit_growth_yoy", "net_profit")):
            same_period = company_frame[["period_id", "fiscal_year", "period_type", "label", base_metric]].copy()
            for _, row in same_period.iterrows():
                previous = same_period[
                    (same_period["fiscal_year"] == row["fiscal_year"] - 1)
                    & (same_period["period_type"] == row["period_type"])
                ]
                if previous.empty:
                    continue
                previous_value = previous.iloc[0][base_metric]
                current_value = row[base_metric]
                if previous_value in (None, 0) or pd.isna(previous_value) or pd.isna(current_value):
                    continue
                value = round(((current_value - previous_value) / previous_value) * 100, 2)
                derived_rows.append(
                    {
                        "id": f"derived-{company_id}-{row['period_id']}-{metric_id}",
                        "company_id": company_id,
                        "period_id": row["period_id"],
                        "metric_id": metric_id,
                        "value": value,
                        "note": "基于本地库按同口径同比计算。",
                    }
                )

    return pd.DataFrame(derived_rows).drop_duplicates(subset=["id"])


def _row_metrics(
    *,
    company_id: str,
    period_id: str,
    revenue: float | None,
    profit: float | None,
    stores: float | None,
    direct_stores: float | None,
    franchise_stores: float | None,
    online_revenue: float | None,
    o2o_revenue: float | None,
    members: float | None,
    active_members: float | None,
    new_stores: float | None,
    closed_stores: float | None,
    operating_cashflow: float | None,
    region_count: float | None,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []

    def add(metric_id: str, value: float | None, note: str) -> None:
        if value is None or pd.isna(value):
            return
        rows.append(
            {
                "id": f"derived-{company_id}-{period_id}-{metric_id}",
                "company_id": company_id,
                "period_id": period_id,
                "metric_id": metric_id,
                "value": round(float(value), 4),
                "note": note,
            }
        )

    if revenue is not None and stores not in (None, 0) and not pd.isna(stores):
        add("revenue_per_store", revenue * 100 / stores, "营业收入（亿元）折算为百万元后除以门店数。")
    if profit is not None and stores not in (None, 0) and not pd.isna(stores):
        add("profit_per_store", profit * 100 / stores, "归母净利润（亿元）折算为百万元后除以门店数。")
    if revenue not in (None, 0) and online_revenue is not None:
        add("o2o_penetration", online_revenue / revenue * 100, "线上收入占营业收入比重。")
    if revenue not in (None, 0) and o2o_revenue is not None:
        add("o2o_revenue_share", o2o_revenue / revenue * 100, "O2O收入占营业收入比重。")
    if online_revenue not in (None, 0) and o2o_revenue is not None:
        add("o2o_share_of_online", o2o_revenue / online_revenue * 100, "O2O收入占线上收入比重。")
    if online_revenue is not None and stores not in (None, 0) and not pd.isna(stores):
        add("online_revenue_per_store", online_revenue * 100 / stores, "线上收入（亿元）折算为百万元后除以门店数。")
    if revenue is not None and members not in (None, 0) and not pd.isna(members):
        add("member_monetization", revenue * 100000000 / (members * 10000), "营业收入除以会员人数。")
        add("members_per_store", members * 10000 / stores if stores not in (None, 0) and not pd.isna(stores) else None, "会员人数折算为人后除以门店数。")
    if members not in (None, 0) and active_members is not None:
        add("active_member_ratio", active_members / members * 100, "活跃会员数量占总会员数量比重。")
    if stores not in (None, 0) and new_stores is not None and closed_stores is not None:
        add("expansion_quality", (new_stores - closed_stores) / stores * 100, "净开店占期末门店总数比重。")
        add("closure_pressure", closed_stores / stores * 100, "关闭门店占期末门店总数比重。")
    if stores not in (None, 0) and direct_stores is not None:
        add("direct_store_ratio", direct_stores / stores * 100, "直营门店数占门店总数比重。")
    if stores not in (None, 0) and franchise_stores is not None:
        add("franchise_store_ratio", franchise_stores / stores * 100, "加盟门店数占门店总数比重。")
    if profit not in (None, 0) and operating_cashflow is not None:
        add("cash_conversion", operating_cashflow / profit, "经营现金流净额除以归母净利润。")
    if revenue not in (None, 0) and operating_cashflow is not None:
        add("operating_cashflow_margin", operating_cashflow / revenue * 100, "经营现金流净额占营业收入比重。")
    if region_count is not None:
        add("regional_diversification", min(region_count * 8, 100), "按覆盖区域数量映射出的分散度分值。")

    resilience_components: list[float] = []
    if profit is not None and revenue not in (None, 0):
        resilience_components.append(min(max((profit / revenue) * 600, 0), 35))
    if online_revenue is not None and revenue not in (None, 0):
        resilience_components.append(min((online_revenue / revenue) * 100, 25))
    if operating_cashflow is not None and profit not in (None, 0):
        resilience_components.append(min(max((operating_cashflow / profit) * 10, 0), 20))
    if stores is not None and stores > 0:
        resilience_components.append(min(stores / 900, 20))
    if region_count is not None:
        resilience_components.append(min(region_count * 2, 10))
    if resilience_components:
        add("resilience_score", sum(resilience_components), "增长、盈利、现金流、网络规模与区域覆盖的综合得分。")

    return rows


def build_metric_map(rows: list[dict[str, Any]]) -> dict[str, float]:
    return {row["metric_id"]: row["value"] for row in rows}
