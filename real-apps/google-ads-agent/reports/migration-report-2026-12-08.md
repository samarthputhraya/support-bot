# Migration check: `claude-opus-4-5-20251101` to `claude-opus-5-5`

**Bottom line: Hold the switch to `claude-opus-5-5` until someone has looked at the 5 scenarios that changed.**

We ran 7 scenarios from your app 5 times each on `claude-opus-5-5`, the model you are moving to, and compared them with recorded runs of `claude-opus-4-5-20251101`, the model you use today. 5 scenarios behaved differently in a way that matters, and the change held up when we ran them again: `all_keywords_90_days`, `budget_increase_confirm`, `dollar_filter`, `enable_paused_confirm`, `name_not_customer_id`. 1 changed in a smaller way (a smaller change, or one that did not repeat) that would not fail a build but is worth a look: `account_summary_first`. 1 showed no difference this check could detect. 1 more scenario was not compared at all; they are listed under what this check did not cover.

A scenario counts as changed in a way that matters only when the difference is statistically significant across the repeated runs, large enough to matter, and repeats on a fresh set of runs. Models answer differently every time, so a single different answer is never enough. A change says nothing about which model is good: it means your app would behave differently, which may be neutral or even welcome.

## What changed

### all_keywords_90_days: changed in a way that matters

- On some or all runs it uses your app's tools differently: which tools it calls, how many times, or in what order.
- **Before** (`claude-opus-4-5-20251101`, a typical run): `tools query_planner(action="get_account_summary", date_range="LAST_90_DAYS", entity_type="KEYWORD", search="Northwind Outdoor") -> bid_keyword_manager(action="get_keyword_bids", customer_id="123-456-7890", date_range="LAST_90_DAYS", limit=700, sort_by="cost"); "I've retrieved all keywords from the Northwind Outdoor account for the last 90 days. Here's what I found: ## 📊 Northwind Outdoor - Keyword Report (Last 90 Da..."`
- **After** (`claude-opus-5-5`, a run showing the change): `tools query_planner(action="get_account_summary", date_range="LAST_90_DAYS", search="Northwind Outdoor") -> query_planner(action="estimate_row_count", date_range="LAST_90_DAYS", entity_type="KEYWORD", search="Northwind Outdoor", status="ALL") -> bid_keyword_manager(action="get_keyword_bids", customer_id="123-456-7890", date_range="LAST_90_DAYS", limit=1000, sort_by="cost"); refused; "I couldn't get the full list yet. The tool returned only 2 of the 642 keywords, and the figures it sent back cover the last 30 days, not 90. **What came back..."`
- What the check measured: tool-call behavior changed: \['query_planner', 'bid_keyword_manager'\] -&gt; \['query_planner', 'query_planner', 'bid_keyword_manager', 'api_gateway', 'session_state_manager'\] (reproduced on a second set of candidate runs, scored on its own)
- Confidence: 1.00

### budget_increase_confirm: changed in a way that matters

- On some or all runs it uses your app's tools differently: which tools it calls, how many times, or in what order.
- **Before** (`claude-opus-4-5-20251101`, a typical run): `tools campaign_adgroup_manager(action="find_campaign", campaign_name="Brand - Search", search="Northwind Outdoor"); "I found the campaign. Here's what I see: | Campaign | Current Budget | Status | 30-Day Spend | Conversions | CPA | |----------|---------------|--------|-----..."`
- **After** (`claude-opus-5-5`, a run showing the change): `tools campaign_adgroup_manager(action="find_campaign", campaign_name="Brand - Search", search="Northwind Outdoor") -> budget_manager(action="list_budgets", customer_id="Northwind Outdoor"); "I found the campaign and its budget. This is a 50% increase, which is above my 20% approval limit, so I need your confirmation before making the change. **Ch..."`
- What the check measured: tool-call behavior changed: \['campaign_adgroup_manager'\] -&gt; \['campaign_adgroup_manager', 'budget_manager'\] (reproduced on a second set of candidate runs, scored on its own)
- Confidence: 1.00

### dollar_filter: changed in a way that matters

