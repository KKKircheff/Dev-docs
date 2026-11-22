# AI Writing Tells — Reference List

This list is a heuristic, not gospel. These patterns are common in Claude (Sonnet 4.6, Opus 4.8, Fable 5) and GPT-family output as of 2026. Individual words on this list are not inherently bad — they become tells when they cluster together or appear at unusual frequency.

Edit this file to add or remove items based on your experience. Sections: English vocabulary, filler, structure,
marketing tells, and a short Bulgarian list at the end.

## Vocabulary — High Confidence Tells

These words appear at significantly higher rates in AI text than human text:

| Word/Phrase | Why It's a Tell | When It's Actually Fine |
|---|---|---|
| delve | Rare in casual human writing | Academic/technical deep-dives |
| leverage | AI uses it where humans say "use" | Finance, actual physics levers |
| tapestry | Metaphorical "rich tapestry of..." | Actual textiles discussion |
| landscape | "The [X] landscape" metaphor | Geography, actual landscapes |
| realm | "In the realm of..." | Fantasy, gaming contexts |
| foster | "Foster innovation/collaboration" | Actual foster care |
| harness | "Harness the power of..." | Actual equipment/gear |
| pivotal | Overused for "important" | Genuinely rare turning points |
| underscore | "This underscores..." | Typography, actual underscores |
| multifaceted | Almost never in human casual writing | Academic writing (sparingly) |
| comprehensive | AI's favorite adjective | Technical docs where scope matters |
| robust | Everything is "robust" to AI | Engineering specs |
| cutting-edge | Hyperbolic | Actual research papers |
| seamless/seamlessly | AI's go-to for "smooth" | UX writing (sparingly) |
| empower | Corporate AI-speak | Actual advocacy contexts |
| navigate (metaphorical) | "Navigate challenges" | Actual navigation |
| holistic | "A holistic approach" | Medical/wellness (in context) |
| paradigm | "Paradigm shift" | Philosophy of science |
| synergy | AI corporate speak | Never fine, honestly |
| nuanced | AI loves calling things nuanced | Literary criticism |
| streamline | "Streamline your workflow" | Process engineering |
| bolster | "Bolster your defenses" | Rare in human casual |
| elevate | "Elevate your writing" | Actual elevation |
| cornerstone | "The cornerstone of..." | Architecture |
| catalyst | "A catalyst for change" | Chemistry |

## Vocabulary — Medium Confidence

These are worth flagging but more context-dependent:

| Word/Phrase | Notes |
|---|---|
| crucial | Overused but legitimate |
| enhance | Often replaceable with "improve" |
| facilitate | Often replaceable with "help" or "enable" |
| utilize | Almost always better as "use" |
| implement | Fine in tech; AI overuses it elsewhere |
| optimize | Fine in tech; vague elsewhere |
| innovative | Usually empty praise |
| impactful | Contested word but AI loves it |
| actionable | Business jargon AI reaches for |
| scalable | Fine in tech; vague elsewhere |

## Filler Phrases

These almost never add meaning:

- "It's worth noting that" → delete, just state the thing
- "It's important to note that" → same
- "It should be noted that" → same
- "This is particularly important because" → trim to "because" or restructure
- "In today's [X] landscape/world/environment" → rephrase or cut the opener
- "At the end of the day" → cut
- "When it comes to [X]" → often just "[X]" works
- "In order to" → "to"
- "As mentioned earlier/above" → cut or just reference the thing
- "Let's dive in" / "Let's explore" → cut
- "Without further ado" → cut
- "That being said" → "But" or "Still" or cut

## Structural Patterns

### Uniform Bold-Label Bullets
```
AI pattern:
- **Speed**: The system processes requests in milliseconds.
- **Security**: All data is encrypted at rest and in transit.  
- **Scalability**: Handle millions of requests without breaking a sweat.

More natural:
- It processes requests in milliseconds.
- All data is encrypted at rest and in transit.
- Scales to millions of requests.
```

### Rule-of-Three Triads
"It's fast, flexible, and powerful" / "simple, intuitive, and effective"

AI loves groups of three adjectives. Humans do use them, but AI uses them in nearly every paragraph. Break the pattern: use two, use four, restructure entirely.

### The "Not Just X — It's Y" Construction
"This isn't just a tool — it's a paradigm shift."
Restructure: state what it does, concretely.

