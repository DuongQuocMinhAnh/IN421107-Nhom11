"""Streamlit page for patients to view appointments, display signed QR codes, and cancel."""

import io

import qrcode
import streamlit as st

from services.api_client import ApiClientError, ClinicHubApiClient

st.set_page_config(page_title="Lịch hẹn của tôi", page_icon="🧾", layout="wide")
st.title("🧾 Lịch hẹn của tôi & Mã QR Check-in")

api_client = ClinicHubApiClient()


def _render_qr_png(token: str) -> bytes:
    """Render a signed QR token string into PNG bytes for display."""
    img = qrcode.make(token)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


patient_id = st.text_input(
    "Mã bệnh nhân (UUID)",
    value="11111111-1111-1111-1111-111111111111",
    help="Mặc định là bệnh nhân demo Nguyễn Văn An.",
)

if st.button("Xem lịch hẹn", type="primary") and patient_id.strip():
    try:
        st.session_state["my_appointments"] = api_client.list_appointments(
            patient_id=patient_id.strip()
        )
    except ApiClientError as exc:
        st.error(exc.detail)

appointments = st.session_state.get("my_appointments", [])
if not appointments:
    st.info("Nhấn 'Xem lịch hẹn' để tải danh sách lịch khám của bạn.")

for appt in appointments:
    with st.container(border=True):
        col_info, col_qr = st.columns([2, 1])
        with col_info:
            st.markdown(f"**Mã lịch hẹn:** `{appt['id']}`")
            st.markdown(f"**Ngày khám:** {appt.get('appointment_date', '')}")
            st.markdown(f"**Trạng thái:** `{appt['status']}`")
            st.caption(f"QR Token: `{appt.get('qr_token', '')}`")
            if appt["status"] == "CONFIRMED":
                if st.button("Hủy lịch", key=f"cancel_{appt['id']}"):
                    try:
                        api_client.cancel_appointment(appointment_id=appt["id"])
                        st.success("Đã hủy lịch hẹn.")
                        st.session_state["my_appointments"] = (
                            api_client.list_appointments(patient_id=patient_id.strip())
                        )
                        st.rerun()
                    except ApiClientError as exc:
                        st.error(exc.detail)
        with col_qr:
            if appt.get("status") == "CONFIRMED" and appt.get("qr_token"):
                qr_bytes = _render_qr_png(appt["qr_token"])
                st.image(qr_bytes, caption="Mã QR Check-in", width=180)
            else:
                st.caption("Không hiển thị QR (đã hoàn tất/hủy).")