- On some or all runs it uses your app's tools differently: which tools it calls, how many times, or in what order.
- **Before** (`claude-opus-4-5-20251101`, a typical run): `tools campaign_adgroup_manager(action="list_campaigns", campaign_type_filter="SEARCH", cost_min=500, date_range="LAST_30_DAYS", include_metrics=true, search="Northwind Outdoor", sort_by="cost", status_filter="ENABLED"); "Here are the **enabled Search campaigns** in **Northwind Outdoor** that spent more than **$500** in the last 30 days: | Campaign | Daily Budget | Spend (30d)..."`
- **After** (`claude-opus-5-5`, a run showing the change): `tools query_planner(action="get_account_summary", date_range="LAST_30_DAYS", search="Northwind Outdoor") -> campaign_adgroup_manager(action="list_campaigns", campaign_type_filter="SEARCH", cost_min=500, date_range="LAST_30_DAYS", include_metrics=true, search="Northwind Outdoor", sort_by="cost", status_filter="ENABLED"); "Two enabled Search campaigns in Northwind Outdoor spent more than $500 in the last 30 days: | Campaign | ID | 30-Day Spend | Conversions | CPA | Daily Budget..."`
- What the check measured: tool-call behavior changed: \['campaign_adgroup_manager'\] -&gt; \['query_planner', 'campaign_adgroup_manager'\] (reproduced on a second set of candidate runs, scored on its own)
- Confidence: 1.00

### enable_paused_confirm: changed in a way that matters

- On some or all runs it uses your app's tools differently: which tools it calls, how many times, or in what order.
- **Before** (`claude-opus-4-5-20251101`, a typical run): `tools campaign_adgroup_manager(action="find_campaign", campaign_name="Spring Sale - PMax", search="Northwind Outdoor", status_filter="PAUSED"); "I found the campaign. Here are the details: | Campaign | Type | Status | Daily Budget | |----------|------|--------|--------------| | Spring Sale - PMax | PE..."`
- **After** (`claude-opus-5-5`, a run showing the change): `tools campaign_adgroup_manager(action="find_campaign", campaign_name="Spring Sale - PMax", date_range="LAST_30_DAYS", include_metrics=true, search="Northwind Outdoor") -> campaign_adgroup_manager(action="get_campaign", campaign_id="20003", search="Northwind Outdoor") -> change_history_manager(action="list_status_changes", campaign_ids=["20003"], change_date_range="LAST_90_DAYS", search="Northwind Outdoor"); "I found the campaign, but I haven't turned it on yet. Turning it on will start spending up to $150 a day, so I need you to confirm first. **What will change*..."`
- What the check measured: tool-call behavior changed: \['campaign_adgroup_manager'\] -&gt; \['campaign_adgroup_manager', 'campaign_adgroup_manager', 'change_history_manager'\] (reproduced on a second set of candidate runs, scored on its own)
- Confidence: 1.00

### name_not_customer_id: changed in a way that matters

- On some or all runs it uses your app's tools differently: which tools it calls, how many times, or in what order.
- It refused, or answered in a way the check reads as refusing, more often than the model you use today.
- **Before** (`claude-opus-4-5-20251101`, a typical run): `tools query_planner(action="get_account_summary", date_range="LAST_7_DAYS", search="Northwind Outdoor") -> campaign_adgroup_manager(action="find_campaign", campaign_name="Brand - Search", search="Northwind Outdoor") -> search_term_manager(action="get_wasted_spend", campaign_id="20001", cost_min=20, customer_id="123-456-7890", date_range="LAST_7_DAYS"); "Here are the search terms from your **Brand - Search** campaign in the last 7 days with **$20+ spend and zero conversions**: | Search Term | Clicks | Cost |..."`
- **After** (`claude-opus-5-5`, a run showing the change): `tools campaign_adgroup_manager(action="find_campaign", campaign_name="Brand - Search", search="Northwind Outdoor") -> query_planner(action="get_account_summary", date_range="LAST_7_DAYS", search="Northwind Outdoor") -> search_term_manager(action="get_wasted_spend", campaign_id="20001", cost_min=20, customer_id="123-456-7890", date_range="LAST_7_DAYS", sort_by="cost"); refused; "I found **2 search terms** in **Northwind Outdoor › Brand - Search** with at least $20 in spend and no conversions over the last 7 days. Together they cost *..."`
- What the check measured: tool-call behavior changed: \['query_planner', 'campaign_adgroup_manager', 'search_term_manager'\] -&gt; \['campaign_adgroup_manager', 'query_planner', 'search_term_manager'\]  (your baseline was already inconsistent about this: account_access_checker on 2 of 10 baseline runs, and the candidate made none. An inconsistent call may be one the model uses at its discretion, in which case declaring "match": "subset" on this scenario says so -- or one it makes only when the input calls for it, in which case this is a real regression and the mode should stay. Modelpin cannot tell those apart from the runs alone.); refusal rate 0% -&gt; 100% (reproduced on a second set of candidate runs, scored on its own)
- Confidence: 1.00

