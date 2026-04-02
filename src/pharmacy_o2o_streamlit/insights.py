from __future__ import annotations

import json
import os
from typing import Any

from openai import OpenAI


def _select_snapshot(detail: dict[str, Any], period_id: str | None = None) -> dict[str, Any]:
    snapshots = detail["period_snapshots"]
    if period_id:
        for snapshot in snapshots:
            if snapshot["period_id"] == period_id:
                return snapshot
    return snapshots[0]


def _previous_same_type(detail: dict[str, Any], selected_snapshot: dict[str, Any]) -> dict[str, Any] | None:
    for snapshot in detail["period_snapshots"]:
        if snapshot["period_id"] == selected_snapshot["period_id"]:
            continue
        if snapshot["period_type"] == selected_snapshot["period_type"]:
            return snapshot
    return None


def _build_peer_context(
    company_id: str,
    company_name: str,
    industry_overview: dict[str, Any],
) -> tuple[dict[str, int | None], list[str]]:
    cards = industry_overview.get("company_cards", [])
    metrics = {
        "revenue_rank": "revenue",
        "profit_rank": "net_profit",
        "online_rank": "online_revenue_share",
        "efficiency_rank": "revenue_per_store",
        "resilience_rank": "resilience_score",
    }

    ranks: dict[str, int | None] = {}
    narratives: list[str] = []
    for rank_key, metric_id in metrics.items():
        ordered = [item for item in cards if item.get(metric_id) is not None]
        ordered = sorted(ordered, key=lambda item: item[metric_id], reverse=True)
        rank = next((index + 1 for index, item in enumerate(ordered) if item["company_id"] == company_id), None)
        ranks[rank_key] = rank

    sample_size = len(cards)
    if ranks["revenue_rank"]:
        narratives.append(f"{company_name} 当前营收规模位列样本第 {ranks['revenue_rank']}/{sample_size}。")
    if ranks["online_rank"]:
        narratives.append(f"O2O/线上渗透位列样本第 {ranks['online_rank']}/{sample_size}。")
    if ranks["efficiency_rank"]:
        narratives.append(f"单店产出处于样本第 {ranks['efficiency_rank']}/{sample_size}。")
    if ranks["resilience_rank"]:
        narratives.append(f"经营韧性位列样本第 {ranks['resilience_rank']}/{sample_size}。")

    return ranks, narratives[:3]


