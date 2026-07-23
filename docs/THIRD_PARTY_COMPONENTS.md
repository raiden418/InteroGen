# Third-party components

InteroGen does not vendor third-party source code or model weights. Exact installed versions are resolved from `pyproject.toml` within its bounded ranges.

| Component | Role | Distributed by this repository | License/source responsibility |
| --- | --- | --- | --- |
| Pydantic | Runtime data validation | Dependency only | Verify installed release metadata |
| HTTPX | OpenAI-compatible HTTP client | Dependency only | Verify installed release metadata |
| jsonschema | Static JSON Schema validation | Dependency only | Verify installed release metadata |
| PyYAML | Rule and mapping resources | Dependency only | Verify installed release metadata |
| Typer | Command-line interface | Dependency only | Verify installed release metadata |
| FastAPI/Uvicorn | Optional API service | Dependency only | Verify installed release metadata |
| pytest/pytest-cov/Ruff | Development checks | Dependency only | Verify installed release metadata |
| Ollama | Optional local inference server | Not distributed | User installs and accepts upstream terms |
| Qwen | Optional structured-output baseline and comparator | Not distributed | User verifies model card, license, and weights |
| Gemma | Optional cross-family evaluation control | Not distributed | Gemma terms apply; user accepts upstream terms and does not assume Apache-2.0 coverage |
| GLiNER / `urchade/gliner_multi-v2.1` | Optional multilingual evidence-only control | Not distributed or installed by default | Apache-2.0 is stated upstream; user rechecks the selected package, model card, weights, and dependencies |
| HiTZ / `deberta-base-metaphor-detection-en` | Optional English metaphor-token control | Not distributed or installed by default | Apache-2.0 is stated on the model card; user rechecks weights, training-data terms, and dependencies |

Model names in scripts are configuration defaults, not redistribution or endorsement. Before a tagged release, generate a dependency inventory from the built environment and review licenses and security advisories.

MetaNet, SenticNet, AffectGPT, RECCON, and EmoBank are documented adjacent projects, not installed
components. References to them do not authorise downloading, copying, redistributing, or treating
their outputs as ground truth. See `CONTROL_GROUP_PROTOCOL_V0.1.md` for the comparison/component
decision gate.

Under the revised interaction loop, MetaNet and SenticNet may be evaluated later as optional
hypothesis-generation priors, AffectGPT as an autonomous-interpretation capability comparator,
RECCON as a context/evidence method reference, and EmoBank as an observer-role design reference.
None supplies the missing clarification selector, feedback revision engine, or revision ledger.
