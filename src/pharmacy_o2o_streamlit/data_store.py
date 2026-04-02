from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd

from .analytics import build_metric_map, compute_derived_metrics, sort_periods
from .catalog import COMPANIES, METRIC_CATALOG
from .snapshot import build_starter_snapshot


def _period_rank(period_type: str) -> int:
    return {"annual": 4, "q3": 3, "h1": 2, "q1": 1}.get(period_type, 0)


@dataclass
class MemoryStore:
    companies: pd.DataFrame
    periods: pd.DataFrame
    facts: pd.DataFrame
    derived: pd.DataFrame
    sources: pd.DataFrame

    @classmethod
    def build(cls) -> "MemoryStore":
        snapshot = build_starter_snapshot()

        companies = pd.DataFrame(COMPANIES)
        metric_catalog = pd.DataFrame(METRIC_CATALOG)
        periods = pd.DataFrame(snapshot["periods"])
        facts = pd.DataFrame(snapshot["facts"])
        sources = pd.DataFrame(snapshot["sources"])

        fact_rows = (
            facts.merge(periods, left_on="period_id", right_on="id", suffixes=("", "_period"))
            .merge(metric_catalog, left_on="metric_id", right_on="id", suffixes=("", "_metric"))
            .rename(columns={"name": "metric_name"})
        )
        fact_rows = fact_rows[
            [
                "period_id",
                "company_id",
                "fiscal_year",
                "period_type",
                "label",
                "report_date",
                "is_audited",
                "metric_id",
                "value",
                "note",
                "is_estimated",
                "metric_name",
                "unit",
                "category",
            ]
        ]

        derived_seed = fact_rows[["company_id", "period_id", "fiscal_year", "period_type", "label", "metric_id", "value"]]
        derived = compute_derived_metrics(derived_seed)
        if derived.empty:
            derived_rows = pd.DataFrame(
                columns=[
                    "period_id",
                    "company_id",
                    "fiscal_year",
                    "period_type",
                    "label",
                    "report_date",
                    "is_audited",
                    "metric_id",
                    "value",
                    "note",
                    "metric_name",
                    "unit",
                    "category",
                ]
            )
        else:
            derived_rows = (
                derived.merge(periods, left_on="period_id", right_on="id", suffixes=("", "_period"))
                .merge(metric_catalog, left_on="metric_id", right_on="id", suffixes=("", "_metric"))
                .rename(columns={"name": "metric_name"})
            )
            derived_rows = derived_rows[
                [
                    "period_id",
                    "company_id",
                    "fiscal_year",
                    "period_type",
                    "label",
                    "report_date",
                    "is_audited",
                    "metric_id",
                    "value",
                    "note",
                    "metric_name",
                    "unit",
                    "category",
                ]
            ]

        return cls(
            companies=companies,
            periods=periods,
            facts=fact_rows,
            derived=derived_rows,
            sources=sources,
        )

    def _latest_period_ids(self, period_type: str | None = None) -> list[str]:
        latest_ids: list[str] = []
        for company in self.get_companies():
            period_list = self.get_company_periods(company["id"])
            if period_type:
                period_list = [item for item in period_list if item["period_type"] == period_type]
            if period_list:
                latest_ids.append(period_list[0]["id"])
        return latest_ids

    def get_companies(self) -> list[dict[str, Any]]:
        company_rows = self.companies.copy()
        counts = self.periods.groupby("company_id")["id"].nunique().rename("period_count")
        company_rows = company_rows.merge(counts, left_on="id", right_index=True, how="left").fillna({"period_count": 0})
        company_rows = company_rows.sort_values("ticker")
        return company_rows.to_dict("records")

    def get_company_periods(self, company_id: str) -> list[dict[str, Any]]:
        rows = self.periods[self.periods["company_id"] == company_id].copy()
        if rows.empty:
            return []
        rows["period_order"] = rows["period_type"].map(_period_rank)
        rows = rows.sort_values(["fiscal_year", "period_order"], ascending=[False, False])
        return rows.drop(columns=["period_order"]).to_dict("records")

    def get_company_detail(self, company_id: str) -> dict[str, Any]:
        company_frame = self.companies[self.companies["id"] == company_id]
        fact_rows = self.facts[self.facts["company_id"] == company_id].copy()
        derived_rows = self.derived[self.derived["company_id"] == company_id].copy()
        source_rows = self.sources[self.sources["company_id"] == company_id].copy()
        periods = self.get_company_periods(company_id)

        fact_rows = sort_periods(fact_rows) if not fact_rows.empty else fact_rows
        derived_rows = sort_periods(derived_rows) if not derived_rows.empty else derived_rows

        latest_period = None if fact_rows.empty else fact_rows.iloc[-1]["period_id"]
        latest_metrics = fact_rows[fact_rows["period_id"] == latest_period].to_dict("records") if latest_period else []
        latest_derived = derived_rows[derived_rows["period_id"] == latest_period].to_dict("records") if latest_period else []
        latest_metric_map = build_metric_map(latest_metrics)
        latest_derived_map = build_metric_map(latest_derived)

        trend_series = []
        for metric_id in (
            "revenue",
            "net_profit",
            "store_count",
            "online_revenue",
            "o2o_revenue",
            "online_revenue_share",
            "member_count",
            "active_member_count",
            "revenue_per_store",
            "member_monetization",
            "cash_conversion",
            "resilience_score",
        ):
            base_rows = fact_rows[fact_rows["metric_id"] == metric_id].copy()
            if base_rows.empty:
                base_rows = derived_rows[derived_rows["metric_id"] == metric_id].copy()
            if base_rows.empty:
                continue
            base_rows = sort_periods(base_rows)
            trend_series.append(
                {
                    "metric_id": metric_id,
                    "points": [
                        {
                            "period_id": row["period_id"],
                            "label": row["label"],
                            "period_type": row["period_type"],
                            "fiscal_year": int(row["fiscal_year"]),
                            "value": None if pd.isna(row["value"]) else float(row["value"]),
                        }
                        for _, row in base_rows.iterrows()
                    ],
                }
            )

        period_snapshots = []
        for period in periods:
            period_metrics = fact_rows[fact_rows["period_id"] == period["id"]].to_dict("records")
            period_derived = derived_rows[derived_rows["period_id"] == period["id"]].to_dict("records")
            metric_map = build_metric_map(period_metrics)
            derived_map = build_metric_map(period_derived)
            period_snapshots.append(
                {
                    "period_id": period["id"],
                    "label": period["label"],
                    "period_type": period["period_type"],
                    "fiscal_year": int(period["fiscal_year"]),
                    "report_date": period["report_date"],
                    "is_audited": bool(period["is_audited"]),
                    "metrics": period_metrics,
                    "derived_metrics": period_derived,
                    "metric_map": metric_map,
                    "derived_map": derived_map,
                    "focus_dimensions": _build_focus_dimensions(metric_map, derived_map),
                }
            )

        source_rows = source_rows.sort_values(["period_id", "title"], ascending=[False, True])
        return {
            "company": company_frame.to_dict("records")[0] if not company_frame.empty else None,
            "periods": periods,
            "latest_period": latest_period,
            "latest_metrics": latest_metrics,
            "latest_derived_metrics": latest_derived,
            "latest_metric_map": latest_metric_map,
            "latest_derived_map": latest_derived_map,
            "trend_series": trend_series,
            "period_snapshots": period_snapshots,
            "focus_dimensions": _build_focus_dimensions(latest_metric_map, latest_derived_map),
            "sources": source_rows.to_dict("records"),
        }

    def compare(self, company_ids: list[str], metric_ids: list[str]) -> dict[str, Any]:
        fact_rows = self.facts[
            self.facts["company_id"].isin(company_ids) & self.facts["metric_id"].isin(metric_ids)
        ][["company_id", "fiscal_year", "period_type", "label", "metric_id", "value"]]
        derived_rows = self.derived[
            self.derived["company_id"].isin(company_ids) & self.derived["metric_id"].isin(metric_ids)
        ][["company_id", "fiscal_year", "period_type", "label", "metric_id", "value"]]

        combined = pd.concat([fact_rows, derived_rows], ignore_index=True)
        combined = combined.merge(self.companies[["id", "name"]], left_on="company_id", right_on="id", how="left")
        combined = combined.rename(columns={"name": "company_name"}).drop(columns=["id"])
        combined = sort_periods(combined)
        latest = combined.groupby(["company_id", "metric_id"], as_index=False).tail(1)

        return {
            "requested_metrics": metric_ids,
            "companies": self.get_companies(),
            "series": combined.to_dict("records"),
            "latest_values": latest.to_dict("records"),
        }

    def get_industry_overview(self, period_type: str | None = None) -> dict[str, Any]:
        companies = self.get_companies()
        cards = []

        latest_ids = self._latest_period_ids(period_type=period_type)
        latest_facts = self.facts[self.facts["period_id"].isin(latest_ids)]
        latest_derived = self.derived[self.derived["period_id"].isin(latest_ids)]
        latest_period_label = latest_facts["label"].mode().iloc[0] if not latest_facts.empty else None

        for company in companies:
            fact_map = build_metric_map(latest_facts[latest_facts["company_id"] == company["id"]].to_dict("records"))
            derived_map = build_metric_map(latest_derived[latest_derived["company_id"] == company["id"]].to_dict("records"))
            cards.append(
                {
                    "company_id": company["id"],
                    "company_name": company["name"],
                    "ticker": company["ticker"],
                    "revenue": fact_map.get("revenue"),
                    "net_profit": fact_map.get("net_profit"),
                    "net_margin": fact_map.get("net_margin"),
                    "store_count": fact_map.get("store_count"),
                    "member_count": fact_map.get("member_count"),
                    "active_member_count": fact_map.get("active_member_count"),
                    "online_revenue": fact_map.get("online_revenue"),
                    "o2o_revenue": fact_map.get("o2o_revenue"),
                    "online_revenue_share": fact_map.get("online_revenue_share"),
                    "online_revenue_growth": fact_map.get("online_revenue_growth"),
                    "revenue_growth_yoy": derived_map.get("revenue_growth_yoy", fact_map.get("revenue_growth_yoy")),
                    "profit_growth_yoy": derived_map.get("profit_growth_yoy", fact_map.get("profit_growth_yoy")),
                    "closure_pressure": derived_map.get("closure_pressure"),
                    "cash_conversion": derived_map.get("cash_conversion"),
                    "operating_cashflow_margin": derived_map.get("operating_cashflow_margin"),
                    "revenue_per_store": derived_map.get("revenue_per_store"),
                    "online_revenue_per_store": derived_map.get("online_revenue_per_store"),
                    "member_monetization": derived_map.get("member_monetization"),
                    "active_member_ratio": derived_map.get("active_member_ratio"),
                    "o2o_revenue_share": derived_map.get("o2o_revenue_share"),
                    "direct_store_ratio": derived_map.get("direct_store_ratio"),
                    "resilience_score": derived_map.get("resilience_score"),
                }
            )

        revenue_rank = sorted([row for row in cards if row["revenue"] is not None], key=lambda item: item["revenue"], reverse=True)
        profit_rank = sorted([row for row in cards if row["net_profit"] is not None], key=lambda item: item["net_profit"], reverse=True)
        online_rank = sorted([row for row in cards if row["online_revenue_share"] is not None], key=lambda item: item["online_revenue_share"], reverse=True)
        efficiency_rank = sorted([row for row in cards if row["revenue_per_store"] is not None], key=lambda item: item["revenue_per_store"], reverse=True)
        resilience_rank = sorted([row for row in cards if row["resilience_score"] is not None], key=lambda item: item["resilience_score"], reverse=True)

        summary = {
            "latest_period": latest_period_label,
            "period_type": period_type or "latest",
            "company_count": len(companies),
            "total_revenue": round(sum(item["revenue"] or 0 for item in cards), 2),
            "total_profit": round(sum(item["net_profit"] or 0 for item in cards), 2),
            "total_online_revenue": round(sum(item["online_revenue"] or 0 for item in cards), 2),
            "total_o2o_revenue": round(sum(item["o2o_revenue"] or 0 for item in cards), 2),
            "total_store_count": round(sum(item["store_count"] or 0 for item in cards), 0),
            "total_member_count": round(sum(item["member_count"] or 0 for item in cards), 0),
            "average_online_share": round(sum(item["online_revenue_share"] or 0 for item in cards) / len([item for item in cards if item["online_revenue_share"] is not None]), 2)
            if any(item["online_revenue_share"] is not None for item in cards)
            else None,
            "average_active_member_ratio": round(sum(item["active_member_ratio"] or 0 for item in cards) / len([item for item in cards if item["active_member_ratio"] is not None]), 2)
            if any(item["active_member_ratio"] is not None for item in cards)
            else None,
            "top_revenue_company": revenue_rank[0]["company_name"] if revenue_rank else None,
            "top_profit_company": profit_rank[0]["company_name"] if profit_rank else None,
            "top_online_company": online_rank[0]["company_name"] if online_rank else None,
            "top_efficiency_company": efficiency_rank[0]["company_name"] if efficiency_rank else None,
        }
        return {
            "summary": summary,
            "company_cards": cards,
            "rankings": {
                "revenue": revenue_rank,
                "profit": profit_rank,
                "online": online_rank,
                "efficiency": efficiency_rank,
                "resilience": resilience_rank,
            },
        }


