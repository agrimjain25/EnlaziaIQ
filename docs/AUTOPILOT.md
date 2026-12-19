# Autopilot: multi-agent rule maintenance

Code: `backend/autopilot.py`. UI: `/admin` (rule desk). Tests: `tests/test_autopilot.py`.

## What problem it solves

Benefit rules change. Without monitoring, a correct rule pack silently becomes wrong. The autopilot watches official sources, drafts rule updates, checks them, and queues them for a person. It never decides eligibility and never changes a live rule without human approval.

## Workflow

| Step | Agent | What it does |
|---|---|---|
| 1 | Watcher | Fetches each pack's official source (https only), hashes the text, compares with the stored hash. First sight only records a baseline. Homepage-only sources are skipped with `needs_document`. |
| 2 | Scout | Reads listing pages named in `SCOUT_SOURCES` (https, `.gov.in` / `.nic.in` only), finds scheme-like links, fetches them, and classifies each as a scheme or not (model if available, keyword fallback otherwise). |
| 3 | Drafter | Turns the official text into rules with verbatim quotes (`ingest_assist`). Rules with bad quotes, facts or values are rejected. |
| 4 | Critic | Separate check: blocks drafts made by the offline matcher, drafts that drop existing conditions, text longer than the drafting limit, and drafts a sceptical model review does not approve. Without a model key it blocks everything. |
| 5 | Tester | Generates boundary cases from the rules (met, each limit crossed, each fact missing) and checks the engine returns eligible, not eligible, unknown as expected. Also lists existing regression cases whose outcome would change. |
| 6 | Triage | Re-runs user "this is wrong" reports against the engine and queues them with a likely cause. |
| 7 | Human | Reviews in `/admin`, may edit the benefit text and rules, approves or rejects. Approval marks the pack `reviewed` by that reviewer and makes it live. A blocked draft needs an explicit override. |

The orchestrator wraps every step with retry and backoff, timing and a trace entry. One failed step never stops the cycle. A lock prevents overlapping runs.

## Setup

```
ADMIN_TOKEN=<long random value>   # required for /admin; empty disables it
GEMINI_API_KEY=<key>              # needed for the Critic to approve anything
AUTOPILOT_HOURS=24                # 0 = only when "Run agents now" is pressed
SCOUT_SOURCES=https://...gov.in/...,https://...nic.in/...
```

Run one cycle and print the trace: `python -m backend.autopilot`.

Only public official text and the pack's own rules are sent to the model. Triage reads user reports locally from the database and does not send them to the model.

## Limits

- 11 of 26 packs still cite a portal homepage, not a guideline document. The Watcher skips them until a real document link is set (in `build_data.py`, or in the rule desk for the Watcher only).
- 7 packs use either/or or conditional rules (PMEGP, Lek Ladki, AIF, NMMSS, SCSS, Mudra, Stand-Up India). They are flagged for hand editing instead of being auto-drafted.
- Official HTML pages that show a changing date or banner would look "changed" every day. Prefer a PDF link where one exists.
- Not yet run against live government sites. Tests mock the fetch.
- Needs a Gemini key for a meaningful Critic. The Critic uses the same model family as the Drafter, so it is a second look, not an independent authority.
- Approved changes are applied in process memory and saved in SQLite. With several worker processes, restart or reload so all pick up the change. Single instance today.
- Human approval is a deliberate design choice: the agents propose, a person decides. The system never publishes a rule change on its own.
