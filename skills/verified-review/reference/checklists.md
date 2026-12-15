# Review checklists

Read the sections that match the files you review. Every finding still needs a concrete
failure scenario; a checklist line is a place to look, not a finding by itself.

Project-specific names (access helpers, folder rules) come from the project rules file
(`.claude/verified-review.md`). When it names a helper, use that. When it does not, look
for the project's own pattern before you decide a control is missing.

## Contents

1. Correctness (all code)
2. Security (all code)
3. Known pitfalls
4. Personal data / data protection by design
5. TypeScript / React / Next.js (only what the linter and `tsc` cannot catch)
6. Instruction docs (AGENTS.md, CLAUDE.md, skills, runbooks, hooks, workflows)
7. Privacy flags — data lifecycle (privacy lens, only when privacy is on)
8. AI boundary and data isolation (agents, tools, memory, retrieval)

## 1. Correctness (all code)

- Logic errors, unhandled edge cases, off-by-one, race conditions.
- Unhandled promise rejections, floating (un-awaited) promises.
- A changed function whose behaviour, return value, thrown errors or units changed while
  a caller still relies on the old behaviour.

## 2. Security (all code)

- Secrets or keys committed in plaintext.
- Unsanitized user/tool input reaching an LLM prompt (prompt-injection surface), a database
  query (SQL, Cypher, NoSQL filter), a shell command or a file path.
- SSRF or exfiltration via server-side `fetch` — a URL chosen by a user or a model, with
  no allowlist.
- XSS in web UI; rendering model output (markdown, HTML, links, images) without
  sanitising.
- Auth checks that can be bypassed; identity taken from anything but the verified request
  context; a route touching someone's data without an ownership gate.
- Access filtered in application code instead of in the query; an empty permission-filtered
  result that reveals whether a hidden resource exists; the access rule re-implemented
  instead of imported from the project's shared access helper (see the rules file).
- A guardrail or middleware registered for a phase it does not implement (for example an
  input-only check wired as if it also checked output).
- A check that guards one path of an action but not its siblings (retry, batch, stream,
  queued job) — see §8 "Sibling paths".

## 3. Known pitfalls

Cross-check against the pitfalls section named in the rules file, and any
`AGENTS.md`/`CLAUDE.md` you were given. Flag a change that reintroduces something already
fixed. With no pitfalls section, skip this.

## 4. Personal data / data protection by design

Use this when a change **introduces or widens a personal-data flow** (user content, prompts,
emails, profile, memory records, tokens). Check the safeguard for *that* flow:

- **PII in logs/telemetry** — `console.*`, tracing spans, or error payloads that emit user
  content, emails, prompts, or tokens in plaintext (data minimisation). An audit log should
  hold a hash of the arguments, not the raw arguments.
- **Cross-border transfer** — personal data sent to a processor in another legal region
  (a third-party LLM provider, host, CDN or API) when the project's rules limit that.
- **Erasure & retention** — a new personal-data store (table, node, memory record, file)
  with no deletion path or no retention/TTL.
- **Minimisation** — a new field/table/tool collecting personal data beyond what the feature
  needs, or with no owner field to scope it.
- **Security of processing** — personal data at rest without row-level protection or an
  owner scope, or in transit without TLS.
- **Automated action / decision** — a tool that acts on the user's behalf or makes a
  consequential decision with no approval gate or audit entry.

**Bug or flag?** A gap that causes a concrete leak or a failed erasure (a specific input or
state → personal data exposed, or left behind after a delete that should have removed it)
is a **bug** finding. A question whether stored data is *needed at all*, or whether it
should expire, is a **privacy flag** — see §7.

## 5. TypeScript / React / Next.js (only what the linter and `tsc` cannot catch)

A linter and `tsc` already enforce `var`, `==`, `any`, unused variables and formatting — do
not report those.

- **Render side effects** — API calls, DOM writes or subscriptions during render.
- **`useEffect`** — missing or wrong dependencies; a listener, timer, subscription or
  request started without a cleanup function.
- **Async in loops** — independent awaits run one by one where `Promise.all` fits; or
  `Promise.all` over operations that depend on each other.
- **Code injection** — `eval`, `new Function()`, string forms of `setTimeout`/`setInterval`,
  `innerHTML`/`dangerouslySetInnerHTML` with untrusted input.
- **Prototype mutation** — changing `Array.prototype`, `Object.prototype` and the like.
- **Server/Client boundary** — server-only code (secrets, service-role database clients,
  node APIs) imported into a `"use client"` module; a non-serialisable prop passed from a
  Server to a Client Component.
