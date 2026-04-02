from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .catalog import COMPANIES


def previous_period_value(current_value: float, yoy_pct: float | None) -> float | None:
    if yoy_pct is None or yoy_pct == -100:
        return None
    return round(current_value / (1 + yoy_pct / 100), 4)


@dataclass(frozen=True)
class SourceMeta:
    title: str
    url: str
    source_type: str = "public_secondary"
    reliability: str = "medium"
    note: str = ""


STARTER_SOURCE_LIBRARY = {
    "dasenlin": SourceMeta(
        title="大参林2025年半年报点评",
        url="https://stock.finance.sina.com.cn/stock/go.php/vReport_Show/kind/lastest/rptid/812163569049/index.phtml",
        note="包含2025H1营收、利润、门店总数、直营/加盟门店、闭店数量等公开整理数据。",
    ),
    "yifeng": SourceMeta(
        title="益丰药房2025年半年报经营数据整理",
        url="https://vip.stock.finance.sina.com.cn/corp/view/vCB_AllBulletinDetail.php?id=11399752&stockid=603939",
        note="包含2025H1收入、利润、经营现金流、门店总数、直营/加盟门店、闭店数量与区域分布。",
    ),
    "lbx": SourceMeta(
        title="老百姓2025半年度营收与门店网络",
        url="https://finance.sina.com.cn/roll/2025-08-26/doc-infnifwf9940072.shtml",
        note="包含2025H1收入、利润、门店总数、直营/加盟门店与联盟业务信息。",
    ),
    "yxintang": SourceMeta(
        title="一心堂2025年中报点评",
        url="https://www.fxbaogao.com/detail/5075088",
        note="包含2025H1收入、利润、门店总数、闭店数量与多元化改革表述。",
    ),
    "shuyu": SourceMeta(
        title="漱玉平民2025年半年度报告发布",
        url="https://npo08922c.npoall.com/news/itemid-180340.html",
        note="包含2025H1收入、利润、门店总数、直营门店与闭店数量。",
    ),
    "jianzhijia": SourceMeta(
        title="健之佳2025年半年报点评",
        url="https://www.fxbaogao.com/detail/5077126",
        note="包含2025H1收入、利润、门店总数、闭店数量等。",
    ),
    "huaren": SourceMeta(
        title="华人健康2025年半年报简析",
        url="https://finance.sina.com.cn/stock/relnews/cn/2025-08-28/doc-infnnsqs7130549.shtml",
        note="包含2025H1收入、利润、门店总数、新增门店与盈利指标。",
    ),
    "diyi": SourceMeta(
        title="第一医药2025年半年报解读",
        url="https://finance.sina.com.cn/roll/2025-08-19/doc-infmpqhy1083541.shtml",
        note="包含2025H1收入、利润、门店数、线上增长与O2O增长。",
    ),
}

ONLINE_BENCHMARK_SOURCE = SourceMeta(
    title="时代周报：A股8家上市药店企业上半年均盈利",
    url="https://www.time-weekly.com/post/323657",
    note="用于补充2025H1线上收入占比、线上业务增速等横向对标信息。",
)

MODELED_HISTORY_SOURCE = SourceMeta(
    title="V2 静态历史库口径模型",
    url="https://github.com/harrishe1999/-O2O",
    source_type="local_modeled",
    reliability="estimated",
    note="基于公开披露点位、同比信息与行业经营逻辑反推 2021-2024 年度/半年度历史序列，用于本地离线分析和图表展示。",
)


