<!--
Copy this file to  <your-repo>/.claude/verified-review.md  and fill it in.
Every section is optional. Delete what you do not need.
The skill reads this file from your own checkout, never from a PR.
-->

# verified-review project rules

## Checks

Commands to run before the review (certain checks, no AI). Leave empty to auto-detect
`typecheck`, `lint` and `build` scripts from `package.json`.

```
npm run typecheck
npm run lint
```

## Folder rules

One row per path. The reviewers check the changed files against these.

| Path prefix | Rule |
|---|---|
| `src/domain/**` | No imports from `src/infra/**` or any vendor SDK. Pure logic only. |
| `src/app/**` | Server code must not be imported into `"use client"` files. |
| `.env.example` | Placeholders only, never a real-looking secret. |

## Rule docs

Files the reviewers must read first. Default: root `AGENTS.md` and `CLAUDE.md`.

- `docs/architecture.md`

## Trusted access helpers

Where the shared auth / ownership / access-rule code lives. Reviewers compare new code
against it, and flag code that re-implements it.

- `src/lib/auth/can-access.ts`

## Known pitfalls

A file and heading that list bugs you already fixed. Reviewers flag a change that brings one back.

- `docs/pitfalls.md` — section "Pitfalls hit and fixed"

## Roadmap (optional)

A file that lists planned and deferred work. It is used only after detection, so a gap
that is already on the roadmap is reported as "Deferred", not as a bug. Leave empty to
skip the docs-sync check and the deferral gate.

- `docs/roadmap.md`

## Privacy

Off by default. Turn it on when your code stores personal data.

```
enabled: false
inventory: docs/privacy/data-inventory.md
```

The inventory is a table of data stores the owner has already decided to keep (store, field,
status `accepted`/`open`, retention, deletion path). The privacy lens never reads it. It is
used only to sort the flags after detection.
