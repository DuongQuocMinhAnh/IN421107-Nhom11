from datetime import date
import streamlit as st

from services.api_client import api_get, api_post

st.title("Đặt lịch khám — ClinicHub")

doctor_id = st.text_input("Mã bác sĩ (UUID)")
slot_date = st.date_input("Ngày khám", value=date.today())
patient_id = st.text_input("Mã bệnh nhân (UUID)")

if st.button("Tìm khung giờ trống") and doctor_id:
    resp = api_get(
        "/slots/available",
        params={"doctor_id": doctor_id, "slot_date": slot_date.isoformat()},
    )
    if resp.status_code == 200:
        st.session_state["available_slots"] = resp.json()
    else:
        st.error(resp.json().get("detail", "Không thể tải khung giờ."))

for slot in st.session_state.get("available_slots", []):
    col1, col2 = st.columns([3, 1])
    col1.write(f"🕒 {slot['start_time']} - {slot['end_time']}")
    if col2.button("Đặt lịch", key=slot["id"]):
        book_resp = api_post(
            "/appointments/",
            json={"patient_id": patient_id, "time_slot_id": slot["id"]},
        )
        if book_resp.status_code in (200, 201):
            st.success("Đặt lịch thành công!")
        else:
            st.error(book_resp.json().get("detail", "Đặt lịch thất bại."))