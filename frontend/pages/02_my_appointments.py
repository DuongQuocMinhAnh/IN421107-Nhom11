"""Streamlit page for patients to view and cancel their appointments."""

import streamlit as st

from services.api_client import ApiClientError, ClinicHubApiClient

st.title("🧾 Lịch hẹn của tôi")

api_client = ClinicHubApiClient()

patient_id = st.text_input("Mã bệnh nhân (UUID)", value="11111111-1111-1111-1111-111111111111")

if st.button("Xem lịch hẹn") and patient_id:
    try:
        st.session_state["my_appointments"] = api_client.list_appointments(
            patient_id=patient_id
        )
    except ApiClientError as exc:
        st.error(exc.detail)

for appt in st.session_state.get("my_appointments", []):
    col1, col2 = st.columns([3, 1])
    col1.write(f"Mã lịch: `{appt['id']}` — Trạng thái: **{appt['status']}**")
    if appt["status"] == "CONFIRMED":
        if col2.button("Hủy lịch", key=f"cancel_{appt['id']}"):
            try:
                api_client.cancel_appointment(appointment_id=appt["id"])
                st.success("Đã hủy lịch hẹn.")
            except ApiClientError as exc:
                st.error(exc.detail)
