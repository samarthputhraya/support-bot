# OpenAI record: does the API still serve gpt-4o and gpt-4.1?

One request per model, at most 1 output token, from `.github/workflows/modelpin-openai-record.yml`: each day
from 7 to 21 Jan 2027 (UTC), twice a day on 13 to 15 Jan, and by hand before that. OpenAI's deprecations page
gives these snapshots "Jan 14, 2027". Written from `openai-record.jsonl` after each run; never a reply or a key.

| When (UTC) | Model | Answered | HTTP status | Error | Run |
| --- | --- | --- | --- | --- | --- |
| 2026-12-10 17:57:09 | `gpt-4o` | yes | 200 |  | [48610271189](https://github.com/samarthputhraya/support-bot/actions/runs/48610271189) |
| 2026-12-10 17:57:10 | `gpt-4.1` | yes | 200 |  | [48610271189](https://github.com/samarthputhraya/support-bot/actions/runs/48610271189) |
| 2026-12-10 18:10:59 | `gpt-4o` | yes | 200 |  | [48613058106](https://github.com/samarthputhraya/support-bot/actions/runs/48613058106) |
| 2026-12-10 18:11:01 | `gpt-4o-2024-08-06` | yes | 200 |  | [48613058106](https://github.com/samarthputhraya/support-bot/actions/runs/48613058106) |
| 2026-12-10 18:11:02 | `gpt-4.1` | yes | 200 |  | [48613058106](https://github.com/samarthputhraya/support-bot/actions/runs/48613058106) |
| 2026-12-10 18:11:03 | `gpt-4.1-2025-04-14` | yes | 200 |  | [48613058106](https://github.com/samarthputhraya/support-bot/actions/runs/48613058106) |
| 2026-12-23 13:07:18 | `gpt-4o` | yes | 200 |  | [51339658411](https://github.com/samarthputhraya/support-bot/actions/runs/51339658411) |
| 2026-12-23 13:07:19 | `gpt-4o-2024-08-06` | yes | 200 |  | [51339658411](https://github.com/samarthputhraya/support-bot/actions/runs/51339658411) |
| 2026-12-23 13:07:20 | `gpt-4.1` | yes | 200 |  | [51339658411](https://github.com/samarthputhraya/support-bot/actions/runs/51339658411) |
| 2026-12-23 13:07:21 | `gpt-4.1-2025-04-14` | yes | 200 |  | [51339658411](https://github.com/samarthputhraya/support-bot/actions/runs/51339658411) |