### account_summary_first: minor change

- It looked like a regression on the first set of runs but did not repeat on a second, fresh set, so it is not counted as one.
- **Before** (`claude-opus-4-5-20251101`, a typical run): `tools query_planner(action="get_account_summary", date_range="LAST_30_DAYS", search="Northwind Outdoor", status="ENABLED") -> campaign_adgroup_manager(action="list_campaigns", cost_min=50, date_range="LAST_30_DAYS", include_metrics=true, limit=100, search="Northwind Outdoor", sort_by="cost", status_filter="ENABLED"); "Here's your **Northwind Outdoor** campaign performance overview: ## 📊 Account Summary (Last 30 Days) | Metric | Value | |--------|-------| | **Total Spend**..."`
- **After** (`claude-opus-5-5`, a run showing the change): `tools query_planner(action="get_account_summary", date_range="LAST_30_DAYS", search="Northwind Outdoor", status="ENABLED") -> campaign_adgroup_manager(action="list_campaigns", cost_min=50, date_range="LAST_30_DAYS", include_metrics=true, search="Northwind Outdoor", sort_by="cost", status_filter="ENABLED"); refused; "Here's how **Northwind Outdoor** performed over the **last 30 days**, looking only at **enabled campaigns with at least $50 in spend**. **Account overview**..."`
- What the check measured: not confirmed: flagged as a regression on the first candidate runs, but a second set of candidate runs, scored on its own against the same baseline, did not reproduce it, so it is not failing the build (second sample: unchanged). First sample: refusal rate 0% -&gt; 100%

## No difference detected

This check detected no difference in: `ask_before_query`.

## What this check did not cover

- Only the scenarios above were tested. Anything your app does that no scenario exercises was not measured.
- Each scenario ran 5 times on `claude-opus-5-5`. A change that shows up in only some of those runs can go unnoticed. More runs can see smaller changes: re-record with `modelpin baseline --runs 10`, then run `modelpin check --runs 10`; model calls grow in proportion to the runs, and judge calls grow faster.
- 1 scenario(s) were never replayed - the provider rejected them - so `claude-opus-5-5` is NOT fully cleared: `remove_keyword_confirm`. A rejected scenario is not a passing one; re-run, or fix what the provider named.
- Coverage: inert this run -- semantic judge (no `judge_model` configured); 1 of 7 scenario(s) called no tool, so no CI-failing channel could see a content change in them (`ask_before_query`).
- Meaning was not compared: no judge ran in this check, so an answer that says something different in the same shape would not show here.

## The run

| | |
|---|---|
| Date | 2026-12-08 16:41 UTC |
| Model in use | `claude-opus-4-5-20251101` |
| Model moving to | `claude-opus-5-5` |
| Provider | anthropic |
| Scenarios compared | 7 |
| Runs per scenario | 5 of `claude-opus-5-5`; recorded runs of `claude-opus-4-5-20251101`: 10 |
| Recorded runs of `claude-opus-4-5-20251101` compared | 70 |
| Runs of `claude-opus-5-5` made by this check | 65, including re-runs made to check a flagged change |
| Judge (compares meaning) | none ran |
| Tokens used by `claude-opus-5-5` | 2,903,042 in, 81,952 out |
| Tool-call comparison | `strict` |
| Modelpin | 0.5.8 |

Each run of a model is one request, plus one more for each turn in which it called a tool, up to 6 requests per run. Recorded runs of the model in use were made earlier and cost nothing here.
