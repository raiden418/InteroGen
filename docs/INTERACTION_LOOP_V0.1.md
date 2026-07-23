# InteroGen interaction loop contract v0.1

## Plain-language promise

InteroGen should help someone look at a few possible ways of describing an emotional experience.
It should show which words or voluntarily supplied context led to each suggestion, explain why it
is asking a follow-up question, and change its suggestions when the person corrects it. A person
may reject every suggestion, describe the experience in their own words, say “I don't know”, or
stop without having to solve the system's uncertainty for it.

When no speaker is available, InteroGen may offer a limited interpretation for research use. It
must keep other possible readings and missing context visible and must never present the result as
the person's hidden emotional truth.

Finding language clues is the first operation in this loop, not the product destination.

## Words shown to people

The interface should prefer ordinary language while the research record keeps precise internal
terms:

| Internal term | User-facing wording |
| --- | --- |
| Evidence span | Words or context that informed this suggestion |
| Active hypothesis | A possible way of understanding this experience |
| Competing hypothesis | Another possible reading |
| Unknown condition | Something the system would need to understand better |
| Discriminating clarification | Why the system is asking this question |
| Retain / revise / withdraw | Keep / change / set aside this suggestion |
| Revision lineage | How and why the suggestions changed |

Technical terms may appear in exported research records and developer views, but a participant
must not need to understand them to use the explorer.

## Where usable clues may come from

The system must record the source and role of every textual clue before using it in a suggestion:

1. **The speaker's own words:** eligible for speaker-guided exploration when supplied voluntarily
   for that purpose.
2. **Context or correction supplied by the speaker:** eligible only for the current authorised
   interaction and must remain distinguishable from the original wording.
3. **Quoted, reported, or third-party language:** may be analysed as language, but cannot be treated
   as the current speaker's experience. Attribution must be resolved before person-level use.
4. **Synthetic or appropriately licensed research text:** may support development and evaluation;
   it is not evidence about a real user.
5. **A model, lexicon, knowledge base, or annotator's interpretation:** is a derived suggestion or
   research prior, never original evidence about the person.

Before a clue can support a person-level suggestion, the input gate must check its exact source,
speaker or quotation attribution, negation and hypothetical scope, whether the context was
voluntarily supplied for this use, and whether unnecessary sensitive detail can be avoided. When
the source or attribution is unclear, the system should keep the text available for language-only
analysis, ask a low-burden source question, or abstain. Provenance documents where the clue came
from and whether it is eligible; it does not certify that a statement reveals a person's true
internal state.

## Target conversation flow

```text
what the person said + context they chose to provide
  -> words and context that may matter
  -> a few possible ways of understanding the experience
  -> what makes those possibilities different
  -> one concrete, optional question that could change the suggestions
  -> the person answers, says “I don't know”, rejects the choices, rewrites them, or stops
  -> keep, change, set aside, or add suggestions
  -> show the new suggestions and how and why they changed
```

In autonomous mode, the flow stops after a clearly unconfirmed set of possible readings. It may be
reopened if authorised new context becomes available; the system must not invent the missing
speaker response.

## How the system earns a follow-up question

The speaker is not expected to identify “what they know they do not know”. The system must derive a
question from a concrete difference between its own current suggestions:

1. Identify the assumption, meaning, time direction, situational context, or felt consequence that
   makes two suggestions differ.
2. Propose a question about an experience or context the person could reasonably recognise, rather
   than asking them to diagnose themselves or explain an abstract model variable.
3. Write down what the system would do for each plausible response. If the answers would not lead
   it to keep, change, set aside, or add different suggestions, discard the question.
4. Prefer the question that creates the most useful change with the least sensitivity, effort, and
   pressure. Do not ask for identifying, medical, traumatic, or intimate detail merely because it
   could improve a score.
5. Always allow “I don't know”, “none of these”, free description, and “skip”. These are valid
   responses, not failed annotations.

For example, the system should not ask “Which latent emotional state explains your activation?” It
might instead say: “I am asking because these words could describe feeling pushed to act or feeling
shut down. If either is close, which direction fits better right now—or is it something else?” The
exact options must come from the current suggestions and source clues, not from a fixed quiz.

