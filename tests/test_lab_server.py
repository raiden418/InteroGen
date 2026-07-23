from threading import Thread

import httpx

from interogen.engine import InteroGenEngine
from interogen.lab_server import create_lab_server


def test_language_evidence_lab_end_to_end() -> None:
    server = create_lab_server(InteroGenEngine(), port=0)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    host, port = server.server_address
    base_url = f"http://{host}:{port}"
    try:
        with httpx.Client(trust_env=False, timeout=2) as client:
            page = client.get(base_url)
            assert page.status_code == 200
            assert page.headers["referrer-policy"] == "no-referrer"
            assert "frame-ancestors 'none'" in page.headers["content-security-policy"]
            assert "情绪假设实验台" in page.text
            assert "证据基础版" in page.text
            assert "一起看看，这些话可能在表达什么" in page.text
            assert "确定性规则解析器 · 未调用语言模型" in page.text
            assert "这段话的来源" in page.text
            assert "这是引用、转述或别人的话" in page.text
            assert "这次想做什么" in page.text
            assert "只分析语言，不解释任何人" in page.text
            assert "查看这些话里的线索" in page.text
            assert "这些线索找得对吗" in page.text
            assert "都不符合" in page.text
            assert "我不知道" in page.text
            assert "我想自己描述" in page.text
            assert "跳过" in page.text
            assert "研究与测试设置" in page.text
            assert "查看研究与开发详情" in page.text
            assert "导出当前测试 JSON" in page.text
            assert "导出完整会话 JSON" in page.text
            assert "非常不愉快" in page.text
            assert "+1 非常愉快" in page.text
            assert "极低激活" in page.text
            assert "极高激活" in page.text
            assert "本次填写者角色" in page.text
            assert "对上述坐标的把握" in page.text
            assert "原话与体验的贴合度" in page.text
            assert 'format_version:"0.3"' in page.text
            assert 'export_scope:"current_run"' in page.text
            assert 'export_scope:"session"' in page.text
            assert "saveCurrentFeedback();state.current=run" in page.text
            assert "source_context:source" in page.text
            assert 'backend_enforcement:"not_implemented_v0.1.0a0"' in page.text
            assert 'response_path:choice("response-path")' in page.text

            health = client.get(f"{base_url}/health").json()
            assert health["backend_mode"] == "rules"
            assert health["gate"] == "transparent-input-gate-v0.1"

            standards = client.get(f"{base_url}/v1/test-standards").json()
            assert standards["version"] == "0.2"
            assert len(standards["standards"]) == 12

            response = client.post(
                f"{base_url}/v1/analyze",
                json={"text": "My chest feels heavy.", "language": "en"},
            )
            assert response.status_code == 200
            assert response.json()["parser_output"]["evidence_spans"][0]["text"] == "heavy"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