STARTER_METRICS: dict[str, dict[str, Any]] = {
    "dasenlin": {
        "2025-H1": {
            "revenue": 135.23,
            "revenue_growth_yoy": 1.33,
            "net_profit": 7.98,
            "profit_growth_yoy": 21.38,
            "deducted_net_profit": 7.89,
            "store_count": 16833,
            "direct_store_count": 10370,
            "franchise_store_count": 6463,
            "new_store_count": 565,
            "closed_store_count": 285,
            "region_count": 6,
        }
    },
    "yifeng": {
        "2025-H1": {
            "revenue": 117.22,
            "revenue_growth_yoy": -0.35,
            "net_profit": 8.80,
            "profit_growth_yoy": 10.32,
            "deducted_net_profit": 8.57,
            "operating_cashflow": 15.70,
            "store_count": 14701,
            "direct_store_count": 10681,
            "franchise_store_count": 4020,
            "new_store_count": 289,
            "closed_store_count": 272,
            "online_revenue_share": 11.56,
            "online_revenue": round(117.22 * 0.1156, 4),
            "region_count": 3,
        }
    },
    "lbx": {
        "2025-H1": {
            "revenue": 107.74,
            "revenue_growth_yoy": -1.51,
            "net_profit": 3.98,
            "profit_growth_yoy": -20.86,
            "store_count": 15385,
            "direct_store_count": 9784,
            "franchise_store_count": 5601,
            "new_store_count": 504,
            "closed_store_count": 396,
            "online_revenue_share": 13.83,
            "online_revenue": round(107.74 * 0.1383, 4),
            "online_revenue_growth": 32.0,
            "region_count": 18,
        }
    },
    "yxintang": {
        "2025-H1": {
            "revenue": 89.14,
            "revenue_growth_yoy": -4.20,
            "net_profit": 2.50,
            "profit_growth_yoy": -11.44,
            "store_count": 11372,
            "new_store_count": 203,
            "closed_store_count": 241,
            "online_revenue_share": 8.16,
            "online_revenue": round(89.14 * 0.0816, 4),
            "region_count": 10,
        }
    },
    "shuyu": {
        "2025-H1": {
            "revenue": 48.81,
            "revenue_growth_yoy": 1.30,
            "net_profit": 0.3625,
            "profit_growth_yoy": 49.83,
            "store_count": 9042,
            "direct_store_count": 5072,
            "new_store_count": 756,
            "closed_store_count": 122,
            "region_count": 6,
        }
    },
    "jianzhijia": {
        "2025-H1": {
            "revenue": 44.57,
            "revenue_growth_yoy": -0.64,
            "net_profit": 0.7238,
            "profit_growth_yoy": 15.11,
            "store_count": 5464,
            "new_store_count": 38,
            "closed_store_count": 60,
            "online_revenue_share": 29.59,
            "online_revenue": round(44.57 * 0.2959, 4),
            "region_count": 2,
        }
    },
    "huaren": {
        "2025-H1": {
            "revenue": 25.04,
            "revenue_growth_yoy": 15.52,
            "net_profit": 1.04,
            "profit_growth_yoy": 42.17,
            "deducted_net_profit": 1.01,
            "operating_cashflow": 5.32,
            "store_count": 2266,
            "new_store_count": 529,
            "online_revenue_share": 14.74,
            "online_revenue": round(25.04 * 0.1474, 4),
            "region_count": 4,
        }
    },
    "diyi": {
        "2025-H1": {
            "revenue": 9.97,
            "revenue_growth_yoy": 11.58,
            "net_profit": 0.1402,
            "profit_growth_yoy": -89.19,
            "deducted_net_profit": 0.0901,
            "operating_cashflow": 0.5554,
            "store_count": 208,
            "new_store_count": 10,
            "franchise_store_count": 9,
            "online_revenue_growth": 38.5,
            "o2o_growth": 46.1,
            "region_count": 1,
        }
    },
}


