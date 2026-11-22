#!/usr/bin/env python3
"""
De-AI report: find AI writing tells in .md/.txt files.

Default: REPORT ONLY. The script prints findings with line numbers and changes
nothing. The model reads the report and edits by hand.

  python deai_transform.py [--lang auto|en|bg] [--apply] <file> [file ...]

--lang   auto (default) picks "bg" when 30% or more of the letters are Cyrillic.
--apply  writes the safe mechanical fixes to the file. English only: a Bulgarian
         file is never changed.

Safe mechanical fixes (English only, shown in the report, written only with --apply):
  - em dash -> colon / period / comma / parentheses (by context)
  - smart quotes -> straight quotes
  - ellipsis character -> three dots
  - non-breaking space -> regular space
  - double space between words -> one space
    (keeps Markdown hard line breaks and indentation)

Bulgarian: quotes „…“ and dashes are correct and are never changed. Only a
short Bulgarian list is reported (phrases, puffery, English quotes, Title Case).

Protected zones (never changed, never flagged): YAML front matter, fenced code,
inline code, URLs, Markdown link targets, HTML tags.

Python standard library only.
"""

import argparse
import re
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# English lists
# ---------------------------------------------------------------------------

HIGH_CONFIDENCE_WORDS = [
    "delve", "delves", "delving", "delved",
    "leverage", "leverages", "leveraging", "leveraged",
    "tapestry",
    "multifaceted",
    "comprehensive",
    "robust",
    "cutting-edge",
    "seamless", "seamlessly",
    "empower", "empowers", "empowering", "empowered",
    "holistic",
    "paradigm",
    "synergy", "synergies",
    "nuanced",
    "streamline", "streamlines", "streamlining", "streamlined",
    "bolster", "bolsters", "bolstering", "bolstered",
    "cornerstone",
    "catalyst",
    "pivotal",
    "foster", "fosters", "fostering", "fostered",
    "harness", "harnessing", "harnessed",
    "underscore", "underscores", "underscoring", "underscored",
    "elevate", "elevates", "elevating", "elevated",
]

MEDIUM_CONFIDENCE_WORDS = [
    "crucial",
    "facilitate", "facilitates", "facilitating",
    "utilize", "utilizes", "utilizing", "utilized",
    "innovative",
    "impactful",
    "actionable",
    "optimize", "optimizes", "optimizing", "optimized",
]

FILLER_PHRASES = [
    r"[Ii]t'?s worth noting that",
    r"[Ii]t'?s important to note that",
    r"[Ii]t should be noted that",
    r"[Tt]his is particularly important because",
    r"[Ii]n today'?s \w+ (?:landscape|world|environment)",
    r"[Aa]t the end of the day",
    r"[Ww]hen it comes to",
    r"[Ii]n order to",
    r"[Ll]et'?s dive in",
    r"[Ll]et'?s explore",
    r"[Ll]et'?s take a closer look",
    r"[Ww]ithout further ado",
    r"[Tt]hat being said",
    r"[Aa]s mentioned (?:earlier|above|previously)",
]

STRUCTURAL_PATTERNS = [
    (r"[Ii]n this section,? we'?ll (?:explore|examine|discuss|look at|cover)",
     "Section-intro scaffolding"),
    (r"[Aa]s we'?ve seen",
     "Back-reference scaffolding"),
    (r"[Ii]n conclusion",
     "Conclusion scaffolding"),
    (r"[Tt]o summarize",
     "Summary scaffolding"),
    (r"[Tt]here'?s no one-size-fits-all",
     "Hedging cliche"),
    (r"[Ww]hile there are many (?:approaches|ways|methods)",
     "Hedging opener"),
]

