import httpx

BASE_URL = "http://127.0.0.1:8000"


def api_get(path: str, params: dict | None = None) -> httpx.Response:
    return httpx.get(f"{BASE_URL}{path}", params=params, timeout=10.0)


def api_post(path: str, json: dict | None = None) -> httpx.Response:
    return httpx.post(f"{BASE_URL}{path}", json=json, timeout=10.0)