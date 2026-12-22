# User Stories — Vai trò Bác sĩ (Doctor)

> **Đề tài:** ĐT03: ClinicHub – Đặt lịch phòng khám  
> **Phụ trách:** Quỳnh (`US-03`, `US-04`)

---

## US-03: Mở khung giờ khám

**Với tư cách là** Bác sĩ (`Doctor`),  
**Tôi muốn** tạo và mở các khung giờ khám (`TimeSlot`) theo ngày và khoảng thời gian cụ thể,  
**Để** bệnh nhân có thể xem lịch trống và đặt lịch khám phù hợp.

### Tiêu chí nghiệm thu (Acceptance Criteria)

#### Kịch bản 1: Tạo khung giờ khám hợp lệ
- **Given** bác sĩ đã đăng nhập vào hệ thống và chưa có khung giờ nào trùng trong khoảng thời gian dự kiến.
- **When** bác sĩ nhập thông tin khung giờ mới với `start_time < end_time` (ví dụ: `08:00` – `09:00`).
- **Then** hệ thống tạo thành công `TimeSlot` ở trạng thái mở (`is_booked = False`) và hiển thị khung giờ này cho bệnh nhân đặt lịch.

#### Kịch bản 2: Từ chối khung giờ không hợp lệ hoặc chồng lấn
- **Given** bác sĩ đang thao tác tạo khung giờ khám mới trên lịch làm việc của mình.
- **When** bác sĩ nhập `start_time >= end_time` **hoặc** khoảng thời gian mới bị chồng lấn với một `TimeSlot` đã tồn tại của chính bác sĩ đó.
- **Then** hệ thống từ chối tạo khung giờ, ném lỗi nghiệp vụ (`DomainError`) và hiển thị thông báo lý do cụ thể.

---

## US-04: Check-in bằng mã QR & Ghi hồ sơ khám bệnh

**Với tư cách là** Bác sĩ (`Doctor`),  
**Tôi muốn** xác nhận check-in của bệnh nhân bằng mã QR và ghi nhận hồ sơ khám bệnh (`MedicalRecord`),  
**Để** đảm bảo đúng người, đúng lịch hẹn và lưu trữ đầy đủ thông tin điều trị.

### Tiêu chí nghiệm thu (Acceptance Criteria)

#### Kịch bản 1: Check-in thành công khi quét mã QR đúng ngày khám
- **Given** lịch hẹn (`Appointment`) đang ở trạng thái chờ khám (`CONFIRMED`) và có mã token QR hợp lệ cho ngày khám hôm nay.
- **When** thực hiện quét/xác thực mã QR đúng vào ngày khám của lịch hẹn.
- **Then** hệ thống xác nhận hợp lệ và chuyển trạng thái lịch hẹn sang `CHECKED_IN`.

#### Kịch bản 2: Từ chối mã QR sai ngày hoặc sai trạng thái lịch hẹn
- **Given** bệnh nhân cung cấp mã QR để check-in tại phòng khám.
- **When** mã QR không hợp lệ, quét không đúng ngày khám, **hoặc** lịch hẹn đang ở trạng thái không thể check-in (ví dụ: đã `CANCELLED` hoặc `COMPLETED`).
- **Then** hệ thống từ chối check-in, ném lỗi trạng thái/xác thực (`InvalidAppointmentStateError` / `DomainError`) và giữ nguyên trạng thái hiện tại của lịch hẹn.

#### Kịch bản 3: Ghi hồ sơ bệnh án và hoàn tất lịch hẹn
- **Given** lịch hẹn của bệnh nhân đã ở trạng thái `CHECKED_IN`.
- **When** bác sĩ nhập triệu chứng (`symptoms`), chẩn đoán (`diagnosis` không rỗng) và đơn thuốc (`prescription`) để tạo `MedicalRecord`.
- **Then** hệ thống lưu `MedicalRecord` gắn với `appointment_id`, ghi nhận thời điểm `recorded_at`, và tự động chuyển trạng thái lịch hẹn sang `COMPLETED`.