# Leftover chat phrases: almost never belong in a published text.
CHAT_LEFTOVERS = [
    r"\b(?:I )?hope this helps\b",
    r"\bGreat question\b",
    r"\bExcellent question\b",
    r"\bI'?d be (?:happy|glad) to\b",
    r"\bHappy to help\b",
    r"\bLet me know if you (?:have|need|want|would like)\b",
    r"\bFeel free to (?:reach out|ask|let me know|contact)\b",
    r"\bAs an AI\b",
    r"\bAs a language model\b",
    r"\bHere(?:'s| is) (?:a|an|the|your) (?:revised|updated|rewritten|improved|polished) (?:version|draft)\b",
    r"\bYou'?re (?:absolutely|completely) right\b",
    r"(?m)^(?:Certainly|Absolutely|Of course|Sure)!",
]

# Puffery / significance inflation: report only, the model decides.
PUFFERY = [
    r"\b(?:stands? as )?a testament\b",
    r"\bgame[- ]chang(?:er|ers|ing)\b",
    r"\bworld[- ]class\b",
    r"\bbest[- ]in[- ]class\b",
    r"\bstate[- ]of[- ]the[- ]art\b",
    r"\bunparalleled\b",
    r"\bunmatched\b",
    r"\brevolutioni[sz]e[sd]?\b",
    r"\brevolutionary\b",
    r"\btransformative\b",
    r"\bnext[- ]level\b",
    r"\bto the next level\b",
    r"\bmust[- ]have\b",
    r"\bunlock(?:s|ing)? (?:the (?:full )?(?:power|potential)|your)\b",
    r"\bever[- ](?:evolving|changing)\b",
    r"\bplays? a (?:key|vital|crucial|pivotal) role\b",
]

# "-ing" tail clause at the end of a sentence: ", ensuring comfort."
ING_TAIL = re.compile(
    r",\s+(?:ensuring|making|allowing|enabling|providing|creating|giving|helping|"
    r"highlighting|showcasing|reflecting|underscoring|emphasizing|emphasising|"
    r"contributing|fostering|offering|delivering|adding|leaving)\b[^.!?\n]*[.!?]",
)

EN_SMALL_WORDS = {
    "a", "an", "the", "and", "or", "but", "nor", "for", "so", "yet", "of", "in",
    "on", "at", "to", "by", "up", "as", "is", "it", "if", "vs", "via", "per",
    "from", "with", "into", "onto", "over", "than", "that", "off", "out",
}

# ---------------------------------------------------------------------------
# Bulgarian list (short, report only). Matching is Unicode-aware.
# ---------------------------------------------------------------------------

BG_PATTERNS = [
    (r"\bВ тази статия\b", "Intro scaffolding"),
    (r"\bНека разгледаме\b", "Intro scaffolding"),
    (r"\bВ днешно време\b", "Empty opener"),
    (r"\bВ днешния забързан свят\b", "Empty opener"),
    (r"\bСтрува си да се отбележи\b", "Filler (calque of 'worth noting')"),
    (r"\bВажно е да се отбележи\b", "Filler (calque of 'important to note')"),
    (r"\bВ заключение\b", "Conclusion scaffolding"),
    (r"\bДобър въпрос\b", "Chat leftover"),
    (r"\bперфект\w*", "Puffery"),  # перфектен, перфектна, перфектният ...
    (r"\bидеал\w* избор\b", "Puffery"),
    (r"\bуникал\w*", "Puffery"),
    (r"\bреволюцион\w*", "Puffery"),
    (r"\bнай-добр\w*", "Puffery"),  # най-добрият, най-добрата, най-добрите ...
    (r"\bекип от професионалисти\b", "Empty claim"),
    (r"\bосъществяване на\b", "Bureaucratic noun phrase"),
]

BG_SMALL_WORDS = {
    "и", "в", "във", "на", "за", "от", "с", "със", "по", "до", "към", "при",
    "без", "или", "но", "а", "че", "се", "да", "не", "е", "са", "как", "какво",
    "под", "над", "след", "пред", "между", "през", "чрез",
}

