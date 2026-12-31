"""網頁與 service 之間的橋樑，只在瀏覽器（Pyodide）內使用，不含商業規則與 SQL。"""
import io
import json
import os
import urllib.request

import service
from ai_client import call_groq_ai
from demo_ai import demo_ai


def _browser_urlopen(req, timeout=None):
    """瀏覽器沒有 socket，改用 XMLHttpRequest 送出 ai_client 的請求。"""
    from js import XMLHttpRequest

    xhr = XMLHttpRequest.new()
    xhr.open(req.get_method(), req.full_url, False)
    for key, value in req.header_items():
        if key.lower() != "user-agent":  # 瀏覽器不允許自訂 User-Agent
            xhr.setRequestHeader(key, value)
    xhr.send(req.data.decode("utf-8"))
    if xhr.status != 200:
        raise RuntimeError(f"HTTP {xhr.status}")
    return io.BytesIO(xhr.responseText.encode("utf-8"))


urllib.request.urlopen = _browser_urlopen


def register(name: str, message: str, api_key: str) -> str:
    if not api_key.strip():
        return service.register_activity(name, message, ai_fn=demo_ai)
    os.environ["GROQ_API_KEY"] = api_key.strip()
    try:
        return service.register_activity(name, message, ai_fn=call_groq_ai)
    finally:
        del os.environ["GROQ_API_KEY"]


def quotas() -> str:
    return json.dumps(service.list_club_quotas(), ensure_ascii=False)


def cancel(reg_id: str) -> str:
    return service.cancel_registration(reg_id.strip())
