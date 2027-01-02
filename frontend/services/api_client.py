"""Shared httpx API client used by all Streamlit pages (supports RFC 9457)."""

import os
from typing import Any

import httpx


class ApiClientError(Exception):
    """Raised when a backend API request returns an error response."""

    def __init__(
        self,
        status_code: int,
        detail: str,
        *,
        title: str | None = None,
        code: str | None = None,
    ) -> None:
        self.status_code = status_code
        self.detail = detail
        self.title = title
        self.code = code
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
        headers = {"Accept": "application/json, application/problem+json"}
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
            detail, title, code = self._extract_problem_details(response)
            raise ApiClientError(
                status_code=response.status_code,
                detail=detail,
                title=title,
                code=code,
            )

        if not response.content:
            return None
        return response.json()

    @staticmethod
    def _extract_problem_details(
        response: httpx.Response,
    ) -> tuple[str, str | None, str | None]:
        """Extract detail/title/code from RFC 9457 ProblemDetails or FastAPI JSON."""
        try:
            payload = response.json()
            if isinstance(payload, dict):
                detail = payload.get("detail") or payload.get("title")
                if detail:
                    return (
                        str(detail),
                        payload.get("title"),
                        payload.get("code"),
                    )
        except ValueError:
            pass
        return response.text or f"Lỗi HTTP {response.status_code}", None, None

    # --- Health ---
    def health_check(self) -> dict[str, Any]:
        return self._request("GET", "/health")

    # --- Patients ---
    def get_patient(self, patient_id: str) -> dict[str, Any]:
        return self._request("GET", f"/api/patients/{patient_id}")

    def unlock_patient(self, patient_id: str) -> dict[str, Any]:
        return self._request("POST", f"/api/patients/{patient_id}/unlock")

    # --- Doctors & Slots ---
    def list_doctors(self) -> list[dict[str, Any]]:
        return self._request("GET", "/api/doctors")

    def create_slot(
        self,
        doctor_id: str,
        slot_date: str,
        start_time: str,
        end_time: str,
    ) -> dict[str, Any]:
        return self._request(
            "POST",
            f"/api/doctors/{doctor_id}/slots",
            json={
                "slot_date": slot_date,
                "start_time": start_time,
                "end_time": end_time,
            },
        )

    def list_available_slots(
        self, doctor_id: str, slot_date: str
    ) -> list[dict[str, Any]]:
        return self._request(
            "GET",
            f"/api/doctors/{doctor_id}/slots",
            params={"slot_date": slot_date},
        )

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
        appointment_date: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"page": page, "page_size": page_size}
        if patient_id:
            params["patient_id"] = patient_id
        if status:
            params["status"] = status
        if appointment_date:
            params["appointment_date"] = appointment_date
        data = self._request("GET", "/api/appointments", params=params)
        if isinstance(data, dict) and "items" in data:
            return data["items"]
        return data

    def list_appointments_paginated(
        self,
        patient_id: str | None = None,
        status: str | None = None,
        appointment_date: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> dict[str, Any]:
        params: dict[str, Any] = {"page": page, "page_size": page_size}
        if patient_id:
            params["patient_id"] = patient_id
        if status:
            params["status"] = status
        if appointment_date:
            params["appointment_date"] = appointment_date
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

    def check_in_qr(
        self, qr_token: str, check_in_date: str | None = None
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {"qr_token": qr_token}
        if check_in_date:
            payload["check_in_date"] = check_in_date
        return self._request(
            "POST",
            "/api/doctors/check-in",
            json=payload,
        )
    # --- Medical Records ---
    def create_medical_record(
        self,
        appointment_id: str,
        symptoms: str,
        diagnosis: str,
        prescription: str,
    ) -> dict[str, Any]:
        return self._request(
            "POST",
            "/api/records",
            json={
                "appointment_id": appointment_id,
                "symptoms": symptoms,
                "diagnosis": diagnosis,
                "prescription": prescription,
            },
        )

    def get_medical_record_by_appointment(
        self, appointment_id: str
    ) -> dict[str, Any]:
        return self._request("GET", f"/api/records/by-appointment/{appointment_id}")
