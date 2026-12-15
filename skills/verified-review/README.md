# verified-review

A code review skill for Claude Code, for JS/TS projects.

**The idea:** one AI reviews your changes. A second, independent AI then tries to prove each
finding wrong. You only see the findings that survive. This cuts false alarms.

## How it works

1. **Snapshot.** It saves the exact diff of your changes (local changes, a branch, or a GitHub PR).
2. **Mechanical checks.** It runs your typecheck, lint and build. No AI. These are certain.
3. **Lenses.** Read-only review agents each look at the code in a different way:
   `rules-correctness`, `blast-radius`, `wildcard`, and (optional) `privacy`.
4. **Triage.** The main session merges and de-dupes the findings.
5. **Verifier.** An independent Opus agent checks every finding against the code.
   Each one comes back `CONFIRMED`, `PLAUSIBLE` or `REJECT`. A reject needs proof.
6. **Report.** You get confirmed findings first, then plausible ones.

It never commits, pushes, or posts to GitHub. `--fix` edits only your working tree.

## Install

1. Copy this folder to `~/.claude/skills/verified-review/`.
2. Copy the two files in `agents/` to `~/.claude/agents/`
   (or to `<your-repo>/.claude/agents/`).
3. Add `tmp/` to your repo's `.gitignore`. The skill writes its snapshot there.
4. Optional but recommended: copy `reference/project-rules.template.md` to
   `<your-repo>/.claude/verified-review.md` and fill it in. Without it, you get a generic review.

For PR mode you also need the GitHub CLI (`gh`), logged in.

## Use

```
/verified-review                      # your local changes
/verified-review --staged             # only what the next commit would hold
/verified-review --branch             # everything this branch adds on top of main
/verified-review <PR url>             # an open PR of this repo
/verified-review <PR url> check auth  # ...with a focus note
/verified-review --effort medium      # cheaper: skips the extra new-findings round
/verified-review --fix                # after the report, fix CONFIRMED findings
```

Start it in a fresh session. It is only run by you (`/verified-review`), never by itself.

## Cost

The default effort is `high`. It runs 3 to 4 Sonnet/Opus lenses, an Opus verifier, and one
extra Opus round. That is not cheap. Use `--effort medium` or `low` for small changes.

## Safety

- Secret files (`.env`, keys, `.npmrc`, ...) are never read. They are reported as a finding.
- In PR mode the PR title, body and comments are not read (they can hold prompt injection).
- Rules always come from your own checkout, so a PR cannot weaken the rules it is judged by.
- In PR mode, build/lint scripts only run if the PR author is an owner, member or collaborator.

## Credits

Checklist items and patterns are adapted from open-source work:
[Open Code Review](https://github.com/alibaba/open-code-review) (Apache-2.0),
[Cloudflare security-audit-skill](https://github.com/cloudflare/security-audit-skill) (MIT),
[Anthropic claude-code-security-review](https://github.com/anthropics/claude-code-security-review) (MIT).