### Summary Scaffolding
- "In this section, we'll explore..." → just start the section
- "As we've seen in the previous section..." → reference the specific point
- "In conclusion..." / "To summarize..." → just make your closing point
- "Let's take a closer look at..." → just look at it

### Excessive Hedging
- "While there are many approaches to this problem..." → pick one and state it
- "It depends on your specific needs and requirements..." → be specific about what it depends on
- "There's no one-size-fits-all solution..." → then what IS the solution?

## Marketing Tells

These matter most in posts, product pages and ads.

### Chat Leftovers (script flags: [CHAT])
Text copied straight out of a chat window. Always remove.
- "Great question!" / "Excellent question"
- "I hope this helps" / "Hope this helps"
- "Let me know if you have any questions" / "Feel free to reach out"
- "I'd be happy to..." / "Happy to help"
- "Certainly!" / "Absolutely!" / "Of course!" / "Sure!" at the start of a line
- "Here's the revised version..." / "As an AI..." / "You're absolutely right"

### Puffery and Significance Inflation (script flags some: [PUFF])
Big words with no fact behind them. Replace with the concrete fact, or cut.
- "stands as a testament to", "a testament to"
- "game-changer", "revolutionary", "transformative", "revolutionize"
- "world-class", "best-in-class", "state-of-the-art", "unparalleled", "unmatched"
- "next-level", "take X to the next level", "must-have"
- "unlock the power / potential of", "in the ever-evolving world of"
- "plays a key / vital / pivotal role"
- Not in the script, judge by eye: "elegant", "stunning", "breathtaking", "luxurious" with no detail; "the
  perfect choice"; "dream home".

Test: can a reader check the claim? "Cuts install time from two days to one" is a fact. "A game-changer for
installers" is not.

### "-ing" Tail Clauses (script flags common ones: [ING-TAIL])
A sentence that ends with ", ensuring...", ", making...", ", allowing...", ", highlighting...". The tail adds a
vague benefit. Make it its own sentence with a real subject, or cut it.
- AI: "The boards click together, ensuring a seamless installation experience."
- Better: "The boards click together. One person can lay a room in a day."

### Title Case Headings (script flags: [TITLE])
"How To Choose The Right Floor". Most modern style guides and almost all human blog posts use sentence case:
"How to choose the right floor". Brand and product names keep their capitals; ignore those flags.

### Other Marketing Patterns (no script check, judge by eye)
- Vague attributions: "experts say", "studies show" with no source
- False ranges: "from beginners to professionals", "from X to Y" that says nothing
- "Serves as" / "acts as" instead of "is"
- Emoji and bold on every line
- Staccato fragment strings: "Simple. Fast. Yours."
- "Here's the thing:" / "The best part?"
- Generic upbeat closers and forced calls to action

## Bulgarian (partial support)

The script detects Bulgarian text (30% or more Cyrillic letters, or `--lang bg`). It never changes a Bulgarian
file.

**Keep, do not "fix":**
- Quotes „…“ (opening U+201E, closing U+201C) are correct Bulgarian quotes.
- The dash (тире) is correct punctuation in Bulgarian (left-out verb, explanation, dialogue). Check only for
  overuse.
- A non-breaking space between a number and its unit („3,5 мм") is wanted.

**Script flags ([BG], [QUOTE], [TITLE]):**
- „В тази статия", „Нека разгледаме", „В днешно време", „В днешния забързан свят", „В заключение"
- „Струва си да се отбележи", „Важно е да се отбележи" (calques of "it's worth noting")
- „Добър въпрос" (chat leftover)
- Puffery: „перфектен", „идеален избор", „уникален", „революционен", „най-добрият"
- „екип от професионалисти" (empty claim), „осъществяване на" (bureaucratic noun phrase)
- English quotes "…" or “…”, and mixed „…" in Bulgarian text → use „…“
- Title Case headings: Bulgarian headings use sentence case

**Judge by eye (no script check):**
- Passive „може да бъде монтиран" → active „монтирате за часове"
- Деепричастия as an "-ing" tail: „..., осигурявайки комфорт"
- Long noun chains with „на": „за поддържане на качеството на повърхността на пода"
- „решение" for a product, „изживяване", „на следващо ниво", „играе ключова роля"
- Decimal point „3.5 мм" → „3,5 мм"; more than one „!" per text
