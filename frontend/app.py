"""ClinicHub Streamlit multipage application entrypoint."""

import streamlit as st

from services.api_client import ApiClientError, ClinicHubApiClient

st.set_page_config(
    page_title="ClinicHub",
    page_icon="🏥",
    layout="wide",
)

st.title("🏥 ClinicHub - Hệ thống Đặt lịch Phòng khám")
st.caption("ĐT03 · Kiến trúc Clean Architecture (FastAPI + Streamlit + PostgreSQL)")

api_client = ClinicHubApiClient()

with st.sidebar:
    st.subheader("Trạng thái hệ thống")
    try:
        health = api_client.health_check()
        if health.get("status") == "ok":
            st.success("API: Đang hoạt động")
        else:
            st.warning(f"API: {health}")
    except ApiClientError as exc:
        st.error(f"API chưa sẵn sàng: {exc.detail}")
    st.divider()
    st.caption(f"Endpoint: `{api_client.base_url}`")

st.info("Vui lòng chọn chức năng ở thanh điều hướng bên trái.")

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown("### 📅 Đặt lịch khám")
    st.write("Chọn chuyên khoa, bác sĩ và khung giờ trống.")
with col2:
    st.markdown("### 🧾 Lịch hẹn của tôi")
    st.write("Xem chi tiết lịch hẹn, mã QR và hủy lịch.")
with col3:
    st.markdown("### 👨‍⚕️ Không gian Bác sĩ")
    st.write("Mở khung giờ, check-in và ghi hồ sơ bệnh án.")
with col4:
    st.markdown("### 📊 Quản trị Admin")
    st.write("Thống kê chuyên khoa và mở khóa tài khoản.")
