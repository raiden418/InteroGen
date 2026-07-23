import json
import re
from pathlib import Path

from typer.testing import CliRunner

from interogen.cli import app

ROOT = Path(__file__).parents[1]
runner = CliRunner()
ANSI_ESCAPE = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")


def test_cli_analyze_with_rules() -> None:
    result = runner.invoke(
        app,
        ["analyze", "--text", "My chest feels heavy.", "--language", "en"],
    )

    assert result.exit_code == 0
    payload = json.loads(result.stdout)
    assert payload["parser_output"]["backend"] == "deterministic_rules"
    assert payload["abstained"] is False


def test_cli_rejects_unknown_backend() -> None:
    result = runner.invoke(app, ["analyze", "--text", "synthetic", "--backend", "other"])

    assert result.exit_code != 0
    assert "backend must be" in result.output


def test_cli_requires_explicit_network_exposure_acknowledgement() -> None:
    result = runner.invoke(
        app,
        ["serve", "--host", "0.0.0.0", "--no-open-browser"],
    )

    assert result.exit_code != 0
    assert "--allow-network" in ANSI_ESCAPE.sub("", result.output)


def test_cli_validates_example() -> None:
    result = runner.invoke(
        app,
        [
            "validate-record",
            str(ROOT / "schemas" / "examples" / "en-synthetic.json"),
            "--schema-path",
            str(ROOT / "schemas" / "interogen-record-v0.1.schema.json"),
        ],
    )

    assert result.exit_code == 0
    assert result.stdout.strip() == "valid"


def test_cli_uses_default_schema_from_repository() -> None:
    result = runner.invoke(
        app,
        ["validate-record", str(ROOT / "schemas" / "examples" / "zh-synthetic.json")],
    )

    assert result.exit_code == 0
    assert result.stdout.strip() == "valid"


def test_cli_selects_v02_schema_from_record() -> None:
    result = runner.invoke(
        app,
        [
            "validate-record",
            str(ROOT / "schemas" / "examples" / "zh-uncertain-self-report-v0.2.json"),
        ],
    )

    assert result.exit_code == 0
    assert result.stdout.strip() == "valid"


def test_cli_selects_v03_schema_from_record() -> None:
    result = runner.invoke(
        app,
        [
            "validate-record",
            str(ROOT / "schemas" / "examples" / "zh-negation-scope-v0.3.json"),
        ],
    )

    assert result.exit_code == 0
    assert result.stdout.strip() == "valid"


def test_cli_runs_benchmark() -> None:
    result = runner.invoke(
        app,
        ["benchmark", str(ROOT / "evaluation" / "fixtures" / "rule-baseline-v0.1.jsonl")],
    )

    assert result.exit_code == 0
    assert json.loads(result.stdout)["case_count"] == 6
