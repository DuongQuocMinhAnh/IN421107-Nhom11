"""Streamlit page for patients to search available slots and book appointments."""

from datetime import date, timedelta

import streamlit as st

from services.api_client import ApiClientError, ClinicHubApiClient

st.title("📅 Đặt lịch khám — ClinicHub")

api_client = ClinicHubApiClient()

doctor_id = st.text_input("Mã bác sĩ (UUID)", value="22222222-2222-2222-2222-222222222222")
slot_date = st.date_input("Ngày khám", value=date.today() + timedelta(days=1))
patient_id = st.text_input("Mã bệnh nhân (UUID)", value="11111111-1111-1111-1111-111111111111")

if st.button("Tìm khung giờ trống") and doctor_id:
    try:
        st.session_state["available_slots"] = api_client.list_available_slots(
            doctor_id=doctor_id,
            slot_date=slot_date.isoformat(),
        )
    except ApiClientError as exc:
        st.error(exc.detail)

for slot in st.session_state.get("available_slots", []):
    col1, col2 = st.columns([3, 1])
    col1.write(f"🕒 {slot['start_time']} - {slot['end_time']}")
    if col2.button("Đặt lịch", key=slot["id"]):
        try:
            api_client.create_appointment(
                patient_id=patient_id,
                time_slot_id=slot["id"],
            )
            st.success("Đặt lịch thành công!")
        except ApiClientError as exc:
            st.error(exc.detail)
