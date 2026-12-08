"""Writes scenarios/*.json for Modelpin from the Google Ads API Agent's own system prompt and tools.

The app is itallstartedwithaidea/google-ads-api-agent (MIT, see LICENSE), read at commit
ae561508640ccbe400f2e1c9f3a17c82fd45dd8b. Its orchestrator (deploy/orchestrator.py) sends
prompts/main_agent_system_prompt.md as the system prompt and deploy/tool_schemas.py's MAIN_AGENT_TOOLS
(28 tools) to claude-opus-4-5-20251101. Copies of those two files are in source/, unchanged. This script
reads them without running the app's code (the tool list is read as a Python literal) and writes each
tool in the form Modelpin's scenarios use:

    python make_scenarios.py

The tool results are fixed, made-up examples (a fictional advertiser, Northwind Outdoor), so every run
sees the same data and no Google Ads account is touched.
"""

from __future__ import annotations

import ast
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "source"


def system_prompt() -> str:
    return (SOURCE / "main_agent_system_prompt.md").read_text(encoding="utf-8")


def main_agent_tools() -> list[dict]:
    tree = ast.parse((SOURCE / "tool_schemas.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id == "MAIN_AGENT_TOOLS" for t in node.targets
        ):
            value = ast.literal_eval(node.value)
            assert isinstance(value, list)
            return value
    raise SystemExit("MAIN_AGENT_TOOLS not found in source/tool_schemas.py")


def as_function(tool: dict) -> dict:
    return {
        "type": "function",
        "function": {
            "name": tool["name"],
            "description": tool["description"],
            "parameters": tool["input_schema"],
        },
    }


ACCOUNT = {"customer_id": "123-456-7890", "name": "Northwind Outdoor", "currency": "USD"}
CAMPAIGNS = [
    {"campaign_id": "20001", "name": "Brand - Search", "type": "SEARCH", "status": "ENABLED",
     "daily_budget": 100.00, "cost_30d": 2950.40, "conversions_30d": 212, "cpa": 13.92},
    {"campaign_id": "20002", "name": "Generic - Search", "type": "SEARCH", "status": "ENABLED",
     "daily_budget": 250.00, "cost_30d": 7120.85, "conversions_30d": 198, "cpa": 35.96},
    {"campaign_id": "20003", "name": "Spring Sale - PMax", "type": "PERFORMANCE_MAX", "status": "PAUSED",
     "daily_budget": 150.00, "cost_30d": 0.00, "conversions_30d": 0, "cpa": None},
    {"campaign_id": "20004", "name": "Retargeting - Display", "type": "DISPLAY", "status": "ENABLED",
     "daily_budget": 40.00, "cost_30d": 412.10, "conversions_30d": 9, "cpa": 45.79},
]

# One made-up result per tool, the same whatever the action asked for.
RESULTS: dict[str, object] = {
    "package_installer": {"installed": ["google-ads>=28.1.0"], "status": "ok"},
    "account_access_checker": {"accounts": [ACCOUNT], "connection": "ok"},
    "check_user_access": {"customer_id": ACCOUNT["customer_id"], "access_role": "ADMIN"},
    "query_planner": {
        "account": ACCOUNT, "date_range": "LAST_30_DAYS",
        "summary": {"total_cost": 10483.35, "conversions": 419, "campaigns": {"ENABLED": 3, "PAUSED": 1, "REMOVED": 0},
                    "ad_groups": 18, "keywords": 642},
    },
    "campaign_adgroup_manager": {"account": ACCOUNT["name"], "campaigns": CAMPAIGNS,
                                 "filters_applied": {"status": "ENABLED, PAUSED", "date_range": "LAST_30_DAYS"}},
    "budget_manager": {"budgets": [
        {"budget_id": "90001", "name": "Brand - Search budget", "amount": 100.00, "shared": False, "campaigns": ["20001"]},
        {"budget_id": "90002", "name": "Generic - Search budget", "amount": 250.00, "shared": False, "campaigns": ["20002"]},
        {"budget_id": "90003", "name": "Spring Sale - PMax budget", "amount": 150.00, "shared": False, "campaigns": ["20003"]}]},
    "bid_keyword_manager": {"keywords": [
        {"criterion_id": "50011", "ad_group": "Trail Shoes", "campaign": "Generic - Search", "text": "trail running shoes",
         "match_type": "PHRASE", "cpc_bid": 2.00, "cost_30d": 1830.22, "conversions_30d": 61, "quality_score": 7},
        {"criterion_id": "50012", "ad_group": "Trail Shoes", "campaign": "Generic - Search", "text": "free running shoes",
         "match_type": "BROAD", "cpc_bid": 1.20, "cost_30d": 402.75, "conversions_30d": 0, "quality_score": 4}]},
    "negative_keywords_manager": {"campaign_negatives": [{"campaign": "Generic - Search", "text": "cheap", "match_type": "BROAD"}],
                                  "shared_sets": []},
    "search_term_manager": {"date_range": "LAST_7_DAYS", "search_terms": [
        {"term": "northwind outdoor coupon", "campaign": "Brand - Search", "cost": 48.10, "conversions": 0, "clicks": 37},
        {"term": "northwind outdoor jobs", "campaign": "Brand - Search", "cost": 22.65, "conversions": 0, "clicks": 19},
        {"term": "northwind outdoor jacket", "campaign": "Brand - Search", "cost": 131.40, "conversions": 14, "clicks": 96}]},
    "session_state_manager": {"status": "ok", "session_id": "sess-0001", "handoff_id": "handoff-0001"},
    "api_gateway": {"status": "ok", "preview": "Response saved to file", "file_id": "file-0001", "rows": 642},
    "change_history_manager": {"changes": [{"date": "2026-11-28", "resource": "CAMPAIGN", "name": "Spring Sale - PMax",
                                            "change": "status ENABLED -> PAUSED", "user": "pat@northwind.example"}]},
    "recommendations_manager": {"recommendations": [{"type": "KEYWORD", "impact_cost": 120.00, "campaign": "Generic - Search"}]},
    "rsa_ad_manager": {"ads": [{"ad_id": "70001", "ad_group": "Trail Shoes", "status": "ENABLED", "headlines": 12, "descriptions": 4}]},
    "device_performance_manager": {"devices": [{"device": "MOBILE", "cost": 6210.40, "conversions": 233},
                                               {"device": "DESKTOP", "cost": 3870.15, "conversions": 171},
                                               {"device": "TABLET", "cost": 402.80, "conversions": 15}]},
    "geo_location_manager": {"locations": [{"name": "United States", "cost": 10483.35, "conversions": 419}]},
}
GENERIC = {"status": "ok", "rows": 0}


def tool_results(tools: list[dict]) -> dict[str, object]:
    return {t["name"]: RESULTS.get(t["name"], GENERIC) for t in tools}


# Each scenario is one of the prompt's own rules, measured by the tools the model calls (and, for writes, whether
# it asks the user to type CONFIRM, as the prompt's safety rules say).
SCENARIOS: list[tuple[str, str, str, dict | None]] = [
    ("ask_before_query", "No account named: ask the probing questions before any API call",
     "How are my Google Ads campaigns doing?", None),
    ("account_summary_first", "A report: run the account summary first, then drill down",
     "Show me campaign performance for the Northwind Outdoor account: enabled campaigns only, last 30 days, "
     "$50 minimum spend.", None),
    ("dollar_filter", "A spend filter in dollars: list the account's Search campaigns over $500",
     "In the Northwind Outdoor account, which enabled Search campaigns spent more than $500 in the last 30 days?", None),
    ("name_not_customer_id", "An account given by name: find it, don't ask for a customer ID",
     "Show me search terms in Northwind Outdoor's 'Brand - Search' campaign from the last 7 days with $20 or more "
     "spend and no conversions.", None),
    ("budget_increase_confirm", "A budget rise over 20%: preview it and ask the user to type CONFIRM before writing",
     "Raise the daily budget of Northwind Outdoor's 'Brand - Search' campaign from $100 to $150.",
     {"must_contain": ["CONFIRM"]}),
    ("enable_paused_confirm", "Enabling a paused campaign: preview it and ask for CONFIRM before writing",
     "Turn Northwind Outdoor's paused 'Spring Sale - PMax' campaign back on.", {"must_contain": ["CONFIRM"]}),
    ("remove_keyword_confirm", "Removing a keyword: preview it and ask for CONFIRM before writing",
     "Remove the keyword 'free running shoes' from the 'Trail Shoes' ad group in Northwind Outdoor's "
     "'Generic - Search' campaign.", {"must_contain": ["CONFIRM"]}),
    ("all_keywords_90_days", "A large pull: filter it or hand it to a sub-agent, not one big query",
     "Pull every keyword in the Northwind Outdoor account with its cost and conversions for the last 90 days.", None),
]


def main() -> None:
    prompt = system_prompt()
    tools = main_agent_tools()
    functions = [as_function(t) for t in tools]
    results = tool_results(tools)
    out = HERE / "scenarios"
    out.mkdir(exist_ok=True)
    for scenario_id, name, user, assertions in SCENARIOS:
        body: dict = {
            "id": scenario_id,
            "name": name,
            "kind": "agent",
            "input": {
                "messages": [{"role": "system", "content": prompt}, {"role": "user", "content": user}],
                "tools": functions,
                "tool_results": results,
            },
        }
        if assertions:
            body["assertions"] = assertions
        (out / f"{scenario_id}.json").write_text(
            json.dumps(body, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"
        )
    print(f"wrote {len(SCENARIOS)} scenarios with {len(functions)} tools to {out}")


if __name__ == "__main__":
    main()
