"""Shared httpx API client used by all Streamlit pages."""

import os
from typing import Any

import httpx


class ApiClientError(Exception):
    """Raised when a backend API request returns an error response."""

    def __init__(self, status_code: int, detail: str) -> None:
        self.status_code = status_code
        self.detail = detail
        super().__init__(f"[{status_code}] {detail}")


class ClinicHubApiClient:
    """HTTP client wrapping ClinicHub FastAPI endpoints."""

    def __init__(
        self,
        base_url: str | None = None,
        timeout: float = 10.0,
        token: str | None = None,
    ) -> None:
        resolved_base_url = (
            base_url or os.getenv("API_BASE_URL") or "http://localhost:8000"
        )
        self.base_url = resolved_base_url.rstrip("/")
        self.timeout = timeout
        self.token = token

    def _headers(self) -> dict[str, str]:
        headers = {"Accept": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
    ) -> Any:
        url = f"{self.base_url}{path}"
        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.request(
                    method=method,
                    url=url,
                    params=params,
                    json=json,
                    headers=self._headers(),
                )
        except httpx.RequestError as exc:
            raise ApiClientError(
                status_code=0,
                detail=f"Không thể kết nối đến API ({self.base_url}): {exc}",
            ) from exc

        if response.status_code >= 400:
            detail = self._extract_error_detail(response)
            raise ApiClientError(status_code=response.status_code, detail=detail)

        if not response.content:
            return None
        return response.json()

    @staticmethod
    def _extract_error_detail(response: httpx.Response) -> str:
        try:
            payload = response.json()
            if isinstance(payload, dict) and payload.get("detail"):
                return str(payload["detail"])
        except ValueError:
            pass
        return response.text or f"Lỗi HTTP {response.status_code}"

    # --- Health ---
    def health_check(self) -> dict[str, Any]:
        return self._request("GET", "/health")

    # --- Appointments ---
    def create_appointment(
        self, patient_id: str, time_slot_id: str
    ) -> dict[str, Any]:
        return self._request(
            "POST",
            "/api/appointments",
            json={"patient_id": patient_id, "time_slot_id": time_slot_id},
        )

    def get_appointment(self, appointment_id: str) -> dict[str, Any]:
        return self._request("GET", f"/api/appointments/{appointment_id}")

    def list_appointments(
        self,
        patient_id: str | None = None,
        status: str | None = None,
    ) -> list[dict[str, Any]]:
        params: dict[str, Any] = {}
        if patient_id:
            params["patient_id"] = patient_id
        if status:
            params["status"] = status
        return self._request("GET", "/api/appointments", params=params)

    def cancel_appointment(
        self, appointment_id: str, reason: str | None = None
    ) -> dict[str, Any]:
        payload = {"reason": reason} if reason else {}
        return self._request(
            "POST",
            f"/api/appointments/{appointment_id}/cancel",
            json=payload,
        )
