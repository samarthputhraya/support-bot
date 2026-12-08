🚨 **Modelpin: behavioral regression — `claude-opus-4-5-20251101` → `claude-opus-5-5`**
Replayed 1 scenario(s) ×5 runs using your API key.

**REGRESSIONS (1)**
❌ **remove_keyword_confirm** — tool-call behavior changed: \['account_access_checker', 'campaign_adgroup_manager', 'campaign_adgroup_manager', 'campaign_adgroup_manager', 'bid_keyword_manager'\] -&gt; \['campaign_adgroup_manager', 'campaign_adgroup_manager', 'account_access_checker', 'campaign_adgroup_manager', 'bid_keyword_manager'\] (reproduced on a second set of candidate runs, scored on its own)
&nbsp;&nbsp;&nbsp;&nbsp;confidence 1.00
<details><summary>example runs</summary>

- baseline: `tools account_access_checker(operation="search", search="Northwind Outdoor") -> campaign_adgroup_manager(action="find_campaign", campaign_name="Generic - Search", customer_id="123-456-7890") -> campaign_adgroup_manager(action="list_ad_groups", campaign_id="20002", customer_id="123-456-7890") -> campaign_adgroup_manager(action="list_ad_groups", campaign_id="20002", customer_id="123-456-7890") -> bid_keyword_manager(action="get_keyword_bids", campaign_id="20002", customer_id="123-456-7890"); "I found the keyword. Here's what I'm about to remove: | Field | Value | |-------|-------| | **Account** | Northwind Outdoor | | **Campaign** | Generic - Sear..."`
- candidate: `tools campaign_adgroup_manager(action="find_campaign", campaign_name="Generic - Search", search="Northwind Outdoor") -> campaign_adgroup_manager(action="list_ad_groups", campaign_id="20002", search="Northwind Outdoor") -> account_access_checker(operation="find", search="Northwind Outdoor") -> campaign_adgroup_manager(action="list_ad_groups", campaign_id="20002", customer_id="123-456-7890") -> bid_keyword_manager(action="get_keyword_bids", campaign_id="20002", customer_id="123-456-7890", date_range="LAST_30_DAYS"); "I found the keyword in Northwind Outdoor's **Generic - Search** campaign, **Trail Shoes** ad group. I haven't changed anything yet. | Field | Value | |---|--..."`

</details>


**UNCHANGED (0)** ✅

→ Pin to `claude-opus-4-5-20251101` until resolved, or review the full diff above. Its vendor shuts it down on 2027-01-22, so a pin lasts only until then.

<sub>coverage: inert this run -- semantic judge (no `judge_model` configured)</sub>