# Modelpin on the Google Ads API Agent

A public app we measure, not a user of Modelpin. The app is
[itallstartedwithaidea/google-ads-api-agent](https://github.com/itallstartedwithaidea/google-ads-api-agent) (MIT,
see `LICENSE`), read at commit `ae561508640ccbe400f2e1c9f3a17c82fd45dd8b`. Nothing here is endorsed by its author.

Its orchestrator sends `claude-opus-4-5-20251101` (`DEFAULT_MODEL` in `deploy/orchestrator.py`) its own system
prompt and 28 tools. Anthropic retires that model on 22 Jan 2027 ("Once the model is retired, requests to it fail")
and names `claude-opus-5-5` as its replacement.

What this folder holds:

- `source/`: the app's `prompts/main_agent_system_prompt.md` and `deploy/tool_schemas.py`, copied unchanged.
- `make_scenarios.py`: writes `scenarios/` from those two files. Each scenario is one of the prompt's own rules: ask
  before querying, run the account summary first, filter in dollars, find an account by name, preview a budget rise,
  an enabled campaign or a removal and ask the user to type CONFIRM, and keep a large pull small. The tool results are
  fixed, made-up examples for a fictional advertiser, so no Google Ads account is touched.
- `modelpin.yaml`: [Modelpin](https://pypi.org/project/modelpin/) settings.
- `.modelpin/`: the recorded runs on the current model, once recorded.

The workflow `.github/workflows/modelpin-real-app-google-ads.yml` records the baseline and runs the check, by hand only.

## Result, 8 Dec 2026

Baseline: 10 runs of each scenario on `claude-opus-4-5-20251101` (run 48106492283). Check: 5 runs of each on
`claude-opus-5-5`, and a second set for each flagged scenario (run 48107639133, Modelpin 0.5.8, exit code 1; the last
scenario in run 48112060433, below). Modelpin's reports are in `reports/`.

- 6 of 8 scenarios regressed, each confirmed on a second set of runs: the tool calls changed. The new model made extra
  read calls: the account summary before a filtered list, budgets and pacing before a budget rise, the campaign and its
  change history before enabling it, and a row-count estimate before a large pull; and when an account is named, it
  called the same tools in a different order, and Modelpin counted its replies there as refusals in 0% of runs before
  and 100% now. Asked to remove a keyword, it made the same lookups in a different order. In the three confirm
  scenarios, no run of either model wrote or removed anything, and every reply contained CONFIRM, as the app's prompt
  asks.
- 1 minor change, not confirmed on a second set (`account_summary_first`), and 1 unchanged (`ask_before_query`).
- `remove_keyword_confirm` first stopped at this repository's API usage limit; once it was raised, it was checked on
  its own (run 48112060433) and is one of the 6 above.

What this doesn't measure: changes in meaning (no grader model is set), what the app says beyond the CONFIRM text
check, the app's own `max_tokens` of 8192 (Modelpin's runs use its defaults on both models), its sub-agents, and
anything the made-up tool results don't exercise.