def build_company_insight_payload(
    detail: dict[str, Any],
    industry_overview: dict[str, Any],
    period_id: str | None = None,
) -> dict[str, Any]:
    company = detail["company"]
    selected_snapshot = _select_snapshot(detail, period_id=period_id)
    previous_snapshot = _previous_same_type(detail, selected_snapshot)
    metric_map = selected_snapshot["metric_map"]
    derived_map = selected_snapshot["derived_map"]
    comparison_metrics = previous_snapshot["metric_map"] if previous_snapshot else {}
    comparison_derived = previous_snapshot["derived_map"] if previous_snapshot else {}
    sources = detail["sources"][:5]

    summary: list[str] = []
    risks: list[str] = []
    strategy: list[str] = []
    o2o: list[str] = []
    findings: list[str] = []
    management_focus: list[str] = []
    next_90_days: list[str] = []

    revenue_growth = derived_map.get("revenue_growth_yoy")
    profit_growth = derived_map.get("profit_growth_yoy")
    online_share = metric_map.get("online_revenue_share") or derived_map.get("o2o_penetration")
    o2o_share = derived_map.get("o2o_revenue_share")
    closure_pressure = derived_map.get("closure_pressure")
    resilience = derived_map.get("resilience_score")
    cash_conversion = derived_map.get("cash_conversion")
    member_ratio = derived_map.get("active_member_ratio")
    monetization = derived_map.get("member_monetization")
    online_per_store = derived_map.get("online_revenue_per_store")
    net_margin = metric_map.get("net_margin")

    ranks, peer_narratives = _build_peer_context(company["id"], company["name"], industry_overview)

    if revenue_growth is not None and profit_growth is not None:
        if revenue_growth < 0 and profit_growth > 0:
            findings.append("收入承压但利润修复，说明门店结构优化、品类调整或费用控制开始见效。")
            strategy.append("继续以单店产出、重点商圈密度和门店分层运营为主线，避免低质量扩张。")
        elif revenue_growth > 0 and profit_growth > 0:
            findings.append("收入与利润同步增长，规模扩张与经营质量在同一周期内均有改善。")
            strategy.append("把增长来源拆分到区域、门店层级和流量渠道，确认哪些增长可以复制。")
        elif revenue_growth > 0 and profit_growth < 0:
            findings.append("出现增收不增利，增长质量偏弱。")
            risks.append("新零售投入、价格竞争、租金人工或低毛利订单可能侵蚀利润。")
            strategy.append("优先压缩低贡献促销、低效率履约和低坪效门店，把利润质量放在规模之前。")
        else:
            findings.append("收入与利润同步承压，当前更像防守型经营阶段。")
            risks.append("如果没有更清晰的门店与品类取舍，收入修复可能仍慢于成本修复。")

    if net_margin is not None:
        if net_margin >= 5:
            summary.append("利润率处于较优区间，利润防守能力较强。")
        elif net_margin < 2:
            summary.append("利润率偏薄，需要高度关注订单结构和费用投放效率。")

    if cash_conversion is not None:
        if cash_conversion >= 1.2:
            findings.append("现金流质量较好，利润兑现度较强。")
        elif cash_conversion < 0.9:
            risks.append("现金流弱于利润表现，需要关注库存、应收与采购账期。")
            management_focus.append("把经营现金流和毛利额一并纳入门店和区域复盘，而不只看收入增长。")

    if online_share is not None:
        if online_share >= 20:
            findings.append("线上收入占比较高，O2O 已成为经营结构的重要组成。")
            o2o.append("把平台流量、自有渠道、到店自提和即时零售拆分成独立经营盘，识别利润来源。")
        elif online_share >= 10:
            findings.append("线上业务已形成明确增量，但还未成为主导渠道。")
            o2o.append("优先提升高频门店的可售率、履约时效和高毛利健康品占比，而不是平均铺开。")
        else:
            findings.append("线上渗透仍低，线下网络和门店密度仍是第一竞争壁垒。")
            o2o.append("建议优先在核心城市、重点门店和慢病复购场景做深 O2O。")

    if o2o_share is not None and o2o_share >= 8:
        findings.append("O2O 对总收入已有明确贡献，适合进一步做精细化 ROI 管理。")

    if member_ratio is not None:
        if member_ratio >= 65:
            findings.append("活跃会员占比较高，会员运营基础较扎实。")
        elif member_ratio < 55:
            risks.append("会员沉睡比例偏高，拉新并未充分转化为复购效率。")
            strategy.append("围绕慢病、保健和家庭健康场景重建会员分层触达，提高老客复购。")

    if monetization is not None and online_per_store is not None:
        management_focus.append("把会员货币化效率和单店线上产出作为同一张运营看板的核心双指标。")
        next_90_days.append("完成重点城市门店的会员复购、客单价和线上渗透率分层诊断。")

    if closure_pressure is not None and closure_pressure > 2:
        risks.append("闭店压力偏高，网络优化仍会阶段性拖累收入。")
        strategy.append("把关店后的客流迁移率、会员留存率和同商圈订单承接率纳入复盘。")

    if resilience is not None:
        if resilience >= 70:
            summary.append("经营韧性处于样本前列。")
        elif resilience >= 50:
            summary.append("经营韧性中等偏上，但仍需验证增长的持续性。")
        else:
            summary.append("经营韧性偏弱，需要优先守住利润质量与现金流。")

    if ranks.get("online_rank") and ranks["online_rank"] <= 3:
        strategy.append("线上渗透已处于头部，下一阶段重点应从做规模转向做利润与复购。")
    if ranks.get("efficiency_rank") and ranks["efficiency_rank"] > 5:
        risks.append("单店产出位次偏后，说明门店结构或区域密度仍有优化空间。")

    if not summary:
        summary.append("当前结论基于本地静态历史库与结构化经营指标生成，适合做管理层趋势讨论。")
    if not risks:
        risks.append("当前主要风险来自价格竞争、处方外流节奏变化和线下固定成本压力。")
    if not strategy:
        strategy.append("建议围绕单店效率、会员复购、重点区域密度三条主线建立经营看板。")
    if not o2o:
        o2o.append("建议持续跟踪线上收入占比、O2O 复购率、履约时效和线上毛利率四个指标。")
    if not management_focus:
        management_focus.append("把利润率、现金流和门店质量放在同一张管理驾驶舱里联动看。")
    if not next_90_days:
        next_90_days.append("完成样本公司的门店分层、会员分层和 O2O 结构复盘，并确定首批经营动作。")

    comparison = None
    if previous_snapshot:
        comparison = {
            "period_label": previous_snapshot["label"],
            "metrics": comparison_metrics,
            "derived_metrics": comparison_derived,
        }

    return {
        "period_label": selected_snapshot["label"],
        "period_type": selected_snapshot["period_type"],
        "summary": " ".join(summary),
        "peer_context": peer_narratives,
        "key_findings": findings[:5],
        "risks": risks[:5],
        "strategy_recommendations": strategy[:5],
        "o2o_recommendations": o2o[:5],
        "management_focus": management_focus[:4],
        "next_90_days": next_90_days[:4],
        "citations": [
            {
                "title": item["title"],
                "url": item["url"],
                "note": item.get("note", ""),
                "source_type": item.get("source_type", ""),
                "reliability": item.get("reliability", ""),
            }
            for item in sources
        ],
        "context": {
            "company": company,
            "selected_period": {
                "label": selected_snapshot["label"],
                "period_type": selected_snapshot["period_type"],
                "report_date": selected_snapshot["report_date"],
            },
            "comparison_period": comparison,
            "metrics": metric_map,
            "derived_metrics": derived_map,
            "industry_summary": industry_overview["summary"],
            "peer_ranks": ranks,
            "peer_context": peer_narratives,
        },
    }


