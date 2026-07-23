from __future__ import annotations

import re

from interogen.models import (
    AnalysisRequest,
    DescriptionTarget,
    GateAction,
    InputAttribution,
    InputGateDecision,
    LanguageMode,
)


class TransparentInputGate:
    version = "transparent-input-gate-v0.1"

    _self = re.compile(r"(?:\b(?:i|i'm|im|me|my|myself)\b|我|我的|自己|本人)", re.I)
    _other = re.compile(
        r"(?:\b(?:you|your|he|his|she|her|they|their)\b|你(?:的|们)?|她(?:的|们)?|(?<!其)他(?:的|们)?)",
        re.I,
    )
    _experience = re.compile(
        r"(?:\b(?:feel|feels|felt|feeling|seems?|like)\b|感觉|觉得|感到|心里|像|仿佛|如同)",
        re.I,
    )
    _body = re.compile(
        r"(?:\b(?:body|chest|heart|head|stomach|skin|breath|limb|hand|foot)\b|"
        r"身体|胸口|心口|心里|脑袋|头皮|肚子|胃|皮肤|呼吸|四肢|手|脚|灵魂)",
        re.I,
    )
    _metaphor = re.compile(
        r"(?:\b(?:heavy|light|tight|cold|hot|burning|frozen|packed|stuck|buzzing|"
        r"sinking|floating|crushed)\b|沉重|沉甸甸|发紧|压着|堵着|堵得|冰冷|火热|"
        r"燃烧|冻结|灌了铅|压舱石|湿棉花|深渊|鞭子|面具|关机重启|崩溃|像|仿佛|如同)",
        re.I,
    )
    _attribution = re.compile(
        r"(?:^\s*(?:rt\s+@|[“\"「『])|---|——|台词|表示|报道称|他说|她说|书记|作者)",
        re.I,
    )
    _artifact = re.compile(
        r"(?:\b(?:mouse|computer|phone|company|market|theory|film|movie|game|system)\b|"
        r"鼠标|电脑|手机|公司|市场|理论|电影|作品|游戏|制度|国家|语言|投资者|苹果|英特尔|图|图片)",
        re.I,
    )

    def evaluate(self, request: AnalysisRequest) -> InputGateDecision:
        text = request.text.strip()
        has_self = bool(self._self.search(text))
        has_other = bool(self._other.search(text))
        has_experience = bool(self._experience.search(text))
        has_body = bool(self._body.search(text))
        has_metaphor = bool(self._metaphor.search(text))
        has_attribution = bool(self._attribution.search(text))
        has_artifact = bool(self._artifact.search(text))

        if has_attribution:
            return self._decision(
                GateAction.NEEDS_REVIEW if has_self else GateAction.EVIDENCE_ONLY,
                InputAttribution.MIXED if has_self else InputAttribution.ATTRIBUTED_OR_QUOTED,
                LanguageMode.UNCLEAR,
                DescriptionTarget.FICTIONAL_OR_QUOTED,
                False,
                0.86,
                "attributed_or_quoted_text",
            )
        if has_artifact and not (has_self and has_body):
            return self._decision(
                GateAction.EVIDENCE_ONLY,
                InputAttribution.UNCLEAR,
                LanguageMode.CONVENTIONAL_METAPHOR if has_metaphor else LanguageMode.NON_EMBODIED,
                DescriptionTarget.ARTIFACT_OR_SYSTEM,
                has_experience,
                0.82,
                "non_self_artifact_or_system_target",
            )
        if has_other and not has_self:
            return self._decision(
                GateAction.EVIDENCE_ONLY,
                InputAttribution.UNCLEAR,
                LanguageMode.CONVENTIONAL_METAPHOR if has_metaphor else LanguageMode.UNCLEAR,
                DescriptionTarget.OTHER_PERSON,
                has_experience,
                0.8,
                "explicit_non_self_person_target",
            )
        if has_metaphor and has_body and (has_self or has_experience):
            return self._decision(
                GateAction.ANALYZE,
                InputAttribution.SELF if has_self else InputAttribution.UNCLEAR,
                LanguageMode.EMBODIED_METAPHOR,
                DescriptionTarget.SELF,
                True,
                0.88,
                "direct_embodied_language",
            )
        if has_metaphor and has_experience:
            return self._decision(
                GateAction.ANALYZE,
                InputAttribution.SELF if has_self else InputAttribution.UNCLEAR,
                LanguageMode.EMBODIED_METAPHOR,
                DescriptionTarget.SELF if has_self else DescriptionTarget.UNCLEAR,
                has_self,
                0.72,
                "experiential_metaphor_without_explicit_body_reference",
            )
        if has_self and has_body and not has_metaphor:
            return self._decision(
                GateAction.EVIDENCE_ONLY,
                InputAttribution.SELF,
                LanguageMode.LITERAL_PHYSICAL,
                DescriptionTarget.SELF,
                True,
                0.78,
                "literal_physical_language",
            )
        if not (has_experience or has_body or has_metaphor):
            return self._decision(
                GateAction.ABSTAIN,
                InputAttribution.SELF if has_self else InputAttribution.UNCLEAR,
                LanguageMode.NON_EMBODIED,
                DescriptionTarget.GENERAL,
                False,
                0.9,
                "no_embodied_language_signal",
            )
        return self._decision(
            GateAction.NEEDS_REVIEW,
            InputAttribution.SELF if has_self else InputAttribution.UNCLEAR,
            LanguageMode.UNCLEAR,
            DescriptionTarget.UNCLEAR,
            False,
            0.55,
            "ambiguous_analysis_scope",
        )

    def _decision(
        self,
        action: GateAction,
        attribution: InputAttribution,
        language_mode: LanguageMode,
        target: DescriptionTarget,
        context_sufficient: bool,
        confidence: float,
        reason: str,
    ) -> InputGateDecision:
        return InputGateDecision(
            action=action,
            attribution=attribution,
            language_mode=language_mode,
            target=target,
            context_sufficient=context_sufficient,
            mapping_eligible=action == GateAction.ANALYZE,
            confidence=confidence,
            reasons=[reason],
            gate_version=self.version,
        )