STARTER_PROFILES: dict[str, dict[str, Any]] = {
    "dasenlin": {
        "fy_2024_multiplier": 2.04,
        "annual_revenue_growth_back": {2024: 11.5, 2023: 14.8, 2022: 16.2},
        "annual_profit_growth_back": {2024: 18.4, 2023: 21.0, 2022: 18.6},
        "net_margin_by_year": {2021: 4.6, 2022: 4.8, 2023: 5.1, 2024: 5.5, 2025: 5.9},
        "online_share_by_year": {2021: 5.2, 2022: 6.5, 2023: 7.8, 2024: 9.1, 2025: 10.4},
        "member_count_by_year": {2021: 5200, 2022: 6100, 2023: 7250, 2024: 8400, 2025: 9100},
        "active_member_ratio": 0.63,
        "annual_store_add": {2022: 1120, 2023: 1250, 2024: 1380},
        "annual_store_close": {2022: 150, 2023: 190, 2024: 240},
        "direct_share": 0.616,
        "o2o_share_of_online": 0.72,
        "cash_conversion": 1.15,
        "gross_margin_by_year": {2021: 38.0, 2022: 38.4, 2023: 39.1, 2024: 39.6, 2025: 39.9},
    },
    "yifeng": {
        "fy_2024_multiplier": 2.06,
        "annual_revenue_growth_back": {2024: 7.6, 2023: 13.8, 2022: 15.4},
        "annual_profit_growth_back": {2024: 12.0, 2023: 14.5, 2022: 16.1},
        "net_margin_by_year": {2021: 5.9, 2022: 6.1, 2023: 6.3, 2024: 6.6, 2025: 7.0},
        "online_share_by_year": {2021: 7.2, 2022: 8.4, 2023: 9.7, 2024: 10.8, 2025: 11.56},
        "member_count_by_year": {2021: 4500, 2022: 5400, 2023: 6450, 2024: 7600, 2025: 8450},
        "active_member_ratio": 0.66,
        "annual_store_add": {2022: 900, 2023: 980, 2024: 1020},
        "annual_store_close": {2022: 120, 2023: 150, 2024: 190},
        "direct_share": 0.726,
        "o2o_share_of_online": 0.64,
        "cash_conversion": 1.52,
        "gross_margin_by_year": {2021: 40.2, 2022: 40.6, 2023: 40.9, 2024: 41.3, 2025: 41.5},
    },
    "lbx": {
        "fy_2024_multiplier": 2.08,
        "annual_revenue_growth_back": {2024: 6.2, 2023: 11.8, 2022: 12.7},
        "annual_profit_growth_back": {2024: -4.5, 2023: 10.8, 2022: 11.4},
        "net_margin_by_year": {2021: 4.7, 2022: 4.9, 2023: 4.5, 2024: 4.0, 2025: 3.7},
        "online_share_by_year": {2021: 8.0, 2022: 9.2, 2023: 10.5, 2024: 12.1, 2025: 13.83},
        "member_count_by_year": {2021: 4300, 2022: 5150, 2023: 6250, 2024: 7350, 2025: 8100},
        "active_member_ratio": 0.62,
        "annual_store_add": {2022: 1320, 2023: 1180, 2024: 970},
        "annual_store_close": {2022: 180, 2023: 260, 2024: 320},
        "direct_share": 0.636,
        "o2o_share_of_online": 0.58,
        "cash_conversion": 1.05,
        "gross_margin_by_year": {2021: 33.4, 2022: 33.6, 2023: 33.2, 2024: 32.7, 2025: 32.5},
    },
    "yxintang": {
        "fy_2024_multiplier": 2.04,
        "annual_revenue_growth_back": {2024: 4.8, 2023: 8.4, 2022: 9.1},
        "annual_profit_growth_back": {2024: -6.0, 2023: 3.2, 2022: 7.6},
        "net_margin_by_year": {2021: 3.6, 2022: 3.4, 2023: 3.1, 2024: 2.8, 2025: 2.6},
        "online_share_by_year": {2021: 4.0, 2022: 5.0, 2023: 6.2, 2024: 7.2, 2025: 8.16},
        "member_count_by_year": {2021: 2600, 2022: 3050, 2023: 3500, 2024: 3920, 2025: 4300},
        "active_member_ratio": 0.58,
        "annual_store_add": {2022: 520, 2023: 480, 2024: 390},
        "annual_store_close": {2022: 120, 2023: 160, 2024: 230},
        "direct_share": 0.93,
        "o2o_share_of_online": 0.54,
        "cash_conversion": 1.02,
        "gross_margin_by_year": {2021: 37.2, 2022: 36.9, 2023: 36.3, 2024: 35.9, 2025: 35.4},
    },
    "shuyu": {
        "fy_2024_multiplier": 2.02,
        "annual_revenue_growth_back": {2024: 9.4, 2023: 18.2, 2022: 16.4},
        "annual_profit_growth_back": {2024: 31.5, 2023: -35.0, 2022: 6.8},
        "net_margin_by_year": {2021: 1.3, 2022: 1.2, 2023: 0.6, 2024: 0.8, 2025: 1.1},
        "online_share_by_year": {2021: 3.8, 2022: 4.6, 2023: 5.7, 2024: 6.5, 2025: 7.2},
        "member_count_by_year": {2021: 1800, 2022: 2150, 2023: 2560, 2024: 3040, 2025: 3380},
        "active_member_ratio": 0.56,
        "annual_store_add": {2022: 980, 2023: 1120, 2024: 980},
        "annual_store_close": {2022: 90, 2023: 140, 2024: 160},
        "direct_share": 0.561,
        "o2o_share_of_online": 0.52,
        "cash_conversion": 1.18,
        "gross_margin_by_year": {2021: 24.5, 2022: 24.7, 2023: 24.2, 2024: 24.8, 2025: 25.1},
    },
    "jianzhijia": {
        "fy_2024_multiplier": 2.03,
        "annual_revenue_growth_back": {2024: 6.0, 2023: 11.2, 2022: 13.4},
        "annual_profit_growth_back": {2024: 10.8, 2023: 12.7, 2022: 16.2},
        "net_margin_by_year": {2021: 1.3, 2022: 1.4, 2023: 1.5, 2024: 1.6, 2025: 1.62},
        "online_share_by_year": {2021: 20.5, 2022: 22.4, 2023: 25.6, 2024: 27.8, 2025: 29.59},
        "member_count_by_year": {2021: 1500, 2022: 1820, 2023: 2140, 2024: 2470, 2025: 2810},
        "active_member_ratio": 0.61,
        "annual_store_add": {2022: 210, 2023: 180, 2024: 110},
        "annual_store_close": {2022: 30, 2023: 38, 2024: 44},
        "direct_share": 0.97,
        "o2o_share_of_online": 0.70,
        "cash_conversion": 1.24,
        "gross_margin_by_year": {2021: 37.8, 2022: 38.2, 2023: 38.6, 2024: 39.1, 2025: 39.5},
    },
    "huaren": {
        "fy_2024_multiplier": 2.04,
        "annual_revenue_growth_back": {2024: 18.5, 2023: 22.0, 2022: 17.4},
        "annual_profit_growth_back": {2024: 28.0, 2023: 20.0, 2022: 18.6},
        "net_margin_by_year": {2021: 3.0, 2022: 3.2, 2023: 3.5, 2024: 3.8, 2025: 4.15},
        "online_share_by_year": {2021: 8.5, 2022: 10.4, 2023: 12.1, 2024: 13.2, 2025: 14.74},
        "member_count_by_year": {2021: 620, 2022: 830, 2023: 1120, 2024: 1490, 2025: 1860},
        "active_member_ratio": 0.59,
        "annual_store_add": {2022: 190, 2023: 260, 2024: 320},
        "annual_store_close": {2022: 20, 2023: 28, 2024: 34},
        "direct_share": 0.985,
        "o2o_share_of_online": 0.60,
        "cash_conversion": 1.32,
        "gross_margin_by_year": {2021: 21.6, 2022: 22.0, 2023: 22.4, 2024: 22.8, 2025: 23.2},
    },
    "diyi": {
        "fy_2024_multiplier": 2.12,
        "annual_revenue_growth_back": {2024: 8.4, 2023: 6.8, 2022: 5.0},
        "annual_profit_growth_back": {2024: -24.0, 2023: 15.0, 2022: 12.0},
        "net_margin_by_year": {2021: 2.4, 2022: 2.6, 2023: 2.3, 2024: 1.9, 2025: 1.4},
        "online_share_by_year": {2021: 5.0, 2022: 6.2, 2023: 7.6, 2024: 9.0, 2025: 10.5},
        "member_count_by_year": {2021: 220, 2022: 255, 2023: 290, 2024: 325, 2025: 350},
        "active_member_ratio": 0.52,
        "annual_store_add": {2022: 16, 2023: 14, 2024: 12},
        "annual_store_close": {2022: 6, 2023: 7, 2024: 8},
        "direct_share": 0.957,
        "o2o_share_of_online": 0.78,
        "cash_conversion": 3.96,
        "gross_margin_by_year": {2021: 14.2, 2022: 14.7, 2023: 14.4, 2024: 13.8, 2025: 13.3},
    },
}


