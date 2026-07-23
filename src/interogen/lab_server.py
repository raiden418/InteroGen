from __future__ import annotations

import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.resources import files
from typing import Any

from pydantic import ValidationError

from interogen import __version__
from interogen.engine import InteroGenEngine
from interogen.models import AnalysisRequest
from interogen.parsers.base import ParserError

MAX_REQUEST_BYTES = 1_000_000


def create_lab_server(
    engine: InteroGenEngine,
    host: str = "127.0.0.1",
    port: int = 8000,
) -> ThreadingHTTPServer:
    web_resource = files("interogen.resources").joinpath("language_evidence_lab.html")
    standards_resource = files("interogen.resources").joinpath("test_standards_v0.2.json")

    class LanguageEvidenceHandler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            if self.path == "/":
                self._send(
                    HTTPStatus.OK,
                    web_resource.read_text(encoding="utf-8"),
                    "text/html; charset=utf-8",
                )
                return
            if self.path == "/health":
                settings = getattr(engine.parser, "settings", None)
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "status": "ok",
                        "version": __version__,
                        "backend_mode": "llm" if settings is not None else "rules",
                        "backend": engine.parser.__class__.__name__,
                        "model": getattr(
                            settings,
                            "model",
                            getattr(engine.parser, "backend_version", "unknown"),
                        ),
                        "gate": engine.gate.version,
                    },
                )
                return
            if self.path == "/v1/test-standards":
                self._send(
                    HTTPStatus.OK,
                    standards_resource.read_text(encoding="utf-8"),
                    "application/json; charset=utf-8",
                )
                return
            self._send_json(HTTPStatus.NOT_FOUND, {"detail": "not found"})

        def do_POST(self) -> None:
            if self.path != "/v1/analyze":
                self._send_json(HTTPStatus.NOT_FOUND, {"detail": "not found"})
                return
            try:
                request = AnalysisRequest.model_validate(self._read_json())
                result = engine.analyze(request)
            except ValidationError as exc:
                self._send_json(
                    HTTPStatus.UNPROCESSABLE_ENTITY,
                    {"detail": exc.errors(include_url=False)},
                )
                return
            except ValueError as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"detail": str(exc)})
                return
            except ParserError as exc:
                self._send_json(HTTPStatus.BAD_GATEWAY, {"detail": str(exc)})
                return
            self._send_json(HTTPStatus.OK, result.model_dump(mode="json"))

        def _read_json(self) -> Any:
            content_length = int(self.headers.get("Content-Length", "0"))
            if content_length <= 0 or content_length > MAX_REQUEST_BYTES:
                raise ValueError("request body size is invalid")
            return json.loads(self.rfile.read(content_length))

        def _send_json(self, status: HTTPStatus, payload: Any) -> None:
            self._send(
                status,
                json.dumps(payload, ensure_ascii=False),
                "application/json; charset=utf-8",
            )

        def _send(self, status: HTTPStatus, body: str, content_type: str) -> None:
            encoded = body.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(encoded)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
                "connect-src 'self'; img-src 'self' data:; object-src 'none'; "
                "base-uri 'none'; frame-ancestors 'none'",
            )
            self.end_headers()
            self.wfile.write(encoded)

    return ThreadingHTTPServer((host, port), LanguageEvidenceHandler)


def serve_lab(engine: InteroGenEngine, host: str = "127.0.0.1", port: int = 8000) -> None:
    server = create_lab_server(engine, host, port)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