CYRILLIC = re.compile(r"[Ѐ-ӿ]")
LATIN = re.compile(r"[A-Za-z]")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def parse_protected_zones(text: str) -> list[tuple[int, int]]:
    """Return (start, end) ranges that must not be changed or flagged."""
    zones = []

    # YAML front matter at the very start
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            zones.append((0, end + 4))

    # Fenced code blocks
    for m in re.finditer(r"^```[^\n]*\n.*?^```", text, re.MULTILINE | re.DOTALL):
        zones.append((m.start(), m.end()))

    # Inline code
    for m in re.finditer(r"`[^`\n]+`", text):
        zones.append((m.start(), m.end()))

    # Markdown link targets: [text](target)
    for m in re.finditer(r"\]\([^)\n]*\)", text):
        zones.append((m.start(), m.end()))

    # Bare URLs
    for m in re.finditer(r"https?://[^\s\)>]+", text):
        zones.append((m.start(), m.end()))

    # HTML tags
    for m in re.finditer(r"<[^>\n]+>", text):
        zones.append((m.start(), m.end()))

    zones.sort()
    return zones


def in_protected_zone(pos: int, zones: list[tuple[int, int]]) -> bool:
    for start, end in zones:
        if start <= pos < end:
            return True
        if start > pos:
            break
    return False


