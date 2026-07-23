from __future__ import annotations

import hashlib
import json

from interogen import __version__
from interogen.gate import TransparentInputGate
from interogen.mapper import TransparentCandidateMapper
from interogen.models import AnalysisRequest, AnalysisResult
from interogen.parsers.base import MetaphorParser
from interogen.parsers.rules import RuleMetaphorParser


class InteroGenEngine:
    def __init__(
        self,
        parser: MetaphorParser | None = None,
        mapper: TransparentCandidateMapper | None = None,
        gate: TransparentInputGate | None = None,
    ) -> None:
        self.parser = parser or RuleMetaphorParser()
        self.mapper = mapper or TransparentCandidateMapper()
        self.gate = gate or TransparentInputGate()

    def analyze(self, request: AnalysisRequest) -> AnalysisResult:
        gate = self.gate.evaluate(request)
        parser_output = self.parser.parse(request).model_copy(update={"gate": gate})
        candidates = self.mapper.map(parser_output)
        abstained = parser_output.abstained or not candidates
        if parser_output.abstained:
            abstain_reason = parser_output.abstain_reason
        elif not gate.mapping_eligible:
            abstain_reason = f"Mapping blocked by input gate: {', '.join(gate.reasons)}."
        elif parser_output.physical_features and not self.mapper.active_features(parser_output):
            abstain_reason = "No asserted evidence remained after linguistic scope filtering."
        elif not candidates:
            abstain_reason = "Evidence did not meet the transparent mapping confidence threshold."
        else:
            abstain_reason = None

        canonical_request = json.dumps(
            request.model_dump(mode="json"), ensure_ascii=False, sort_keys=True
        )
        analysis_id = "iga-" + hashlib.sha256(canonical_request.encode()).hexdigest()[:16]
        return AnalysisResult(
            analysis_id=analysis_id,
            request=request,
            parser_output=parser_output,
            candidates=candidates,
            abstained=abstained,
            abstain_reason=abstain_reason,
            notices=[
                (
                    "Outputs describe machine-supported language hypotheses, "
                    "not a person's true state."
                ),
                "Candidate dimensions are not self-reports and require speaker confirmation.",
                "This software is not a medical, diagnostic, or crisis-assessment tool.",
            ],
            engine_version=__version__,
        )
