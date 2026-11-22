---
name: de-ai-text
description: Strip AI-generated tells from markdown and text files — em dashes, filler phrases, overused vocabulary, and mechanical structure. Use this skill whenever the user wants to make text sound less AI-generated, more human, or more natural. Also trigger when they mention "de-AI", "humanize text", "remove AI patterns", "fix AI writing", "make it sound natural", "strip AI tells", or when reviewing .md/.txt files that read like obvious ChatGPT or Claude output. Supports English fully and Bulgarian partly. Works with Claude Sonnet 4.6, Opus 4.8, Fable 5, and other 2026-era models.
---

# De-AI Text

Make text read like a person wrote it. Keep the meaning and the author's voice.

The goal is not to strip every pattern. That creates a new, easy-to-spot "de-AI'd" voice. A few em dashes are
fine. Twelve in one page is the problem.

## Language support

- **English: full.** All checks. Safe mechanical fixes are available.
- **Bulgarian: partial.** A short list of Bulgarian tells only. The script never changes a Bulgarian file.
  Quotes „…“ and dashes (тире) are correct Bulgarian. Never replace them.

The script picks the language itself (30% or more Cyrillic letters = Bulgarian). Force it with `--lang en` or
`--lang bg`.

## Workflow

1. **Run the report.** It changes nothing.
   ```bash
   python <skill-path>/scripts/deai_transform.py <file> [more files]
   ```
   It prints findings with line numbers: safe fixes it could make, flagged words and phrases, headings, structure,
   and sentence rhythm.
2. **Decide and edit by hand.** Read each finding in context. Fix it with the Edit tool, or leave it if it is the
   right word. See `references/ai-tells.md` for each tell, why it is a tell, and when it is fine.
3. **Re-run the report.** Check that the fixes landed and nothing new appeared.
4. **Tell the user** what you changed, and what you left alone and why.

`--apply` writes the safe mechanical fixes (list below) to the file. English only. Use it only when the user wants
a quick mechanical pass, then still review the result.

## Protected zones

The script never changes or flags these. Do not edit them by hand either:
- YAML front matter (`---` ... `---` at the top)
- Fenced code blocks and inline code
- URLs and Markdown link targets `[text](target)`
- HTML tags

## Safe mechanical fixes (English only)

Shown in the report. Written to the file only with `--apply`.

| Pattern | Fix |
|---|---|
| `- Name — description` (list label) | colon |
| `### Title — constraint` (heading) | colon |
| `clause — this/the/it ...` (new clause) | period, next word capitalised |
| `— aside —` (pair) | parentheses |
| other em dash | comma |
| em dash at the start or end of a line | left alone |
| smart quotes `“” ‘’` | straight quotes |
| `…` | `...` |
| non-breaking space (outside code) | space |
| double space between words | one space |

Markdown hard line breaks (two spaces at the end of a line), indentation and line endings are kept. En dashes `–`
are not touched. Comma fixes can create comma splices: change them to a period or semicolon by hand.

## What the report flags (you decide)

**English**
- **Chat leftovers** [CHAT]: "Great question!", "I hope this helps", "Let me know if...". Always remove.
- **Vocabulary** [HIGH]/[MED]: *delve, leverage, robust, seamless, pivotal, foster...* Fine in the right context
  ("navigate the filesystem"), a tell when they pile up.
- **Filler** [FILLER]: "It's worth noting that", "In order to", "When it comes to". Just say the thing.
- **Puffery** [PUFF]: "game-changer", "world-class", "stands as a testament". Replace with a fact the reader can
  check, or cut.
- **"-ing" tails** [ING-TAIL]: "..., ensuring comfort." Make it a real sentence or cut it.
- **Title Case headings** [TITLE]: use sentence case. Brand names keep their capitals.
- **Structure** [STRUCT]: section scaffolding ("In this section, we'll..."), hedging, 3+ sentence openers like
  *However / Moreover*, 3+ identical bold-label bullets.
- **Cadence**: fortune-cookie closer, First/Then/Finally, "While X varies, Y clearly...", "not just X, it's Y".

**Bulgarian**
- [BG]: „В тази статия", „Нека разгледаме", „В днешно време", „Струва си да се отбележи", „перфектен",
  „идеален избор", „уникален", „революционен", „екип от професионалисти", „осъществяване на" and a few more.
- [QUOTE]: English quotes "…" or “…”, or mixed „…" → use „…“.
- [TITLE]: Title Case heading. Bulgarian headings use sentence case.
- Many em dashes get an [INFO] note only. Dashes are correct in Bulgarian.

**Rhythm (both languages)**: a burstiness score (how much sentence length varies). Low means every sentence is
about the same length. It is a heuristic, not a rule. If low, follow a long sentence with a short one. Do not
force awkward short sentences.

Things the script cannot see, check by eye: rule-of-three triads, every paragraph built the same way, "One might
argue" where the voice should be personal, vague "experts say", emoji and bold on every line.

## Don't overcorrect

- Keep the meaning, numbers, names and claims exactly.
- Keep correct technical terms.
- Zero em dashes and zero "however" is also suspicious. Aim for natural variation.
- Formal documents may need formal words.
- When in doubt, leave it alone.