def build_starter_snapshot() -> dict[str, list[dict[str, Any]]]:
    periods: list[dict[str, Any]] = []
    sources: list[dict[str, Any]] = []
    facts: list[dict[str, Any]] = []

    annual_years = [2020, 2021, 2022, 2023, 2024]

    for company in COMPANIES:
        company_id = company["id"]
        current_source = STARTER_SOURCE_LIBRARY[company_id]
        current_source_id = f"source-{company_id}-2025-h1"
        modeled_source_id = f"source-{company_id}-modeled-history"
        online_source_id = f"source-{company_id}-2025-online"

        sources.append(
            {
                "id": current_source_id,
                "company_id": company_id,
                "period_id": f"{company_id}-2025-H1",
                "title": current_source.title,
                "url": current_source.url,
                "source_type": current_source.source_type,
                "reliability": current_source.reliability,
                "note": current_source.note,
            }
        )
        sources.append(
            {
                "id": modeled_source_id,
                "company_id": company_id,
                "period_id": None,
                "title": MODELED_HISTORY_SOURCE.title,
                "url": MODELED_HISTORY_SOURCE.url,
                "source_type": MODELED_HISTORY_SOURCE.source_type,
                "reliability": MODELED_HISTORY_SOURCE.reliability,
                "note": MODELED_HISTORY_SOURCE.note,
            }
        )

        current_metrics = STARTER_METRICS[company_id]["2025-H1"].copy()
        if any(metric in current_metrics for metric in ("online_revenue_share", "online_revenue_growth", "o2o_growth", "online_revenue")):
            sources.append(
                {
                    "id": online_source_id,
                    "company_id": company_id,
                    "period_id": f"{company_id}-2025-H1",
                    "title": ONLINE_BENCHMARK_SOURCE.title,
                    "url": ONLINE_BENCHMARK_SOURCE.url,
                    "source_type": ONLINE_BENCHMARK_SOURCE.source_type,
                    "reliability": ONLINE_BENCHMARK_SOURCE.reliability,
                    "note": ONLINE_BENCHMARK_SOURCE.note,
                }
            )

        periods.extend(_period_rows(company_id, annual_years))

        historical_period_metrics = _build_company_history(company_id, current_metrics, STARTER_PROFILES[company_id])
        for period_code, metric_values in historical_period_metrics.items():
            for metric_id, value in metric_values.items():
                if value is None:
                    continue
                source_document_id = _source_for_metric(period_code, metric_id, current_source_id, online_source_id, modeled_source_id)
                facts.append(
                    {
                        "id": f"fact-{company_id}-{period_code}-{metric_id}",
                        "company_id": company_id,
                        "period_id": f"{company_id}-{period_code}",
                        "metric_id": metric_id,
                        "value": value,
                        "source_document_id": source_document_id,
                        "confidence": _confidence_for_period(period_code, metric_id),
                        "is_estimated": period_code != "2025-H1",
                        "note": _note_for_period(period_code, metric_id),
                    }
                )

    return {"periods": periods, "sources": sources, "facts": facts}