For audit and evaluation, every proposed question must retain the identifiers of the suggestions
and clues it contrasts, the difference it is testing, its permitted response paths, the expected
change for each path, and a sensitivity/burden assessment.

## Required first-party components

| Internal component | What it does for the person | Current v0.1.0a0 status |
| --- | --- | --- |
| Evidence parser | Shows which words and contexts may matter without losing attribution or scope. | Implemented as rule and optional structured-output paths. |
| Input gate | Prevents an ineligible or unclear source from becoming a claim about a person. | Implemented; source-role policy needs the interaction extension specified above. |
| Hypothesis-set generator | Offers zero or more genuinely different possible readings, not cosmetic paraphrases. | Missing; seed mapper emits at most one dimensional candidate. |
| Clarification selector | Explains and asks one low-burden question only when answers would change the suggestions. | Missing. |
| Feedback interpreter | Separates the person's own description and choices from a reviewer's assessment. | Partially represented; current feedback is recorded but not applied. |
| Revision engine | Rebuilds the suggestions after an answer or correction. | Missing. |
| Revision ledger | Shows what was kept, changed, set aside, or added and why. | Missing. |
| Local explorer | Presents both operating modes and current limitations in understandable language. | Evidence-foundation interface exists; interactive revision does not. |

These components must remain model-agnostic. A language model may implement a parser, suggestion
generator, or question proposer, but it does not own the contracts, change history, or safety gate.

## Requirements for a possible reading

A future possible reading is not merely a pleasantness/activation point. Internally, it must
contain:

- a stable identifier and an optional parent identifier;
- a concise, non-diagnostic description suitable for display;
- identifiers for supporting and conflicting source clues;
- relevant context that was voluntarily supplied for this interaction;
- an uncertainty representation whose meaning and calibration scope are documented; it may be a
  calibrated probability, an interval, a prediction set, or an explicit unknown rather than one
  mandatory confidence score;
- at least one genuinely different possible reading, or a recorded reason why none was generated;
- the concrete assumption or missing context that could change the suggestion;
- whether it remains unconfirmed by the speaker; and
- its lifecycle state: `active`, `retained`, `revised`, `withdrawn`, or `superseded`.

Different wording of the same underlying suggestion does not count as diversity. A lifecycle state
is an audit property, not wording the interface should impose on the person.

## Feedback and change rules

- A direct self-description is preserved as the speaker's account and is not rejected for lacking
  metaphor.
- A reviewer may assess clue quality and model overreach but cannot create a speaker self-report.
- In speaker-guided mode, rejecting a suggestion immediately removes it from the active set. The
  system may record a processing problem, but cannot use that problem to keep the rejected
  suggestion active or return the same proposal under a new identifier.
- Added context triggers recomputation rather than being appended as an inert note.
- The system may conclude that none of its current suggestions is supported.
- Autonomous mode never fabricates speaker acceptance and never upgrades its output to a fact.
- Existing suggestion records are immutable. Changes create a new version or event with parent
  links and reasons, so `revised`, `withdrawn`, and `superseded` states remain distinguishable.

## Evaluation layers

1. **Evidence:** exact offsets, attribution, scope, domain coverage, and abstention.
2. **Hypotheses:** evidence support, genuine distinctness, uncertainty, and boundary compliance.
3. **Questions:** discriminativeness, answerability, sensitivity minimisation, and option coverage.
4. **Revision:** feedback uptake, withdrawal correctness, lineage completeness, and context
   sensitivity.
5. **Human outcome:** perceived usefulness, agency, correction ease, and misunderstanding risk.

Parser scores cannot substitute for layers 2–5. Speaker agreement is informative but is not a
noiseless emotion ground truth.

## Current release boundary

The first pre-alpha source candidate implements the evidence parser, input gate, one-candidate seed
mapper, local display, and feedback capture. It publishes the remaining components as testable
targets only. No README, model card, demo, or release note may imply that feedback already changes
the model output.
