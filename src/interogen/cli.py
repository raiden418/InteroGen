from __future__ import annotations

import json
from importlib.resources import files
from pathlib import Path
from typing import Annotated

import typer

from interogen.benchmark import run_rule_benchmark
from interogen.engine import InteroGenEngine
from interogen.models import AnalysisRequest
from interogen.parsers.llm import LLMParserSettings, OpenAICompatibleMetaphorParser
from interogen.validation import validate_against_schema, validate_record

app = typer.Typer(no_args_is_help=True, help="InteroGen research toolkit")


@app.command()
def analyze(
    text: Annotated[str, typer.Option(prompt=True, help="Text to inspect")],
    language: Annotated[str, typer.Option("--language", "-l")] = "en",
    backend: Annotated[str, typer.Option(help="rules or llm")] = "rules",
    base_url: Annotated[str, typer.Option(envvar="INTEROGEN_LLM_BASE_URL")] = (
        "http://127.0.0.1:18080/v1"
    ),
    model: Annotated[str, typer.Option(envvar="INTEROGEN_LLM_MODEL")] = (
        "interogen-qwen3:4b-q4"
    ),
) -> None:
    if backend == "rules":
        engine = InteroGenEngine()
    elif backend == "llm":
        parser = OpenAICompatibleMetaphorParser(
            LLMParserSettings(base_url=base_url, model=model)
        )
        engine = InteroGenEngine(parser=parser)
    else:
        raise typer.BadParameter("backend must be 'rules' or 'llm'")
    result = engine.analyze(AnalysisRequest(text=text, language=language))
    typer.echo(result.model_dump_json(indent=2))


@app.command("validate-record")
def validate_record_command(
    record_path: Annotated[Path, typer.Argument(exists=True, readable=True)],
    schema_path: Annotated[
        Path | None,
        typer.Option(exists=True, readable=True),
    ] = None,
) -> None:
    record = json.loads(record_path.read_text(encoding="utf-8"))
    validate_record(record)
    schema_version = record.get("schema_version", "0.1")
    default_schema = files("interogen").joinpath(
        "schemas", f"interogen-record-v{schema_version}.schema.json"
    )
    if not default_schema.is_file():
        default_schema = Path(f"schemas/interogen-record-v{schema_version}.schema.json")
    errors = validate_against_schema(record, schema_path or default_schema)
    if errors:
        for error in errors:
            typer.echo(error, err=True)
        raise typer.Exit(code=1)
    typer.echo("valid")


@app.command()
def benchmark(
    fixture: Annotated[Path, typer.Argument(exists=True, readable=True)] = Path(
        "evaluation/fixtures/rule-baseline-v0.1.jsonl"
    ),
) -> None:
    typer.echo(json.dumps(run_rule_benchmark(fixture), ensure_ascii=False, indent=2))


@app.command()
def serve(
    backend: Annotated[str, typer.Option(help="rules or llm")] = "rules",
    host: Annotated[str, typer.Option(help="Local bind address")] = "127.0.0.1",
    port: Annotated[int, typer.Option(help="Local web port")] = 8000,
    base_url: Annotated[str, typer.Option(envvar="INTEROGEN_LLM_BASE_URL")] = (
        "http://127.0.0.1:18080/v1"
    ),
    model: Annotated[str, typer.Option(envvar="INTEROGEN_LLM_MODEL")] = (
        "interogen-qwen3:4b-q4"
    ),
    open_browser: Annotated[
        bool,
        typer.Option("--open-browser/--no-open-browser", help="Open the lab in a browser"),
    ] = True,
    allow_network: Annotated[
        bool,
        typer.Option(
            "--allow-network",
            help="Acknowledge that a non-loopback bind has no authentication",
        ),
    ] = False,
) -> None:
    import webbrowser
    from threading import Timer

    from interogen.lab_server import serve_lab

    if host not in {"127.0.0.1", "::1", "localhost"} and not allow_network:
        raise typer.BadParameter(
            "non-loopback serving requires --allow-network; the lab has no authentication"
        )
    if backend == "rules":
        engine = InteroGenEngine()
    elif backend == "llm":
        engine = InteroGenEngine(
            parser=OpenAICompatibleMetaphorParser(
                LLMParserSettings(base_url=base_url, model=model)
            )
        )
    else:
        raise typer.BadParameter("backend must be 'rules' or 'llm'")
    url = f"http://{host}:{port}"
    typer.echo(f"Emotion-hypothesis lab (evidence foundation): {url}")
    typer.echo("The server is running in this terminal. Press Ctrl+C to stop it.")
    if open_browser:
        browser_timer = Timer(0.35, webbrowser.open, args=(url,))
        browser_timer.daemon = True
        browser_timer.start()
    serve_lab(engine, host=host, port=port)


if __name__ == "__main__":
    app()