- **Framework version** — check the framework's docs, or a local `AGENTS.md`, for the
  version in use before trusting a remembered API (file names and conventions change
  between major versions).

Items in this section are adapted from the TS/JS/React ruleset of Open Code Review
(<https://github.com/alibaba/open-code-review>, Apache-2.0).

## 6. Instruction docs (AGENTS.md, CLAUDE.md, skills, runbooks, hooks, workflows)

Review these like code. Ask: does the new text instruct a person or an agent to do
something wrong, unsafe or contradictory to another rule? Examples: a runbook step that
disables a security control and leaves it off, a skill that grants broader tool
permissions than it needs, a hook that skips verification.

## 7. Privacy flags — data lifecycle (privacy lens)

A privacy flag is not a bug. It says: *this change stores X; here is a smaller way; the
owner decides.* Treat names, identifiers and unrestricted free text as possible personal
data. A column or field name alone cannot settle whether something is personal data.

Look at every change that **persists or transmits** data: a table, column, graph node or
property, seed write, cache, file, log line, telemetry span, or a call to an external
service — including code that starts writing to an **existing** store. Flag:

- **Copy of data held elsewhere** — text, names or fields copied from another store
  (a users table, a search index, a graph) instead of keeping the id and fetching on
  demand. Name the original store.
- **Unrestricted free text** — a field a person can fill with anything (notes, comments,
  reasons). Its content cannot be controlled, so ask for a retention rule.
- **Denormalised identity** — a name, email or role stored beside a person id that could be
  resolved at read time.
- **Append-only with person ids** — an event or audit table that can never be deleted from,
  with no stated plan for erasure (pseudonymise, or a documented legal reason to keep).
- **Unbounded growth** — a table or log that grows every run or request with no clean-up.
- **Outside the erasure path** — a new store that holds personal or company data and that
  no deletion flow (user delete, document delete, customer offboarding) reaches.

Every flag states: what is stored (file:line), where the original lives if it is a copy,
the smaller alternative (id only · fetch on demand · retention period · purge on a state
change), and the decision the owner needs to make.

Accepted flags live in the privacy inventory file named in the rules file (default
`docs/privacy/data-inventory.md`). The **lens does not read that file** — knowing a store
is "accepted" is framing that suppresses detection. The orchestrator matches flags against
it in triage.

## 8. AI boundary and data isolation (agents, tools, memory, retrieval)

Main risk: company data crossing a permission line through the agent. A finding names the
code path and the data or tool the requester could not reach, or the action they never
asked for or approved.

- **Injection needs a crossing.** Untrusted text (document, email, web page, tool result)
  counts only when it crosses one of those lines. Name the path.
- **A prompt is not a wall.** Only deterministic code enforces: query filter, ownership
  gate, allowlist, scoped credential.
- **Confused deputy.** Code that runs with a service key (a vector store adapter, a search
  tool) must scope each query to the requesting user through the project's access helper.
  A shared key with a per-user filter in the query is fine.
- **Action binding.** Content makes the agent send, write, delete or introduce without a
  request for that exact action; or an approval runs with other arguments, another target,
  or in a later turn.
- **Tool arguments are input.** The schema checks shape, not permission. Follow each
  model-chosen field to its query, path, URL or side effect.
- **Memory poisoning.** A model summary or tool result saved to memory later steers another
  task, user or more privileged session. Name the writer and the later reader.
- **Context bleed.** History, embeddings, retrieval or caches keyed without owner or company.
- **Sub-agents get the least.** A sub-agent (research agent, sandbox worker/controller) gets
  more session, credentials or memory than it needs, or its result is trusted on return.
- **Model output to a sink** (HTML, markdown, links, images) — sanitise it.
- **An owner field is not isolation.** Find the query, row-level policy or key that enforces
  it on every read and write path, background jobs, seed and migrations included.
- **Copies keep old permissions.** After a revoke or delete, can an index, cache, preview,
  export or log still be found or returned?
- **Search as an oracle** — also via derived copies and aggregates: counts, filters,
  ordering, error text, "not found" vs "no access".
- **Delete and revoke reach every copy**, queued work and retries included. A concrete leak
  is a bug here; "should this be stored at all" is a §7 flag.
- **Sibling paths.** Direct call, retry, batch, stream, queued job, resumed session: the
  strongest check runs on every path, after arguments are final, before the side effect.

Ideas adapted from Cloudflare's security-audit-skill (`AI-AND-LLM.md`,
`DATA-ISOLATION-AND-LIFECYCLE.md`; <https://github.com/cloudflare/security-audit-skill>, MIT).
