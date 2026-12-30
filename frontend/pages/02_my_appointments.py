import io

import httpx
import qrcode
import streamlit as st

st.set_page_config(page_title="Lịch hẹn của tôi", page_icon="🧾", layout="wide")
st.title("🧾 Lịch hẹn của tôi & Mã QR Check-in")

API_BASE_URL = "http://localhost:8000"


def _render_qr_png(token: str) -> bytes:
    """Render a QR token string into PNG bytes for display."""
    img = qrcode.make(token)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


patient_id = st.text_input(
    "Nhập ID bệnh nhân (UUID)",
    value="11111111-1111-1111-1111-111111111111",
    help="Mặc định là bệnh nhân demo Nguyễn Văn An trong Chương 3.",
)

if st.button("Tải danh sách lịch hẹn", type="primary"):
    if not patient_id.strip():
        st.warning("Vui lòng nhập ID bệnh nhân.")
    else:
        try:
            with httpx.Client(timeout=10.0) as client:
                resp = client.get(
                    f"{API_BASE_URL}/api/appointments",
                    params={"patient_id": patient_id.strip()},
                )
            if resp.status_code >= 400:
                st.error(f"Lỗi API ({resp.status_code}): {resp.text}")
            else:
                appointments = resp.json()
                if not appointments:
                    st.info("Bệnh nhân này chưa có lịch hẹn nào.")
                else:
                    for appt in appointments:
                        with st.container(border=True):
                            col_info, col_qr = st.columns([2, 1])
                            with col_info:
                                st.markdown(f"**Mã lịch hẹn:** `{appt['id']}`")
                                st.markdown(
                                    f"**Ngày khám:** {appt['appointment_date']}"
                                )
                                st.markdown(f"**Trạng thái:** `{appt['status']}`")
                                st.caption(f"QR Token: `{appt.get('qr_token', '')}`")
                            with col_qr:
                                if (
                                    appt.get("status") == "CONFIRMED"
                                    and appt.get("qr_token")
                                ):
                                    qr_bytes = _render_qr_png(appt["qr_token"])
                                    st.image(
                                        qr_bytes,
                                        caption="Mã QR Check-in",
                                        width=180,
                                    )
                                else:
                                    st.caption("Không hiển thị QR (đã hoàn tất/hủy).")
        except httpx.RequestError as exc:
            st.error(f"Không kết nối được backend ({API_BASE_URL}): {exc}")