def line_number_at(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def context_at(text: str, start: int, end: int, pad: int = 30) -> str:
    ctx = text[max(0, start - pad):min(len(text), end + pad)]
    return ctx.replace("\r", " ").replace("\n", " ").strip()


def strip_zones(text: str, zones: list[tuple[int, int]]) -> str:
    """Blank out protected zones but keep offsets and newlines."""
    chars = list(text)
    for start, end in zones:
        for i in range(start, end):
            if chars[i] != "\n":
                chars[i] = " "
    return "".join(chars)


def detect_language(text: str, zones: list[tuple[int, int]]) -> tuple[str, float]:
    plain = strip_zones(text, zones)
    cyr = len(CYRILLIC.findall(plain))
    lat = len(LATIN.findall(plain))
    total = cyr + lat
    ratio = cyr / total if total else 0.0
    return ("bg" if ratio >= 0.30 else "en"), ratio


def lines_summary(line_numbers: list[int], limit: int = 12) -> str:
    uniq = sorted(set(line_numbers))
    shown = ", ".join(str(n) for n in uniq[:limit])
    return shown + (", ..." if len(uniq) > limit else "")


# ---------------------------------------------------------------------------
# Mechanical fixes (English only)
# ---------------------------------------------------------------------------

def classify_em_dash(text: str, pos: int) -> str:
    """Pick the replacement for one em dash.

    Returns one of: 'colon', 'period', 'comma', 'skip'.
    """
    line_start = text.rfind("\n", 0, pos) + 1
    line_end = text.find("\n", pos)
    if line_end == -1:
        line_end = len(text)
    line = text[line_start:line_end]
    before_dash = text[line_start:pos].rstrip()
    after_match = re.match(r"[ \t ]*—[ \t ]*(.*)", text[pos:line_end])
    after_dash = after_match.group(1).strip() if after_match else ""

    # Dash at the start of a line (dialogue) or at the end of a line: leave it.
    if not before_dash or re.fullmatch(r"[-*+>]|\d+[.)]", before_dash) or not after_dash:
        return "skip"

    # Markdown list item "- Name — description": short label -> colon
    list_match = re.match(r"^[-*]\s+(.*?)$", before_dash)
    if list_match:
        label_part = list_match.group(1).strip()
        if len(label_part) < 60 and not re.search(r"\.\s|;\s|:\s", label_part):
            return "colon"

    # Heading "### Title — constraint"
    if re.match(r"^#{1,6}\s+", line):
        return "colon"

    # Enumeration item "(a) name — description"
    if re.search(r"\([a-z]\)\s+\S+$", before_dash):
        return "comma"

    # Clause joining: after the dash comes a word that starts a new clause
    clause_starters = re.compile(
        r"^(this|that|these|those|the|it|they|we|you|he|she|"
        r"which|don't|can't|won't|isn't|no |not |each (?!other))\b",
        re.IGNORECASE,
    )
    if clause_starters.match(after_dash) and re.search(r"[a-z]{2,}$", before_dash):
        return "period"

    return "comma"


def apply_mechanical_transforms(text: str) -> tuple[str, list[str]]:
    """Return (new_text, list of change descriptions). Pure: no file I/O."""
    changes = []
    zones = parse_protected_zones(text)

    # --- Paired em dashes -> parentheses -------------------------------
    # Only spaces/tabs around the dashes, never newlines (keeps lines intact).
    def replace_paired(m):
        dash1 = m.start() + m.group(0).index("—")
        dash2 = m.start() + m.group(0).rindex("—")
        if in_protected_zone(dash1, zones) or in_protected_zone(dash2, zones):
            return m.group(0)
        if m.start() == 0 or text[m.start() - 1] == "\n":  # dash opens the line
            return m.group(0)
        inner = m.group(1).strip()
        if re.search(r"\([a-z]\)", inner) or len(inner) > 250:
            return m.group(0)
        after = text[m.end():m.end() + 1]
        tail = "" if (after == "" or after in ".,;:!?)\n\r") else " "
        changes.append(f"  Line {line_number_at(text, m.start())}: paired em dashes -> parentheses")
        return f" ({inner}){tail}"

    result = re.sub(r"[ \t]*—[ \t]+([^—\n]+?)[ \t]+—[ \t]*", replace_paired, text)
    zones = parse_protected_zones(result)

    # --- Single em dashes -> context-aware replacement -----------------
    parts = []
    last = 0
    for m in re.finditer(r"[ \t ]*—[ \t ]*", result):
        dash_pos = m.start() + m.group(0).index("—")
        if in_protected_zone(dash_pos, zones):
            continue
        kind = classify_em_dash(result, m.start())
        if kind == "skip":
            continue
        replacement = {"colon": ": ", "period": ". ", "comma": ", "}[kind]
        parts.append(result[last:m.start()])
        parts.append(replacement)
        last = m.end()
        # Capitalise only the word right after a dash we turned into a period.
        if kind == "period" and last < len(result) and result[last].islower():
            parts.append(result[last].upper())
            last += 1
        changes.append(f"  Line {line_number_at(result, m.start())}: em dash -> {kind}")
    if parts:
        parts.append(result[last:])
        result = "".join(parts)
        zones = parse_protected_zones(result)

    # --- Character swaps outside protected zones -----------------------
    def swap_chars(src: str, mapping: dict[str, str], label: str) -> str:
        z = parse_protected_zones(src)
        out = []
        hit_lines = []
        for i, ch in enumerate(src):
            if ch in mapping and not in_protected_zone(i, z):
                out.append(mapping[ch])
                hit_lines.append(line_number_at(src, i))
            else:
                out.append(ch)
        if hit_lines:
            changes.append(f"  {label}: {len(hit_lines)} (lines {lines_summary(hit_lines)})")
        return "".join(out)

    result = swap_chars(result, {"“": '"', "”": '"', "‘": "'", "’": "'"},
                        "Smart quotes -> straight")
    result = swap_chars(result, {"…": "..."}, "Ellipsis char -> three dots")
    result = swap_chars(result, {" ": " "}, "Non-breaking space -> space")

    # --- Double spaces between words -> one -----------------------------
    # Only runs of spaces between two non-space characters. This keeps
    # Markdown hard line breaks (two trailing spaces) and line indentation.
    zones = parse_protected_zones(result)
    hit_lines = []

    def collapse(m):
        if in_protected_zone(m.start(), zones):
            return m.group(0)
        hit_lines.append(line_number_at(result, m.start()))
        return " "

    result = re.sub(r"(?<=\S) {2,}(?=\S)", collapse, result)
    if hit_lines:
        changes.append(f"  Double spaces collapsed: {len(hit_lines)} (lines {lines_summary(hit_lines)})")

    return result, changes


# ---------------------------------------------------------------------------
# Flags (report only)
# ---------------------------------------------------------------------------

def find_all(pattern, text, zones, flags=0):
    rx = pattern if isinstance(pattern, re.Pattern) else re.compile(pattern, flags)
    for m in rx.finditer(text):
        if not in_protected_zone(m.start(), zones):
            yield m


def flag_vocabulary(text, zones):
    flags = []
    for tag, words in (("HIGH", HIGH_CONFIDENCE_WORDS), ("MED ", MEDIUM_CONFIDENCE_WORDS)):
        for word in words:
            for m in find_all(r"\b" + re.escape(word) + r"\b", text, zones, re.IGNORECASE):
                flags.append(f"  Line {line_number_at(text, m.start())} [{tag}] \"{word}\": "
                             f"...{context_at(text, m.start(), m.end())}...")
    return flags


def flag_list(text, zones, patterns, tag, flags_re=0):
    out = []
    for p in patterns:
        for m in find_all(p, text, zones, flags_re):
            out.append(f"  Line {line_number_at(text, m.start())} [{tag}] \"{m.group().strip()}\"")
    return out


def flag_structural(text, zones):
    flags = []
    for pattern_str, label in STRUCTURAL_PATTERNS:
        for m in find_all(pattern_str, text, zones):
            flags.append(f"  Line {line_number_at(text, m.start())} [STRUCT] {label}: \"{m.group()}\"")

    transition_words = ["However", "Furthermore", "Moreover", "Additionally",
                        "Consequently", "Nevertheless", "Ultimately"]
    transition_lines = []
    for tw in transition_words:
        for m in find_all(r"(?:^|\n|[.!?] )" + tw + r"[,\s]", text, zones):
            transition_lines.append(
                f"  Line {line_number_at(text, m.end() - 1)} [STRUCT] Sentence-initial \"{tw}\"")
    if len(transition_lines) >= 3:
        flags.extend(transition_lines)
        flags.append(f"  -> {len(transition_lines)} transition-word openers total (3+ is a tell)")
    return flags


def flag_bold_bullets(text, zones):
    rx = re.compile(r"^[-*]\s+\*\*\w+.*?\*\*[:\s]", re.MULTILINE)
    bullets = list(find_all(rx, text, zones))
    if len(bullets) >= 3:
        lines = [str(line_number_at(text, m.start())) for m in bullets[:5]]
        return [f"  Lines {', '.join(lines)} [STRUCT] {len(bullets)} uniform bold-label bullets"
                " (vary the structure)"]
    return []


def flag_title_case_headings(text, zones, lang):
    """Markdown headings where every content word is capitalised."""
    small = BG_SMALL_WORDS if lang == "bg" else EN_SMALL_WORDS
    flags = []
    for m in find_all(re.compile(r"^#{1,6}[ \t]+(.+?)[ \t#]*\r?$", re.MULTILINE), text, zones):
        heading = m.group(1)
        words = re.findall(r"[^\W\d_][\w'’.-]*", heading)
        content = [w for w in words if w.lower() not in small]
        if len(content) < 3:
            continue
        rest = content[1:]  # first word is always capitalised
        if all(w[0].isupper() for w in rest) and not all(w.isupper() for w in rest):
            hint = "Bulgarian headings use sentence case" if lang == "bg" else "use sentence case"
            flags.append(f"  Line {line_number_at(text, m.start())} [TITLE] Title Case heading "
                         f"({hint}): \"{heading.strip()}\"")
    return flags


def flag_ing_tails(text, zones):
    out = []
    for m in find_all(ING_TAIL, text, zones):
        out.append(f"  Line {line_number_at(text, m.start())} [ING-TAIL] \"{m.group()[1:].strip()[:70]}\"")
    return out


def flag_bg_quotes(text, zones):
    """English quotes in Bulgarian text. Correct Bulgarian quotes are „…“."""
    out = []
    rx = re.compile(
        r'"[^"\n]{1,120}"'                 # "…"  straight pair
        r'|“[^„“”\n]{1,120}”'              # “…”  English pair
        r'|„[^„“”"\n]{1,120}["”]'          # „…"  mixed (wrong closing quote)
        r'|["”]'                           # lone straight or English closing quote
        r'|(?:^|(?<=[\s(]))“(?=\w)',       # “ used as an opening quote (in BG “ only closes)
        re.MULTILINE,
    )
    for m in find_all(rx, text, zones):
        out.append(f"  Line {line_number_at(text, m.start())} [QUOTE] Wrong quotes in Bulgarian text "
                   f"(use „…“): {m.group()}")
    return out


def count_em_dashes(text, zones):
    return sum(1 for _ in find_all("—", text, zones))


def analyze_sentence_rhythm(text, zones, lang):
    """Sentence length variance (burstiness) and cadence patterns. Advisory."""
    stripped = strip_zones(text, zones)
    sentences = re.split(r"(?<=[.!?])\s+", stripped)
    sentences = [s.strip() for s in sentences if s.strip() and len(s.split()) > 2]
    if len(sentences) < 5:
        return []

    lengths = [len(s.split()) for s in sentences]
    mean_len = sum(lengths) / len(lengths)
    stddev = (sum((n - mean_len) ** 2 for n in lengths) / len(lengths)) ** 0.5
    burstiness = stddev / mean_len if mean_len > 0 else 0

    diag = [
        f"  Sentences analyzed: {len(sentences)}",
        f"  Avg sentence length: {mean_len:.1f} words",
        f"  Sentence length stddev: {stddev:.1f}",
        f"  Burstiness score: {burstiness:.2f} (heuristic, no hard rule)",
    ]
    if burstiness < 0.35:
        diag.append(f"  ! Low burstiness ({burstiness:.2f}): sentence lengths are very even. "
                    "Mix in some short sentences after long ones.")
    elif burstiness < 0.50:
        diag.append(f"  ~ Moderate burstiness ({burstiness:.2f}): borderline.")

    if lang != "en":
        return diag

    cadence = []
    last_sentence = sentences[-1]
    fortune_words = ["investment", "journey", "remember", "embrace", "key to",
                     "secret", "power of", "true ", "real ", "greatest"]
    if len(last_sentence.split()) < 15 and any(w in last_sentence.lower() for w in fortune_words):
        cadence.append(f"  [CADENCE] Fortune Cookie Closer: \"{last_sentence[:60]}...\"")

    if re.search(r"First[,\s].*?(?:Then|Next|Second)[,\s].*?(?:Finally|Lastly|Ultimately)[,\s]",
                 stripped, re.DOTALL):
        cadence.append("  [CADENCE] Ordinal Enumeration (First/Then/Finally) detected")

    for m in re.finditer(r"[Ww]hile (?:individual |specific |particular )?\w+ (?:vary|differ|may).*?, "
                         r".*?(?:consistently|clearly|always|overwhelmingly|undeniably)", stripped):
        cadence.append(f"  [CADENCE] Hedge-Assertion Pair: \"{m.group()[:70]}...\"")

    for m in re.finditer(r"(?:not just|isn't just|isn't about|not about) .+?[.;,—]\s*"
                         r"(?:[Ii]t's|[Ii]t is) (?:about |a |an |the )", stripped):
        cadence.append(f"  [CADENCE] Rhetorical Contrast (not just X, it's Y): \"{m.group()[:60]}...\"")

    if cadence:
        diag.append("")
        diag.extend(cadence)
    return diag


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def print_section(title, items):
    if items:
        print(f"\n  {title}:")
        for it in items:
            print(it)


def process_file(filepath: str, lang_opt: str, apply: bool) -> None:
    path = Path(filepath)
    if not path.exists():
        print(f"ERROR: File not found: {filepath}", file=sys.stderr)
        sys.exit(1)
    if path.suffix.lower() not in (".md", ".txt", ".mdx"):
        print(f"WARNING: {filepath} is not .md/.txt/.mdx, proceeding anyway", file=sys.stderr)

    # newline="" keeps the file's own line endings (LF or CRLF) on write.
    with open(path, encoding="utf-8", newline="") as fh:
        text = fh.read()
    zones = parse_protected_zones(text)

    detected, ratio = detect_language(text, zones)
    lang = detected if lang_opt == "auto" else lang_opt

    print(f"\n{'=' * 60}")
    print(f"DE-AI REPORT: {filepath}")
    print(f"Language: {lang}"
          + (f" (auto, {ratio:.0%} Cyrillic letters)" if lang_opt == "auto" else " (set by --lang)"))
    print(f"Mode: {'APPLY (safe fixes written)' if apply and lang == 'en' else 'report only (file not changed)'}")
    print(f"{'=' * 60}")

    if lang == "en":
        new_text, changes = apply_mechanical_transforms(text)
        if changes:
            if apply:
                with open(path, "w", encoding="utf-8", newline="") as fh:
                    fh.write(new_text)
                print(f"\nSAFE FIXES APPLIED ({len(changes)}):")
                text = new_text
                zones = parse_protected_zones(text)
            else:
                print(f"\nSAFE FIXES AVAILABLE ({len(changes)}), not applied. "
                      "Fix by hand, or re-run with --apply:")
            for c in changes:
                print(c)
        else:
            print("\nNo mechanical fixes needed.")
    else:
        if apply:
            print("\n--apply is English only. Bulgarian text was NOT changed.")
        print("\nBulgarian rules: „…“ quotes and dashes are correct and are kept.")

    if lang == "en":
        sections = [
            ("Chat leftovers (remove)", flag_list(text, zones, CHAT_LEFTOVERS, "CHAT", re.IGNORECASE)),
            ("Vocabulary", flag_vocabulary(text, zones)),
            ("Filler phrases", flag_list(text, zones, FILLER_PHRASES, "FILLER")),
            ("Puffery (needs a fact or a cut)", flag_list(text, zones, PUFFERY, "PUFF", re.IGNORECASE)),
            ("-ing tail clauses", flag_ing_tails(text, zones)),
            ("Headings", flag_title_case_headings(text, zones, lang)),
            ("Structural patterns", flag_structural(text, zones) + flag_bold_bullets(text, zones)),
        ]
    else:
        dash_count = count_em_dashes(text, zones)
        dash_note = ([f"  [INFO] {dash_count} em dashes. Correct in Bulgarian; only check for overuse."]
                     if dash_count >= 5 else [])
        sections = [
            ("Bulgarian phrases and puffery",
             [f"  Line {n} [BG] {label}: \"{s}\"" for n, label, s in sorted(
                 (line_number_at(text, m.start()), label, m.group())
                 for p, label in BG_PATTERNS for m in find_all(p, text, zones, re.IGNORECASE))]),
            ("Quotes", flag_bg_quotes(text, zones)),
            ("Headings", flag_title_case_headings(text, zones, lang)),
            ("Structure", flag_bold_bullets(text, zones) + dash_note),
        ]

    total = sum(len(items) for _, items in sections)
    if total:
        print(f"\nFLAGGED FOR REVIEW ({total}). The model decides; some are fine in context:")
        for title, items in sections:
            print_section(title, items)
    else:
        print("\nNo items flagged for review.")

    rhythm = analyze_sentence_rhythm(text, zones, lang)
    if rhythm:
        print("\nSENTENCE RHYTHM:")
        for d in rhythm:
            print(d)

    print(f"\n{'=' * 60}")


def main() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ap = argparse.ArgumentParser(description="Report AI writing tells. Changes nothing unless --apply.")
    ap.add_argument("files", nargs="+", help=".md / .txt files")
    ap.add_argument("--lang", choices=["auto", "en", "bg"], default="auto",
                    help="language rules (default: auto-detect)")
    ap.add_argument("--apply", action="store_true",
                    help="write safe mechanical fixes (English only)")
    args = ap.parse_args()

    for fpath in args.files:
        process_file(fpath, args.lang, args.apply)


if __name__ == "__main__":
    main()
