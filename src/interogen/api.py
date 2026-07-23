from __future__ import annotations

import json
import os
from importlib.resources import files

from interogen import __version__
from interogen.engine import InteroGenEngine
from interogen.models import AnalysisRequest, AnalysisResult
from interogen.parsers.base import ParserError
from interogen.parsers.llm import LLMParserSettings, OpenAICompatibleMetaphorParser


def create_engine_from_environment() -> InteroGenEngine:
    backend = os.getenv("INTEROGEN_BACKEND", "rules")
    if backend == "rules":
        return InteroGenEngine()
    if backend == "llm":
        parser = OpenAICompatibleMetaphorParser(
            LLMParserSettings(
                base_url=os.getenv("INTEROGEN_LLM_BASE_URL", "http://127.0.0.1:18080/v1"),
                model=os.getenv("INTEROGEN_LLM_MODEL", "interogen-qwen3:4b-q4"),
            )
        )
        return InteroGenEngine(parser=parser)
    raise ValueError("INTEROGEN_BACKEND must be 'rules' or 'llm'")


def create_app(engine: InteroGenEngine | None = None):
    try:
        from fastapi import FastAPI, HTTPException
        from fastapi.responses import HTMLResponse
    except ImportError as exc:
        raise RuntimeError("Install InteroGen with the 'api' extra to use the API") from exc

    active_engine = engine or create_engine_from_environment()
    web_resource = files("interogen.resources").joinpath("language_evidence_lab.html")
    standards_resource = files("interogen.resources").joinpath("test_standards_v0.2.json")
    app = FastAPI(
        title="InteroGen Research API",
        version=__version__,
        description=(
            "Evidence foundation for revisable emotion hypotheses; not ground-truth emotion or "
            "physiology detection."
        ),
    )

    @app.get("/", response_class=HTMLResponse)
    def test_console() -> HTMLResponse:
        return HTMLResponse(
            web_resource.read_text(encoding="utf-8"),
            headers={
                "Cache-Control": "no-store",
                "Content-Security-Policy": (
                    "default-src 'self'; script-src 'unsafe-inline'; "
                    "style-src 'unsafe-inline'; connect-src 'self'; img-src 'self' data:; "
                    "object-src 'none'; base-uri 'none'; frame-ancestors 'none'"
                ),
                "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
                "Referrer-Policy": "no-referrer",
                "X-Content-Type-Options": "nosniff",
            },
        )

    @app.get("/health")
    def health() -> dict[str, str]:
        backend = getattr(active_engine.parser, "settings", None)
        return {
            "status": "ok",
            "version": __version__,
            "backend_mode": "llm" if backend is not None else "rules",
            "backend": active_engine.parser.__class__.__name__,
            "model": getattr(
                backend,
                "model",
                getattr(active_engine.parser, "backend_version", "unknown"),
            ),
            "gate": active_engine.gate.version,
        }

    @app.get("/v1/test-standards")
    def test_standards() -> dict:
        return json.loads(standards_resource.read_text(encoding="utf-8"))

    @app.post("/v1/analyze", response_model=AnalysisResult)
    def analyze(request: AnalysisRequest) -> AnalysisResult:
        try:
            return active_engine.analyze(request)
        except ParserError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc

    return app


app = create_app()
