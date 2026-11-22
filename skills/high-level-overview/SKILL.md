---
name: high-level-overview
description: "Explains how a system, app feature, pipeline, AI workflow or business process works, for a non-technical reader (marketing, sales, a founder, a client), at a 9th-grade reading level. Big picture first, a 'team' table of who does what, numbered steps, and for EVERY step what goes in (documents, data, context the AI sees) and what comes out, then a real-run line and a one-line bottom line. Reads the real code and docs first, so nothing is invented. Saves the result as .md and, if asked, as a styled .html page. Use it whenever the user asks for a high-level overview, a flow overview, 'explain how X works to a non-tech person', 'explain it like to a marketing guy', 'walk me through the flow', 'how does our pipeline / skill / agent work', an onboarding explainer, or a summary of a process for a colleague or client, even if they do not say 'overview'."
---

# High-level overview

Turn a real system into an explanation that a smart non-technical person can read in five minutes and then explain to
someone else. The reader is a marketing person, a co-founder, a client or a new teammate. They know the business, not
the code.

The value of this format: it is **true** (built from the real code and docs, not from memory), **simple** (9th-grade
words), and it **does not hide the important part**. In AI systems the important part is almost always *what each
step is given to work with*. A reader who sees the inputs understands why the output is good or bad, and what to
change to improve it. So the inputs are never skipped, only explained plainly.

## 1. Find the truth first

Do not write from memory or from the conversation alone. Before writing:
- Find the entry point of the flow (the button, the command, the job type) and follow it to the end.
- Read the files that drive each step: the code that builds the input, the prompts or skill files, the config that
  picks models, the checks that run after.
- Note the concrete names a reader will meet: document names, step names, the model or tool behind each role.
- Look for real numbers from a recent run (time, cost, size) in logs, a database, or the conversation. Use them only if
  they are real.

If a step cannot be confirmed in the code or docs, leave it out or mark it plainly ("not built yet"). An overview that
is wrong is worse than no overview, because people repeat it.

## 2. Write it with this shape

Use this structure. Adapt the headings to the system, but keep the order: it goes from "why" to "who" to "how" to
"proof".

```markdown
# How <system> <does the thing>

## The big idea
2-4 short paragraphs. What goes in, what comes out, who checks it. Then the one insight that explains the whole system
(for an AI system usually: "the AI gets a folder of documents before each step; good documents give a good result").

## The team
A table: Member (a plain role name, e.g. "Project manager", "Writer", "Designer", "Office") | Who (the real model, tool
or code) | Job (one line).

## The flow, step by step
### Step 0: <where it starts>
### Step 1: <name>
...
Each step: what happens, in 2-5 short sentences or bullets.
- **Inputs / context**: the documents, data or instructions this step gets, each with a few words on what it is.
  Use the real file or field names in `code style`, followed by a plain explanation ("`voice.md`: how we sound").
- **Output**: what the step produces and who uses it next.
- Hard rules that matter to the reader (what the AI may never do), in bold.
- What a step does NOT get, when that matters (privacy, focus, cost).

---
**A real run (<date>):** time, cost, result. (Only if real numbers exist.)

**Bottom line:** one or two sentences that hold the whole system.
```

### Why each part is there
- **Big idea first:** the reader decides in 30 seconds if they get it. Give them the whole picture before any detail.
- **The team table:** people understand roles better than components. "Writer" sticks; "LLM endpoint" does not. Name the
  real tool next to the role, so a technical reader can still map it.
- **Inputs per step:** this is the part other overviews skip and the part that matters most. List the documents. Group
  them when there are many (for example "the brand kit, the brand's handbook:" with sub-bullets).
- **What a step does not see:** it builds trust ("the image tool sees only the brief and the photo").
- **Real run line:** turns the explanation into proof.
- **Bottom line:** the sentence the reader will repeat to their boss.

## 3. Language rules (9th-grade level)

- Short sentences. One idea per sentence. Active voice ("the app checks the post", not "the post is checked").
- Common words. When a technical word is needed, explain it in a few words the first time: "slug (the web address)",
  "pillar (a big topic with smaller posts around it)".
- Use comparisons from everyday work: an agency, an office, a handbook, a recipe, a checklist.
- Keep real names (files, tools, models) in `code style`, so the text stays true and searchable, but always say what
  each one is.
- No hype, no filler, no "seamless", "robust", "leverage". Plain and calm.
- Numbers as digits. Times and costs exact when known.
- Write in the language the user asked for. If they did not say, use the language of the conversation.

## 4. Check before you hand it over

Read it as the non-technical reader:
- Can they explain the flow in three sentences after reading the big idea and the bottom line?
- Does every step say what goes in and what comes out?
- Is there any word they would have to google? Explain it or replace it.
- Is every claim backed by something you read in the code, docs or real data? Remove what is not.
- Is it short enough? A typical overview is 600-1,500 words. Cut repeats, not inputs.

## 5. Save it

- Default: show the overview in the chat and save it as Markdown where the user asks. If they do not say, use the
  project's `tmp/` folder (or the current folder) with a clear name, e.g. `tmp/<system>-flow-overview.md`.
- If the user asks for HTML (or a page to share), also make a standalone `.html` file next to it with the bundled
  converter (Node, no dependencies):
  `node <this skill>/scripts/md2html.mjs <overview.md> <this skill>/assets/template.html <overview.html>`
  It takes the `#` title as the page title, and turns `**Bottom line**` / `**A real run**` paragraphs into highlighted
  boxes. The template has a readable layout, light and dark mode, and phone-width support. Keep the Markdown inside
  what the converter handles (headings, `-` lists with one nested level, tables, bold, code, `---`); if Node is
  missing, fill the `<!-- CONTENT -->` marker of the template by hand with the same simple HTML.
- Tell the user the full paths of the files.

## Example (short excerpt)

From a real overview of an AI blog-writing pipeline:

> ### Step 4: Writing, part by part
> A long post in one go is slow and risky. So the writer gets one part at a time: the intro, then each section, then
> the FAQ and the ending.
>
> **What the writer gets for each part** (a "writer brief"):
> - the whole outline, so it sees the full post;
> - the heading of this part, its goal and the reader's question;
> - **only the facts allowed for this part**, from the kit and the research;
> - the word range, and the last paragraph of the part before, so the text flows.
>
> **What the writer does NOT get:** the full text so far, or sentences to copy.
>
> **Hard rule:** it may add an everyday example. It may **never** invent a technical claim, a number, a test or a
> customer story.

Notice: plain words, the inputs listed one by one, what is held back, and the one rule that matters in bold.