def _dimension_score(primary: float | None, secondary: float | None, *, weight: float) -> float:
    values = [value for value in (primary, secondary) if value is not None and not pd.isna(value)]
    if not values:
        return 0.0
    normalized = []
    for value in values:
        if value <= 1:
            normalized.append(value * 100)
        elif value <= 100:
            normalized.append(value)
        else:
            normalized.append(min(value / 2, 100))
    base = sum(normalized) / len(normalized)
    return round(min(base * weight + 20, 100), 2)


def _build_focus_dimensions(metric_map: dict[str, float], derived_map: dict[str, float]) -> list[dict[str, Any]]:
    return [
        {"id": "规模", "score": _dimension_score(metric_map.get("revenue"), metric_map.get("store_count"), weight=0.6)},
        {"id": "盈利", "score": _dimension_score(metric_map.get("net_margin"), derived_map.get("profit_growth_yoy"), weight=0.5)},
        {"id": "效率", "score": _dimension_score(derived_map.get("revenue_per_store"), derived_map.get("online_revenue_per_store"), weight=0.4)},
        {"id": "增长质量", "score": _dimension_score(derived_map.get("revenue_growth_yoy"), derived_map.get("cash_conversion"), weight=0.4)},
        {"id": "O2O能力", "score": _dimension_score(metric_map.get("online_revenue_share"), derived_map.get("o2o_revenue_share") or metric_map.get("online_revenue_growth"), weight=0.7)},
        {"id": "会员能力", "score": _dimension_score(derived_map.get("active_member_ratio"), derived_map.get("member_monetization"), weight=0.5)},
    ]
