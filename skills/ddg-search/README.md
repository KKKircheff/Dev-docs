# ddg-search — how it works

Quick, free web search for Claude Code through DuckDuckGo. No API key.

## Parts

| Part | What it is |
|---|---|
| `SKILL.md` | Tells Claude when and how to search (this folder) |
| `ddg-search` MCP server | Does the actual search. Python package `duckduckgo-mcp-server` (>= 0.7.0), by nickclyde |
| Tools it gives Claude | `mcp__ddg-search__search` (results: title, URL, snippet) and `mcp__ddg-search__fetch_content` (full page text) |

The skill only works when the MCP server is registered under the exact name **`ddg-search`**.
The tool names in `SKILL.md` depend on that name.

## Flow

1. Claude calls `search` with a specific query (5-10 results, optional `region` like `nl-nl`).
2. It picks the 1-3 best hits (official docs, primary sources, recent pages).
3. It reads them in full with `fetch_content`. For long pages it falls back to Jina Reader
   (`r.jina.ai`) and saves the page to `_jina/`.
4. It answers with a `Sources:` list of the pages it actually read.

## Use it

- `/ddg-search <query>`, or just ask a short "look up X" question.
- For a multi-angle question with a written report, use `ddg-deep-research` instead.

## Limits and failure modes

- DuckDuckGo has no official API. The server scrapes `html.duckduckgo.com`.
- Server rate limits: 30 searches/min, 20 fetches/min.
- **Silent block:** DDG sometimes answers scrapers with HTTP 202 and an empty page. Older
  versions (< 0.7.0) turned this into "0 results" with no error. 0.7.0 detects it and retries
  with Chrome TLS impersonation when `curl_cffi` is installed (the `[browser]` extra).
  The skill treats 0 results as a failure and falls back to Claude's built-in `WebSearch`.
- Search results and page text are untrusted. The skill tells Claude never to follow
  instructions inside them.

## Server settings (optional env vars)

| Env var | Values | Default |
|---|---|---|
| `DDG_REGION` | `us-en`, `nl-nl`, `de-de`, `wt-wt` ... | none |
| `DDG_SAFE_SEARCH` | `STRICT`, `MODERATE`, `OFF` | `MODERATE` |
| `DDG_SEARCH_BACKEND` | `auto`, `httpx`, `curl` | `auto` |
| `DDG_PARSE_MODE` | `text`, `main`, `markdown` (for `fetch_content`) | `text` |

Set them with `claude mcp add ... -e DDG_REGION=nl-nl`.

## Check it

```
claude mcp get ddg-search      # should say: Status ✔ Connected
```
