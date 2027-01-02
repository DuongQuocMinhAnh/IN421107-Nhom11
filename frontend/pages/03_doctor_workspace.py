from datetime import date, time

import streamlit as st

from services.api_client import ApiClientError, ClinicHubApiClient

st.set_page_config(page_title="Không gian Bác sĩ", page_icon="🩺", layout="wide")
st.title("🩺 Không gian làm việc Bác sĩ")

api = ClinicHubApiClient()

tab_slots, tab_waiting, tab_checkin, tab_record=st.tabs([
        "1. Mở khung giờ khám",
        "2. Bệnh nhân chờ khám",
        "3. Quét QR Check-in",
        "4. Ghi hồ sơ bệnh án",
    ])

# --- Tab 1: Mở khung giờ khám ---
with tab_slots:
    st.subheader("Mở khung giờ khám mới")
    try:
        doctors = api.list_doctors()
    except ApiClientError as exc:
        st.error(f"Không tải được danh sách bác sĩ: {exc.detail}")
        doctors = []

    if not doctors:
        st.info("Chưa có bác sĩ nào hoặc backend chưa chạy.")
    else:
        doctor_map = {
            f"{d['full_name']} ({d['specialty']})": d["id"] for d in doctors
        }
        selected_label = st.selectbox("Chọn bác sĩ", list(doctor_map.keys()))
        doctor_id = doctor_map[selected_label]

        col1, col2, col3 = st.columns(3)
        with col1:
            slot_date = st.date_input("Ngày khám", value=date.today())
        with col2:
            start_time = st.time_input("Giờ bắt đầu", value=time(8, 0))
        with col3:
            end_time = st.time_input("Giờ kết thúc", value=time(9, 0))

        if st.button("Tạo khung giờ", type="primary"):
            try:
                created = api.create_slot(
                    doctor_id=doctor_id,
                    slot_date=slot_date.isoformat(),
                    start_time=start_time.isoformat(),
                    end_time=end_time.isoformat(),
                )
                st.success(
                    f"Đã mở khung giờ {created['start_time']} - {created['end_time']} "
                    f"ngày {created['slot_date']}"
                )
            except ApiClientError as exc:
                st.error(exc.detail)

        st.divider()
        st.markdown("**Khung giờ đang mở:**")
        try:
            slots = api.list_available_slots(doctor_id, slot_date.isoformat())
            if slots:
                st.dataframe(slots, use_container_width=True)
            else:
                st.caption("Không có khung giờ trống cho ngày này.")
        except ApiClientError as exc:
            st.error(exc.detail)

# --- Tab 2: Danh sách bệnh nhân chờ khám ---
with tab_waiting:
    st.subheader("Danh sách lịch hẹn")
    filter_status = st.selectbox(
        "Lọc theo trạng thái",
        options=["Tất cả", "CONFIRMED", "CHECKED_IN", "COMPLETED", "CANCELLED"],
    )
    if st.button("Tải lại danh sách"):
        st.rerun()

    try:
        status_param = None if filter_status == "Tất cả" else filter_status
        appointments = api.list_appointments(status=status_param)
        if appointments:
            st.dataframe(appointments, use_container_width=True)
        else:
            st.info("Chưa có lịch hẹn nào.")
    except ApiClientError as exc:
        st.error(exc.detail)

# --- Tab 3: Quét QR Check-in ---
with tab_checkin:
    st.subheader("Quét / Nhập mã QR Check-in")
    with st.form("qr_checkin_form"):
        qr_token_input = st.text_area(
            "Mã QR Token *",
            placeholder="Dán chuỗi QR token từ trang 'Lịch hẹn của tôi'...",
        )
        checkin_date_input = st.date_input("Ngày check-in", value=date.today())
        submitted_qr = st.form_submit_button("Xác nhận Check-in", type="primary")

    if submitted_qr:
        if not qr_token_input.strip():
            st.warning("Vui lòng nhập hoặc dán mã QR Token.")
        else:
            try:
                appt = api.check_in_qr(
                    qr_token=qr_token_input.strip(),
                    check_in_date=checkin_date_input.isoformat(),
                )
                st.success(
                    f"Check-in thành công! Lịch hẹn `{appt['id']}` "
                    f"đã chuyển sang trạng thái `{appt['status']}`."
                )
                st.json(appt)
            except ApiClientError as exc:
                st.error(f"Từ chối check-in: {exc.detail}")

# --- Tab 4: Ghi hồ sơ bệnh án ---
with tab_record:
    st.subheader("Ghi hồ sơ bệnh án (chỉ áp dụng lịch hẹn CHECKED_IN)")
    with st.form("medical_record_form"):
        appointment_id = st.text_input("Mã lịch hẹn (appointment_id)")
        symptoms = st.text_area("Triệu chứng")
        diagnosis = st.text_area("Chẩn đoán *")
        prescription = st.text_area("Đơn thuốc / Hướng điều trị")
        submitted = st.form_submit_button("Lưu hồ sơ bệnh án", type="primary")

    if submitted:
        if not appointment_id.strip() or not diagnosis.strip():
            st.warning("Vui lòng nhập đầy đủ Mã lịch hẹn và Chẩn đoán.")
        else:
            try:
                record = api.create_medical_record(
                    appointment_id=appointment_id.strip(),
                    symptoms=symptoms.strip(),
                    diagnosis=diagnosis.strip(),
                    prescription=prescription.strip(),
                )
                st.success(f"Đã lưu bệnh án thành công (ID: {record['id']}).")
                st.json(record)
            except ApiClientError as exc:
                st.error(exc.detail)