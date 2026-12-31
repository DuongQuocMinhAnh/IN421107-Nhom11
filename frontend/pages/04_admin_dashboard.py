from datetime import date, timedelta

import httpx
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Quản trị Admin", page_icon="📊", layout="wide")
st.title("📊 Bảng điều khiển Quản trị (Admin)")

API_BASE_URL = "http://localhost:8000"

tab_stats, tab_unlock = st.tabs(
    ["1. Thống kê chuyên khoa", "2. Mở khóa tài khoản bệnh nhân (US-05)"]
)

# --- Tab 1: Thống kê chuyên khoa ---
with tab_stats:
    st.subheader("Thống kê lượt khám & tỷ lệ hủy theo chuyên khoa")
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Từ ngày", value=date.today() - timedelta(days=30))
    with col2:
        end_date = st.date_input("Đến ngày", value=date.today())

    if st.button("Xem thống kê", type="primary"):
        try:
            with httpx.Client(timeout=10.0) as client:
                resp = client.get(
                    f"{API_BASE_URL}/api/statistics/specialties",
                    params={
                        "start_date": start_date.isoformat(),
                        "end_date": end_date.isoformat(),
                    },
                )
            if resp.status_code >= 400:
                st.error(f"Lỗi API ({resp.status_code}): {resp.text}")
            else:
                rows = resp.json()
                if not rows:
                    st.info("Chưa có dữ liệu thống kê trong khoảng thời gian này.")
                else:
                    df = pd.DataFrame(rows)
                    st.dataframe(df, use_container_width=True)
                    chart_df = df.set_index("specialty")[
                        ["completed_count", "cancelled_count"]
                    ]
                    st.bar_chart(chart_df)
        except httpx.RequestError as exc:
            st.error(f"Không kết nối được backend ({API_BASE_URL}): {exc}")

    st.divider()
    st.subheader("Tỷ lệ lấp đầy khung giờ theo ngày")
    target_date = st.date_input("Chọn ngày", value=date.today(), key="fill_rate_date")
    if st.button("Xem tỷ lệ lấp đầy"):
        try:
            with httpx.Client(timeout=10.0) as client:
                resp = client.get(
                    f"{API_BASE_URL}/api/statistics/slot-fill-rate",
                    params={"target_date": target_date.isoformat()},
                )
            if resp.status_code >= 400:
                st.error(f"Lỗi API ({resp.status_code}): {resp.text}")
            else:
                data = resp.json()
                st.metric("Tỷ lệ lấp đầy", f"{data['fill_rate'] * 100:.1f}%")
        except httpx.RequestError as exc:
            st.error(f"Không kết nối được backend ({API_BASE_URL}): {exc}")

# --- Tab 2: Mở khóa tài khoản bệnh nhân ---
with tab_unlock:
    st.subheader("Danh sách bệnh nhân bị khóa đặt lịch (US-05)")
    st.info(
        "Phần gọi API mở khóa sẽ nối trực tiếp vào endpoint quản lý bệnh nhân "
        "sau khi backend hoàn tất bảng PostgreSQL."
    )
    patient_id = st.text_input("Nhập ID bệnh nhân cần mở khóa (UUID)")
    if st.button("Mở khóa đặt lịch"):
        if not patient_id.strip():
            st.warning("Vui lòng nhập ID bệnh nhân.")
        else:
            st.warning("Endpoint mở khóa bệnh nhân sẽ được kết nối sau khi tích hợp DB.")