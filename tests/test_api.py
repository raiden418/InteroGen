from fastapi.testclient import TestClient

from interogen.api import create_app


def test_api_health_and_analysis() -> None:
    client = TestClient(create_app())

    health = client.get("/health").json()
    assert health["status"] == "ok"
    assert health["backend_mode"] == "rules"
    assert health["backend"] == "RuleMetaphorParser"
    assert health["gate"] == "transparent-input-gate-v0.1"
    page = client.get("/")
    assert page.status_code == 200
    assert page.headers["referrer-policy"] == "no-referrer"
    assert "frame-ancestors 'none'" in page.headers["content-security-policy"]
    assert "情绪假设实验台" in page.text
    assert "证据基础版" in page.text
    standards = client.get("/v1/test-standards").json()
    assert standards["version"] == "0.2"
    assert len(standards["standards"]) == 12
    response = client.post(
        "/v1/analyze",
        json={"text": "The room feels cold and heavy.", "language": "en"},
    )

    assert response.status_code == 200
    assert response.json()["parser_output"]["backend"] == "deterministic_rules"
