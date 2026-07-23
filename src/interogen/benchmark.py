from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from interogen.engine import InteroGenEngine
from interogen.models import AnalysisRequest


def run_rule_benchmark(path: Path) -> dict[str, Any]:
    engine = InteroGenEngine()
    cases = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]
    domain_true_positives = 0
    domain_false_positives = 0
    domain_false_negatives = 0
    abstention_matches = 0
    results = []

    for case in cases:
        result = engine.analyze(
            AnalysisRequest(text=case["text"], language=case.get("language", "en"))
        )
        predicted_domains = {
            domain.value
            for span in result.parser_output.evidence_spans
            for domain in span.metaphor_domains
        }
        expected_domains = set(case["expected_domains"])
        domain_true_positives += len(predicted_domains & expected_domains)
        domain_false_positives += len(predicted_domains - expected_domains)
        domain_false_negatives += len(expected_domains - predicted_domains)
        expected_abstention = bool(case.get("expected_abstention", False))
        abstention_matches += int(result.abstained == expected_abstention)
        results.append(
            {
                "case_id": case["case_id"],
                "predicted_domains": sorted(predicted_domains),
                "expected_domains": sorted(expected_domains),
                "abstained": result.abstained,
            }
        )

    precision_denominator = domain_true_positives + domain_false_positives
    recall_denominator = domain_true_positives + domain_false_negatives
    precision = domain_true_positives / precision_denominator if precision_denominator else 1.0
    recall = domain_true_positives / recall_denominator if recall_denominator else 1.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {
        "fixture": str(path),
        "case_count": len(cases),
        "domain_micro_precision": precision,
        "domain_micro_recall": recall,
        "domain_micro_f1": f1,
        "abstention_accuracy": abstention_matches / len(cases) if cases else 0.0,
        "results": results,
        "limitations": [
            "The fixture is synthetic and tests software behaviour, not scientific validity.",
            "Rule coverage is intentionally narrow and bilingual only.",
        ],
    }
