from pathlib import Path

from scripts.audit_release_tree import audit_release_tree, scan_text

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_release_audit_excludes_private_and_raw_directories(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("safe", encoding="utf-8")
    private = tmp_path / "evaluation" / "manual" / "raw"
    private.mkdir(parents=True)
    (private / "result.json").write_text(
        '"token": "this-should-not-be-scanned"', encoding="utf-8"
    )

    files, findings = audit_release_tree(tmp_path)

    assert [path.name for path in files] == ["README.md"]
    assert findings == []


def test_release_audit_detects_private_host_and_secret() -> None:
    findings = scan_text(
        Path("config.txt"),
        "host=" + ".".join(("192", "168", "50", "180"))
        + '\napi_key="abcdefghijklmnop"\n',
    )

    assert {finding.rule for finding in findings} == {
        "assigned_secret",
        "private_lan_ip",
    }


def test_release_audit_allows_synthetic_example_address() -> None:
    assert scan_text(Path("case.json"), "alice@example.com") == []


def test_model_tunnel_explicitly_binds_client_loopback() -> None:
    script = (PROJECT_ROOT / "ops/macos/open_model_tunnel.sh").read_text(
        encoding="utf-8"
    )

    assert '-L "127.0.0.1:${LOCAL_PORT}:127.0.0.1:${REMOTE_PORT}"' in script
