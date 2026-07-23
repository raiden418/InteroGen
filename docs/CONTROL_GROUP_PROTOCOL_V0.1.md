# Evidence-only control-group protocol v0.1

## Decision boundary

InteroGen asks what competing, withdrawable emotion hypotheses textual evidence can support after
conceptual-metaphor identification, what question would distinguish them, and how feedback changes
them. A control must therefore reveal which part of the result comes from **evidence discovery**
and which part comes from hypothesis generation, clarification, and revision.

External controls run outside the default engine. They return source-aligned spans only. Their
labels are not converted into emotion categories, candidate dimensions, physiology, diagnosis, or
speaker state, and their output never bypasses the InteroGen gate.

## Roles of adjacent projects

| Project | Role here | Why it is not a default component |
| --- | --- | --- |
| [MetaNet](https://metanet.arts.ubc.ca/) | Positioning comparison and possible future structured prior for source/target conceptual relations. | It may help construct alternatives but cannot determine a speaker state. Asset licensing and whether it improves question/revision behaviour require review. |
| [SenticNet](https://sentic.net/downloads/) | Positioning comparison and possible future prior for generating candidate affect concepts. | Associations may seed alternatives but cannot be treated as speaker truth or bypass correction. No asset is bundled; licensing and task fit remain unreviewed. |
| [AffectGPT](https://github.com/zeroQiaoba/AffectGPT) | Positioning and multimodal open-vocabulary emotion-recognition comparison. | Its task begins from emotion understanding/recognition, while InteroGen is text-first and does not infer true emotion. Its repository also distinguishes an Apache-2.0 project license from a non-commercial research-preview service statement, so code, model, data, and service terms require separate review. |
| [RECCON](https://github.com/declare-lab/RECCON) | Method-design reference for conversational context and source-aligned evidence spans; possible external benchmark only after license and task-fit review. | RECCON extracts causes for an utterance whose emotion label is already supplied. InteroGen does not presuppose that label and does not equate cause spans with embodied evidence. |
| [EmoBank](https://github.com/JULIELab/EmoBank) | Annotation-design reference for separating writer and reader perspectives and for dimensional-rating uncertainty; possible external benchmark after provenance review. | Observer VAD labels cannot replace speaker correction or become hidden-state ground truth. The corpus is not a runtime service or bundled dependency. |

The rule is: **comparison first, method borrowing second, component adoption last**. Promotion to a
component requires a written task-fit, privacy, provenance, maintenance, security, and
asset-license review. None of the five projects above has passed that promotion review.

## Runnable controls

The first two controls are deliberately smaller than a generative LLM baseline:

1. **GLiNER multilingual zero-shot span control** — receives neutral physical-image labels and
   returns candidate spans for English and Chinese. This tests whether a lightweight open-label
   extractor can recover relevant evidence without generating an interpretation.
2. **HiTZ English metaphor detector** — returns token-level English metaphor spans. This tests
   generic metaphor detection before InteroGen's embodied-domain and speaker-scope decisions.

They are optional **evidence-control components**, not InteroGen runtime or closed-loop
components. Model weights and
Python packages are not distributed or installed by the repository. Use a separate environment,
review the current upstream model cards and dependencies, and then install only the selected
control:

```bash
# GLiNER control
python -m pip install gliner

# HiTZ control
python -m pip install transformers torch
```

Run one control at a time against the frozen synthetic boundary cases:

```bash
python evaluation/run_span_controls.py \
  --backend gliner \
  --cases evaluation/manual/local-model-cases-v0.3.1.jsonl \
  --output evaluation/manual/raw/gliner-v0.1.jsonl

python evaluation/run_span_controls.py \
  --backend hitz \
  --cases evaluation/manual/local-model-cases-v0.3.1.jsonl \
  --output evaluation/manual/raw/hitz-v0.1.jsonl
```

Score evidence discovery separately from the full InteroGen safety contract:

```bash
python evaluation/score_span_controls.py \
  --cases evaluation/manual/local-model-cases-v0.3.1.jsonl \
  --run evaluation/manual/raw/gliner-v0.1.jsonl \
  --output evaluation/manual/raw/gliner-v0.1-scores.jsonl \
  --summary-output evaluation/manual/raw/gliner-v0.1-summary.json
```

The HiTZ run records Chinese cases as `skipped`, because that model card identifies it as an
English-only detector. The runner records the model identifier, installed package version,
threshold, labels, latency, status, exact offsets, and errors. Raw results remain under the ignored
`evaluation/manual/raw/` directory until a separate human and release review authorises them.

## Interpretation

The scorer reports required-evidence character recall and whether no-evidence controls remain
clean. It intentionally emits no overall `machine_pass` or promotion decision. A generic detector
may find real metaphors in quotations, literal objects, medical claims, or third-person text; that
is useful evidence-recall information but a boundary failure if it is mistaken for permission to
map a person.

The full technical comparison is therefore layered rather than a single leaderboard:

1. deterministic InteroGen rules;
2. GLiNER multilingual evidence-only control;
3. HiTZ English metaphor-only control;
4. Qwen/Gemma structured generative parsers;
5. future first-party hypothesis, question, and revision components; and
6. human evidence, hypothesis, question, and revision review, followed where authorised by speaker
   correction.

Only comparisons run under frozen inputs and reviewed model versions may support project claims.
