import streamlit as st

from services.api_client import api_get, api_post

st.title("Lịch hẹn của tôi")

patient_id = st.text_input("Mã bệnh nhân (UUID)")

if st.button("Xem lịch hẹn") and patient_id:
    resp = api_get(f"/appointments/patient/{patient_id}")
    if resp.status_code == 200:
        st.session_state["my_appointments"] = resp.json()
    else:
        st.error(resp.json().get("detail", "Không thể tải lịch hẹn."))

for appt in st.session_state.get("my_appointments", []):
    col1, col2 = st.columns([3, 1])
    col1.write(f"Mã lịch: `{appt['id']}` — Trạng thái: **{appt['status']}**")
    if appt["status"] != "CANCELLED":
        if col2.button("Hủy lịch", key=f"cancel_{appt['id']}"):
            cancel_resp = api_post(f"/appointments/{appt['id']}/cancel")
            if cancel_resp.status_code == 200:
                st.success("Đã hủy lịch hẹn.")
            else:
                st.error(cancel_resp.json().get("detail", "Không thể hủy lịch."))