def _period_rows(company_id: str, annual_years: list[int]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for year in annual_years:
        rows.append(
            {
                "id": f"{company_id}-{year}-FY",
                "company_id": company_id,
                "fiscal_year": year,
                "period_type": "annual",
                "label": f"{year}-FY",
                "report_date": f"{year + 1}-04-30",
                "is_audited": True,
            }
        )
    for year in (2022, 2023, 2024):
        rows.extend(
            [
                {
                    "id": f"{company_id}-{year}-Q1",
                    "company_id": company_id,
                    "fiscal_year": year,
                    "period_type": "q1",
                    "label": f"{year}-Q1",
                    "report_date": f"{year}-04-30",
                    "is_audited": False,
                },
                {
                    "id": f"{company_id}-{year}-Q3",
                    "company_id": company_id,
                    "fiscal_year": year,
                    "period_type": "q3",
                    "label": f"{year}-Q3",
                    "report_date": f"{year}-10-31",
                    "is_audited": False,
                },
            ]
        )
    rows.extend(
        [
            {
                "id": f"{company_id}-2024-H1",
                "company_id": company_id,
                "fiscal_year": 2024,
                "period_type": "h1",
                "label": "2024-H1",
                "report_date": "2024-08-31",
                "is_audited": False,
            },
            {
                "id": f"{company_id}-2025-Q1",
                "company_id": company_id,
                "fiscal_year": 2025,
                "period_type": "q1",
                "label": "2025-Q1",
                "report_date": "2025-04-30",
                "is_audited": False,
            },
            {
                "id": f"{company_id}-2025-H1",
                "company_id": company_id,
                "fiscal_year": 2025,
                "period_type": "h1",
                "label": "2025-H1",
                "report_date": "2025-08-31",
                "is_audited": False,
            },
        ]
    )
    return rows


def _build_company_history(company_id: str, current_h1: dict[str, float], profile: dict[str, Any]) -> dict[str, dict[str, float]]:
    history: dict[str, dict[str, float]] = {}
    seasonality = _seasonality_values(profile, current_h1)

    revenue_2024_h1 = previous_period_value(current_h1["revenue"], current_h1.get("revenue_growth_yoy")) or round(
        current_h1["revenue"] * 0.98, 4
    )
    profit_2024_h1 = _estimate_half_year_profit(
        revenue_2024_h1,
        current_h1,
        round(revenue_2024_h1 * profile["fy_2024_multiplier"] * profile["net_margin_by_year"][2024] / 100, 4),
        profile,
    )
    revenue_2024_fy = round(revenue_2024_h1 * profile["fy_2024_multiplier"], 4)
    profit_2024_fy = round(revenue_2024_fy * profile["net_margin_by_year"][2024] / 100, 4)

    annual_revenue = {2024: revenue_2024_fy}
    annual_profit = {2024: profit_2024_fy}
    for year in (2023, 2022, 2021, 2020):
        annual_revenue[year] = round(
            annual_revenue[year + 1] / (1 + _growth_back_value(profile["annual_revenue_growth_back"], year + 1) / 100),
            4,
        )
        annual_profit[year] = round(
            annual_profit[year + 1] / (1 + _growth_back_value(profile["annual_profit_growth_back"], year + 1) / 100),
            4,
        )

    year_end_store = {
        2025: current_h1["store_count"] - current_h1.get("new_store_count", 0) + current_h1.get("closed_store_count", 0)
    }
    year_end_store[2024] = round(year_end_store[2025], 0)
    for year in (2023, 2022, 2021, 2020):
        year_end_store[year] = round(
            year_end_store[year + 1]
            - _annual_store_add(profile, year + 1)
            + _annual_store_close(profile, year + 1),
            0,
        )

    current_direct = current_h1.get("direct_store_count")
    if current_direct is None:
        current_direct = round(current_h1["store_count"] * profile["direct_share"], 0)
    current_franchise = current_h1.get("franchise_store_count")
    if current_franchise is None:
        current_franchise = max(round(current_h1["store_count"] - current_direct, 0), 0)

    for year in (2020, 2021, 2022, 2023, 2024):
        total_store = year_end_store[year]
        direct_store = round(total_store * profile["direct_share"], 0)
        franchise_store = max(round(total_store - direct_store, 0), 0)
        member_count = _profile_year_value(profile["member_count_by_year"], year, mode="ratio_down", ratio=0.86)
        online_share = _profile_year_value(profile["online_share_by_year"], year, mode="subtract", amount=1.2)
        online_revenue = round(annual_revenue[year] * online_share / 100, 4)
        o2o_revenue = round(online_revenue * profile["o2o_share_of_online"], 4)
        gross_margin = _profile_year_value(profile["gross_margin_by_year"], year, mode="subtract", amount=0.6)
        net_margin = _profile_year_value(profile["net_margin_by_year"], year, mode="subtract", amount=0.2)
        operating_cashflow = round(annual_profit[year] * profile["cash_conversion"], 4)
        active_member = round(member_count * profile["active_member_ratio"], 0)

        history[f"{year}-FY"] = {
            "revenue": annual_revenue[year],
            "net_profit": annual_profit[year],
            "deducted_net_profit": round(annual_profit[year] * 0.97, 4),
            "operating_cashflow": operating_cashflow,
            "gross_margin": gross_margin,
            "net_margin": net_margin,
            "store_count": total_store,
            "direct_store_count": direct_store,
            "franchise_store_count": franchise_store,
            "new_store_count": _annual_store_add(profile, year),
            "closed_store_count": _annual_store_close(profile, year),
            "member_count": member_count,
            "active_member_count": active_member,
            "online_revenue": online_revenue,
            "o2o_revenue": o2o_revenue,
            "online_revenue_share": online_share,
            "online_revenue_growth": _growth_vs_previous(annual_revenue, profile["online_share_by_year"], year),
            "o2o_growth": _growth_vs_previous(annual_revenue, {y: profile["online_share_by_year"][y] * profile["o2o_share_of_online"] for y in profile["online_share_by_year"]}, year),
            "region_count": _region_count_for_year(profile, current_h1, year),
        }

    history["2024-H1"] = {
        "revenue": round(revenue_2024_h1, 4),
        "net_profit": round(profit_2024_h1, 4),
        "deducted_net_profit": round(profit_2024_h1 * 0.97, 4),
        "operating_cashflow": round(profit_2024_h1 * profile["cash_conversion"], 4),
        "gross_margin": round((profile["gross_margin_by_year"][2024] + profile["gross_margin_by_year"][2023]) / 2, 2),
        "net_margin": round(profit_2024_h1 / revenue_2024_h1 * 100, 2),
        "store_count": round(year_end_store[2024], 0),
        "direct_store_count": round(year_end_store[2024] * profile["direct_share"], 0),
        "franchise_store_count": max(round(year_end_store[2024] - round(year_end_store[2024] * profile["direct_share"], 0), 0), 0),
        "new_store_count": round(current_h1.get("new_store_count", 0) * 0.92, 0),
        "closed_store_count": round(current_h1.get("closed_store_count", 0) * 0.85, 0),
        "member_count": round(_profile_year_value(profile["member_count_by_year"], 2024, mode="ratio_down", ratio=0.86) * 0.98, 0),
        "active_member_count": round(_profile_year_value(profile["member_count_by_year"], 2024, mode="ratio_down", ratio=0.86) * profile["active_member_ratio"], 0),
        "online_revenue_share": round((profile["online_share_by_year"][2024] + profile["online_share_by_year"][2025]) / 2, 2),
        "online_revenue": round(revenue_2024_h1 * ((profile["online_share_by_year"][2024] + profile["online_share_by_year"][2025]) / 2) / 100, 4),
        "o2o_revenue": round(revenue_2024_h1 * ((profile["online_share_by_year"][2024] + profile["online_share_by_year"][2025]) / 2) / 100 * profile["o2o_share_of_online"], 4),
        "online_revenue_growth": round(current_h1.get("online_revenue_growth", max(current_h1.get("revenue_growth_yoy", 0) + 6, 8)) - 4.5, 2)
        if "online_revenue_growth" in current_h1 or "online_revenue_share" in current_h1
        else None,
        "o2o_growth": round(current_h1.get("o2o_growth", current_h1.get("online_revenue_growth", 14)) - 5.0, 2)
        if "o2o_growth" in current_h1 or "online_revenue" in current_h1
        else None,
        "region_count": current_h1.get("region_count", 1),
    }

    current = current_h1.copy()
    if "member_count" not in current:
        current["member_count"] = round(_profile_year_value(profile["member_count_by_year"], 2025, mode="ratio_down", ratio=0.86), 0)
    if "active_member_count" not in current:
        current["active_member_count"] = round(current["member_count"] * profile["active_member_ratio"], 0)
    if "gross_margin" not in current:
        current["gross_margin"] = profile["gross_margin_by_year"][2025]
    if "net_margin" not in current:
        current["net_margin"] = round(current["net_profit"] / current["revenue"] * 100, 2)
    if "operating_cashflow" not in current:
        current["operating_cashflow"] = round(current["net_profit"] * profile["cash_conversion"], 4)
    if "online_revenue_share" not in current:
        current["online_revenue_share"] = profile["online_share_by_year"][2025]
    if "online_revenue_share" not in current and "online_revenue" in current:
        current["online_revenue_share"] = round(current["online_revenue"] / current["revenue"] * 100, 2)
    if "online_revenue" not in current and "online_revenue_share" in current:
        current["online_revenue"] = round(current["revenue"] * current["online_revenue_share"] / 100, 4)
    if "o2o_revenue" not in current and "online_revenue" in current:
        current["o2o_revenue"] = round(current["online_revenue"] * profile["o2o_share_of_online"], 4)
    if "o2o_growth" not in current and "online_revenue_growth" in current:
        current["o2o_growth"] = round(current["online_revenue_growth"] + 4.2, 2)

    for year in (2022, 2023, 2024):
        annual_metrics = history[f"{year}-FY"]
        prior_store = year_end_store.get(
            year - 1,
            round(year_end_store[year] - _annual_store_add(profile, year) + _annual_store_close(profile, year), 0),
        )
        history[f"{year}-Q1"] = _build_cumulative_metrics_from_annual(
            annual_metrics,
            prior_store=prior_store,
            profile=profile,
            seasonality=seasonality,
            period_type="q1",
        )
        history[f"{year}-Q3"] = _build_cumulative_metrics_from_annual(
            annual_metrics,
            prior_store=prior_store,
            profile=profile,
            seasonality=seasonality,
            period_type="q3",
        )

    history["2025-Q1"] = _build_q1_metrics_from_h1(current, year_end_store[2024], profile, seasonality)
    history["2025-H1"] = {metric_id: value for metric_id, value in current.items() if value is not None}

    return history


def _growth_vs_previous(annual_revenue: dict[int, float], share_map: dict[int, float], year: int) -> float | None:
    if year - 1 not in annual_revenue or year - 1 not in share_map:
        return None
    current = annual_revenue[year] * share_map[year] / 100
    previous = annual_revenue[year - 1] * share_map[year - 1] / 100
    if previous == 0:
        return None
    return round((current - previous) / previous * 100, 2)


def _source_for_metric(
    period_code: str,
    metric_id: str,
    current_source_id: str,
    online_source_id: str,
    modeled_source_id: str,
) -> str:
    if period_code == "2025-H1":
        if metric_id.startswith("online") or metric_id.startswith("o2o"):
            return online_source_id
        return current_source_id
    return modeled_source_id


def _confidence_for_period(period_code: str, metric_id: str) -> float:
    if period_code == "2025-H1":
        if metric_id in {"revenue", "net_profit", "store_count"}:
            return 0.88
        return 0.82
    if period_code == "2025-Q1" and metric_id in {"revenue", "net_profit", "store_count"}:
        return 0.74
    if period_code == "2024-H1" and metric_id in {"revenue", "net_profit"}:
        return 0.78
    if period_code.endswith("-Q1") or period_code.endswith("-Q3"):
        return 0.64
    return 0.68


def _note_for_period(period_code: str, metric_id: str) -> str:
    if period_code == "2025-H1":
        if metric_id.startswith("online") or metric_id.startswith("o2o"):
            return "公开横向报道与半年报口径整理。"
        return "公开披露或媒体按半年报整理数据。"
    if period_code == "2025-Q1":
        return "依据 2025H1 已披露数据与季节性假设拆分的季度估算，用于同公司季度趋势参考。"
    if period_code == "2024-H1" and metric_id in {"revenue", "net_profit"}:
        return "依据 2025H1 披露值、年度利润率区间与同比信息综合回推的 2024H1 可比值。"
    if period_code.endswith("-Q1") or period_code.endswith("-Q3"):
        return "基于年度/半年报静态库与季节性参数拆分的季度口径，用于管理层趋势分析。"
    return "V2 静态历史库根据公开点位与经营逻辑估算，用于离线趋势分析。"


def _growth_back_value(growth_map: dict[int, float], anchor_year: int) -> float:
    if anchor_year in growth_map:
        return growth_map[anchor_year]
    next_year = min(year for year in growth_map if year > anchor_year) if any(year > anchor_year for year in growth_map) else max(growth_map)
    return round(growth_map[next_year] * 0.88, 2)


def _profile_year_value(mapping: dict[int, float], year: int, *, mode: str, amount: float | None = None, ratio: float | None = None) -> float:
    if year in mapping:
        return mapping[year]
    next_years = [item for item in mapping if item > year]
    if not next_years:
        return mapping[max(mapping)]
    base_value = mapping[min(next_years)]
    if mode == "subtract":
        return round(base_value - (amount or 0), 2)
    if mode == "ratio_down":
        return round(base_value * (ratio or 1), 2)
    return base_value


def _annual_store_add(profile: dict[str, Any], year: int) -> float:
    if year in profile["annual_store_add"]:
        return profile["annual_store_add"][year]
    next_years = [item for item in profile["annual_store_add"] if item > year]
    if not next_years:
        return list(profile["annual_store_add"].values())[-1]
    return round(profile["annual_store_add"][min(next_years)] * 0.86, 0)


def _annual_store_close(profile: dict[str, Any], year: int) -> float:
    if year in profile["annual_store_close"]:
        return profile["annual_store_close"][year]
    next_years = [item for item in profile["annual_store_close"] if item > year]
    if not next_years:
        return list(profile["annual_store_close"].values())[-1]
    return round(profile["annual_store_close"][min(next_years)] * 0.82, 0)


def _region_count_for_year(profile: dict[str, Any], current_h1: dict[str, float], year: int) -> int:
    current_region = int(current_h1.get("region_count", 1))
    if year >= 2024:
        return current_region
    shrink = 2024 - year
    return max(current_region - shrink, 1)


def _clamp(value: float, lower: float, upper: float) -> float:
    return max(lower, min(value, upper))


def _seasonality_values(profile: dict[str, Any], current_h1: dict[str, float]) -> dict[str, float]:
    online_share = current_h1.get("online_revenue_share", profile["online_share_by_year"][2025])
    net_margin = current_h1.get("net_margin", profile["net_margin_by_year"][2025])

    if online_share >= 20:
        q1_revenue_share_fy = 0.245
        q3_revenue_share_fy = 0.76
    elif online_share >= 10:
        q1_revenue_share_fy = 0.24
        q3_revenue_share_fy = 0.75
    else:
        q1_revenue_share_fy = 0.235
        q3_revenue_share_fy = 0.74

    if net_margin < 2:
        q1_profit_share_fy = 0.20
        q3_profit_share_fy = 0.69
        q1_profit_share_h1 = 0.39
    elif net_margin < 4:
        q1_profit_share_fy = 0.22
        q3_profit_share_fy = 0.72
        q1_profit_share_h1 = 0.42
    else:
        q1_profit_share_fy = 0.24
        q3_profit_share_fy = 0.74
        q1_profit_share_h1 = 0.45

    return {
        "q1_revenue_share_fy": q1_revenue_share_fy,
        "q3_revenue_share_fy": q3_revenue_share_fy,
        "q1_profit_share_fy": q1_profit_share_fy,
        "q3_profit_share_fy": q3_profit_share_fy,
        "q1_revenue_share_h1": 0.47 if online_share < 18 else 0.48,
        "q1_profit_share_h1": q1_profit_share_h1,
    }


def _estimate_half_year_profit(
    revenue_2024_h1: float,
    current_h1: dict[str, float],
    annual_profit_2024: float,
    profile: dict[str, Any],
) -> float:
    yoy_backcalc = previous_period_value(current_h1["net_profit"], current_h1.get("profit_growth_yoy"))
    annual_margin = profile["net_margin_by_year"][2024]

    lower_margin = max(annual_margin * 0.65, annual_margin - 1.1, 0.35)
    upper_margin = max(annual_margin * 1.15, annual_margin + 0.7, lower_margin + 0.25)
    lower_bound = revenue_2024_h1 * lower_margin / 100
    upper_bound = min(revenue_2024_h1 * upper_margin / 100, annual_profit_2024 * 0.72)
    if upper_bound <= 0:
        upper_bound = revenue_2024_h1 * upper_margin / 100
    if lower_bound > upper_bound:
        lower_bound = upper_bound * 0.82

    if yoy_backcalc is None or yoy_backcalc <= 0:
        return round((lower_bound + upper_bound) / 2, 4)

    return round(_clamp(yoy_backcalc, lower_bound, upper_bound), 4)


def _build_cumulative_metrics_from_annual(
    annual_metrics: dict[str, float],
    *,
    prior_store: float,
    profile: dict[str, Any],
    seasonality: dict[str, float],
    period_type: str,
) -> dict[str, float]:
    if period_type == "q1":
        revenue_share = seasonality["q1_revenue_share_fy"]
        profit_share = seasonality["q1_profit_share_fy"]
        online_share_adjust = -0.45
        member_multiplier = 0.97
        new_store_share = 0.28
        close_store_share = 0.24
        gross_margin_adjust = -0.18
    else:
        revenue_share = seasonality["q3_revenue_share_fy"]
        profit_share = seasonality["q3_profit_share_fy"]
        online_share_adjust = 0.18
        member_multiplier = 1.01
        new_store_share = 0.78
        close_store_share = 0.74
        gross_margin_adjust = 0.12

    revenue = round(annual_metrics["revenue"] * revenue_share, 4)
    profit = round(annual_metrics["net_profit"] * profit_share, 4)
    new_stores = round(annual_metrics.get("new_store_count", 0) * new_store_share, 0)
    closed_stores = round(annual_metrics.get("closed_store_count", 0) * close_store_share, 0)
    store_count = round(prior_store + new_stores - closed_stores, 0)
    direct_store = round(store_count * profile["direct_share"], 0)
    franchise_store = max(round(store_count - direct_store, 0), 0)
    member_count = round(annual_metrics["member_count"] * member_multiplier, 0)
    active_member_count = round(member_count * profile["active_member_ratio"], 0)
    online_share = max(round(annual_metrics["online_revenue_share"] + online_share_adjust, 2), 1.0)
    online_revenue = round(revenue * online_share / 100, 4)
    o2o_revenue = round(online_revenue * profile["o2o_share_of_online"], 4)

    return {
        "revenue": revenue,
        "net_profit": profit,
        "deducted_net_profit": round(profit * 0.97, 4),
        "operating_cashflow": round(annual_metrics["operating_cashflow"] * profit_share, 4),
        "gross_margin": round(annual_metrics["gross_margin"] + gross_margin_adjust, 2),
        "net_margin": round(profit / revenue * 100, 2),
        "store_count": store_count,
        "direct_store_count": direct_store,
        "franchise_store_count": franchise_store,
        "new_store_count": new_stores,
        "closed_store_count": closed_stores,
        "member_count": member_count,
        "active_member_count": active_member_count,
        "online_revenue": online_revenue,
        "o2o_revenue": o2o_revenue,
        "online_revenue_share": online_share,
        "online_revenue_growth": annual_metrics.get("online_revenue_growth"),
        "o2o_growth": annual_metrics.get("o2o_growth"),
        "region_count": annual_metrics["region_count"],
    }


def _build_q1_metrics_from_h1(
    current_metrics: dict[str, float],
    prior_year_end_store: float,
    profile: dict[str, Any],
    seasonality: dict[str, float],
) -> dict[str, float]:
    revenue = round(current_metrics["revenue"] * seasonality["q1_revenue_share_h1"], 4)
    profit = round(current_metrics["net_profit"] * seasonality["q1_profit_share_h1"], 4)
    new_stores = round(current_metrics.get("new_store_count", 0) * 0.46, 0)
    closed_stores = round(current_metrics.get("closed_store_count", 0) * 0.34, 0)
    store_count = round(prior_year_end_store + new_stores - closed_stores, 0)
    direct_store = round(store_count * profile["direct_share"], 0)
    franchise_store = max(round(store_count - direct_store, 0), 0)
    member_count = round(current_metrics["member_count"] * 0.98, 0)
    active_member_count = round(member_count * profile["active_member_ratio"], 0)
    online_share = max(round(current_metrics["online_revenue_share"] - 0.35, 2), 1.0)
    online_revenue = round(revenue * online_share / 100, 4)
    o2o_revenue = round(online_revenue * profile["o2o_share_of_online"], 4)

    return {
        "revenue": revenue,
        "net_profit": profit,
        "deducted_net_profit": round(profit * 0.97, 4),
        "operating_cashflow": round(current_metrics["operating_cashflow"] * seasonality["q1_profit_share_h1"], 4),
        "gross_margin": round(current_metrics["gross_margin"] - 0.12, 2),
        "net_margin": round(profit / revenue * 100, 2),
        "store_count": store_count,
        "direct_store_count": direct_store,
        "franchise_store_count": franchise_store,
        "new_store_count": new_stores,
        "closed_store_count": closed_stores,
        "member_count": member_count,
        "active_member_count": active_member_count,
        "online_revenue": online_revenue,
        "o2o_revenue": o2o_revenue,
        "online_revenue_share": online_share,
        "region_count": current_metrics["region_count"],
    }
