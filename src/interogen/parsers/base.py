from __future__ import annotations

from abc import ABC, abstractmethod

from interogen.models import AnalysisRequest, ParserOutput


class ParserError(RuntimeError):
    def __init__(
        self,
        message: str,
        *,
        retryable: bool = False,
        raw_output: str | None = None,
    ) -> None:
        super().__init__(message)
        self.retryable = retryable
        self.raw_output = raw_output


class MetaphorParser(ABC):
    @abstractmethod
    def parse(self, request: AnalysisRequest) -> ParserOutput:
        raise NotImplementedError
