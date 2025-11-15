"""Tests for WeChat client."""

from svt_assistant.wechat_client import WeChatClient


def test_format_message():
    """Test message formatting."""
    client = WeChatClient()
    
    summary = {
        "date": "2024-11-02",
        "source_url": "https://www.svtplay.se/video/test",
        "items": [
            {"sv": "Test Swedish", "zh": "测试中文"},
            {"sv": "Another item", "zh": "另一个项目"}
        ]
    }
    
    message = client._format_message(summary)
    
    assert "2024-11-02" in message
    assert "[SV] Test Swedish" in message
    assert "[ZH] 测试中文" in message
    assert "来源: SVT Rapport" in message
    assert "https://www.svtplay.se/video/test" in message


