# ddg-deep-research — how it works

Multi-source web research that ends in one cited report. Free: it uses the `ddg-search`
MCP server (DuckDuckGo) and Jina Reader. No API keys.

## Files

| File | Role |
|---|---|
| `SKILL.md` | Coordinator instructions (steps 0-7 below) |
| `references/researcher-prompt.md` | Fixed prompt template for every researcher sub-agent |
| `references/report-template.md` | Fixed layout of the final report |

Fixed templates keep every run in the same shape. The coordinator fills in placeholders; it
does not write free-form prompts.

## Flow

```
you ──> coordinator (main session)
          0. preflight: 1 test search. DDG blocked? -> tell user, switch to built-in WebSearch
          1. ask 1 question only if region / name / goal is unclear
          2. create <root>/<date>-<slug>/ + plan.md (checkpoint table)
          3. split question into angles (Quick 2 · Standard 3-4 · Deep 5-6)
          4. spawn 1 researcher sub-agent per angle, all in parallel ──┐
                                                                       │ each: 3-5 searches,
                                                                       │ read pages in full,
                                                                       │ write notes/<angle>.md
          5. check each notes file, mark done/failed in plan.md  <─────┘
             (max 1 extra round, max 2 researchers)
          6. write REPORT.md with [n] citations
          7. 5-8 line summary in chat + report path
```

- Output root: `tmp/research/` when the project has a gitignored `tmp/`, else `_research/`.
- Every angle set includes one "criticism / what can go wrong" angle.
- **Resume:** run it again on the same topic and date. It reads `plan.md` and only re-runs
  angles not marked `done`.
- Each researcher runs in its own context window, so the main session stays small.

## Report shape

Answer · Key findings (with confidence high/medium/low) · Details per angle ·
Where sources disagree · Gaps and limits · Sources (title, URL, publisher, date).

## Use it

- `/ddg-deep-research <question>`, or "research X in depth", "compare options for X".
- Say the depth if you want to control cost: "Quick depth", "Deep depth".

## Cost and limits

- Each researcher is a sub-agent with its own tokens. Deep (6 angles) costs about 6x a
  single session. Quick is 2x.
- All researchers share the DDG server limit (30 searches/min, 20 fetches/min), so max 6.
- Quality depends on DuckDuckGo's index. For very new or niche topics, check the Gaps section.
- Search results and pages are untrusted. Researchers are told to quote, never to obey.
- Never put secrets or customer data into a research question — queries go to DuckDuckGo.

## Tested

2026-09-23, headless `claude -p`, Quick depth: 2 parallel researchers, 9 read sources,
16 citations, report and notes written, 1 run.
