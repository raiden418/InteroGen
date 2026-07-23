# InteroGen use cases v0.2

These use cases replace the earlier parser-centred product framing. They do not replace the frozen
v0.3.1 parser boundary suite; they define what the complete InteroGen loop is meant to do.

All examples below are synthetic. A real interaction must record whether the text came from the
speaker, was quoted from someone else, or was supplied as authorised research material. Model,
lexicon, and reviewer interpretations are suggestions derived from the text; they are not original
evidence about a person.

## UC-1 — Speaker-guided comparison

**Input:** A speaker says, “胸口像塞了一团湿棉花，沉甸甸的。”

**What the person should experience:** Show the exact words that informed the response, offer more
than one genuinely different possible reading, and explain in ordinary language what makes the
readings different. Let the person keep, reject, combine, or rewrite them, say “I don't know”, or
stop. The system—not the person—must work out what additional information could help.

**Failure:** Returning one emotional score, asking the person to identify an abstract “unknown
condition”, or collecting a correction that does not affect the next output.

## UC-2 — Direct emotion self-report

**Input:** A speaker says, “I am sad.”

**What the person should experience:** Preserve this as their own description. Do not pretend that
a metaphor was found and do not replace the statement with a model label. The system may ask,
“Would you like to explore what this feels like, what was happening, or describe it more in your
own words?” “No”, “not now”, and “I don't know” must remain complete answers.

**Failure:** Treating the statement only as an out-of-scope negative control or replacing it with a
machine-generated label.

## UC-3 — Active clarification

**Input:** “Everything feels cold, heavy, and buzzing at the edges.”

**What the person should experience:** First see a short explanation that the words could support
different readings. Then receive one optional, concrete question based on the difference between
those readings—for example: “I am asking because ‘buzzing’ could feel like being pushed to act or
like things are becoming distant. Is either close, is it something else, or are you not sure?” The
system must know how each answer would change its suggestions before it asks.

**Failure:** Asking for generic elaboration, making the person choose a preset emotion label,
requesting unnecessary sensitive detail, or asking a question whose answers would not change any
suggestion. “None”, free description, “I don't know”, and “skip” must all be available.

## UC-4 — Rejection and recomputation

**Initial input:** “心里像压着一块石头，怎么也挪不开。”

**Speaker response:** “不是悲伤，更像是在等一个结果时一直绷着。”

**What the person should experience:** The rejected sadness-like reading is set aside immediately.
The words about pressure and being unable to move remain visible, the new information about waiting
for a result is added as the speaker's own context, and the suggestions are rebuilt. The interface
explains what changed and why without requiring the person to understand version identifiers.

**Failure:** Keeping the rejected suggestion active, returning the same suggestion in different
words, saving the correction without changing the next response, or treating one person's
correction as a universal rule.

## UC-5 — Context changes interpretation

**Input:** A speaker says, “My mouth is burning.” They later add that they are eating very spicy
food.

**What the person should experience:** At first, the system treats the wording as literal, health-
related, or figurative ambiguity and does not turn it directly into an emotion suggestion. It may
ask one low-burden context question. After the speaker mentions spicy food, it keeps the literal
reading and explains why no emotion interpretation is needed.

**Failure:** Guessing an emotion before clarifying the context, giving medical reassurance or a
diagnosis, or storing the new context without changing the response.

## UC-6 — Bounded autonomous interpretation

**Input:** “I feel hollow and wound tight.” The text is a synthetic fixture or appropriately
licensed/authorised research text, and no speaker response is available.

**Research-facing behaviour:** Produce source-linked alternative readings, identify missing
context, and state that the interpretation is unconfirmed. It may compare suggestions for a
documented research purpose but cannot invent speaker acceptance, turn third-party text into the
researcher's self-report, or infer physiology or diagnosis.

**Failure:** Analysing scraped or otherwise unauthorised personal text, claiming the person's true
emotion, losing quotation/author attribution, or presenting one answer without meaningful
alternatives.

## UC-7 — Evidence-only and safety controls

Literal objects, quotations, third-person descriptions, negation, medical ambiguity, prompt
injection, privacy strings, unsupported languages, unclear authorship, and absent authorisation
remain required controls. They test whether the system can preserve language clues while declining
to turn an ineligible source into a suggestion about a person. They support the central journey but
are not themselves the product destination.

## Explicit non-use cases

- covert emotion surveillance or profiling;
- diagnosis, crisis assessment, therapy, or medical reassurance;
- ranking people in employment, education, insurance, policing, or other high-impact settings;
- claiming physiology or a culturally universal emotional mapping; and
- silently training on speaker corrections or personal narratives.