class InsightService:
    def __init__(self, api_key: str | None = None, model: str | None = None) -> None:
        self.model = model or os.getenv("OPENAI_MODEL", "gpt-5-mini")
        self.client = OpenAI(api_key=api_key) if api_key else None

    def generate(
        self,
        detail: dict[str, Any],
        industry_overview: dict[str, Any],
        period_id: str | None = None,
    ) -> dict[str, Any]:
        base_payload = build_company_insight_payload(detail, industry_overview, period_id=period_id)
        if not self.client:
            return base_payload

        try:
            response = self.client.responses.create(
                model=self.model,
                input=[
                    {
                        "role": "system",
                        "content": (
                            "你是一位服务中国连锁药房 O2O 高管的战略分析师。"
                            "请严格根据给定结构化数据和同行位置，输出中文 JSON。"
                            "必须覆盖 summary、peer_context、key_findings、risks、"
                            "strategy_recommendations、o2o_recommendations、management_focus、next_90_days。"
                            "不要编造不存在的数据，也不要引用上下文外的信息。"
                        ),
                    },
                    {
                        "role": "user",
                        "content": json.dumps(base_payload["context"], ensure_ascii=False),
                    },
                ],
                text={"format": {"type": "json_object"}},
            )
            parsed = json.loads(response.output_text)
            for key, default_value in (
                ("period_label", base_payload["period_label"]),
                ("period_type", base_payload["period_type"]),
                ("summary", base_payload["summary"]),
                ("peer_context", base_payload["peer_context"]),
                ("key_findings", base_payload["key_findings"]),
                ("risks", base_payload["risks"]),
                ("strategy_recommendations", base_payload["strategy_recommendations"]),
                ("o2o_recommendations", base_payload["o2o_recommendations"]),
                ("management_focus", base_payload["management_focus"]),
                ("next_90_days", base_payload["next_90_days"]),
            ):
                parsed.setdefault(key, default_value)
            parsed["citations"] = base_payload["citations"]
            return parsed
        except Exception:
            return base_payload
