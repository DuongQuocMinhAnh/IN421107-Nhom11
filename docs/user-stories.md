# User Stories — ĐT03: ClinicHub (Đặt lịch phòng khám)

---

## US-01 · Bệnh nhân: Đặt lịch khám theo khung giờ trống

**User Story:**  
> As a Patient, I want to book an appointment in an available time slot, so that I can visit the doctor at my chosen time.

**Tiêu chí nghiệm thu (Acceptance Criteria):**

1. **Đặt lịch thành công khi tài khoản hợp lệ và khung giờ còn trống**
   - **Given:** Tài khoản bệnh nhân hợp lệ (`is_booking_locked = False`) và khung giờ khám còn trống (`is_booked = False`).
   - **When:** Bệnh nhân thực hiện đặt lịch vào khung giờ đó.
   - **Then:** Hệ thống tạo `Appointment` ở trạng thái `CONFIRMED` và đánh dấu khung giờ `is_booked = True`.

2. **Chặn đặt trùng khung giờ đã có người đặt**
   - **Given:** Khung giờ khám đã có người đặt (`is_booked = True`).
   - **When:** Bệnh nhân gửi yêu cầu đặt lịch vào khung giờ đó.
   - **Then:** Hệ thống từ chối đặt lịch và ném lỗi `SlotAlreadyBookedError`.

3. **Chặn tài khoản đang bị khóa quyền đặt lịch**
   - **Given:** Tài khoản bệnh nhân đang bị khóa quyền đặt lịch (`is_booking_locked = True`).
   - **When:** Bệnh nhân thực hiện đặt lịch khám.
   - **Then:** Hệ thống từ chối đặt lịch và ném lỗi `PatientBookingLockedError`.

---

## US-02 · Bệnh nhân: Hủy lịch hẹn & Kiểm soát hủy muộn

**User Story:**  
> As a Patient, I want to cancel my appointment when needed, while the system enforces late-cancellation rules, so that clinic slots are used fairly.

**Tiêu chí nghiệm thu (Acceptance Criteria):**

1. **Hủy đúng hạn (trước giờ khám ≥ 2 giờ)**
   - **Given:** Lịch hẹn đang ở trạng thái `CONFIRMED` và thời điểm hủy trước giờ khám ≥ 2 giờ.
   - **When:** Bệnh nhân thực hiện hủy lịch hẹn.
   - **Then:** Lịch hẹn chuyển sang `CANCELLED`, giải phóng khung giờ (`is_booked = False`) và giữ nguyên `late_cancel_count`.

2. **Hủy muộn (trước giờ khám < 2 giờ) chạm ngưỡng 3 lần**
   - **Given:** Bệnh nhân hủy lịch trước giờ khám < 2 giờ và đã tích lũy đủ ngưỡng 3 lần hủy muộn.
   - **When:** Bệnh nhân thực hiện hủy muộn lần thứ 3.
   - **Then:** Hệ thống tăng `late_cancel_count` lên `3` và tự động bật `is_booking_locked = True` (khóa quyền đặt lịch).

---

## US-03 · Bác sĩ: Mở khung giờ khám

**User Story:**  
> As a Doctor, I want to create and open time slots for specific dates and times, so that patients can view available slots and book appointments.

**Tiêu chí nghiệm thu (Acceptance Criteria):**

1. **Tạo khung giờ khám hợp lệ**
   - **Given:** Bác sĩ đã đăng nhập vào hệ thống và chưa có khung giờ nào trùng trong khoảng thời gian dự kiến.
   - **When:** Bác sĩ nhập thông tin khung giờ mới với `start_time < end_time` (ví dụ: `08:00` – `09:00`).
   - **Then:** Hệ thống tạo thành công `TimeSlot` ở trạng thái mở (`is_booked = False`) và hiển thị khung giờ này cho bệnh nhân đặt lịch.

2. **Từ chối khung giờ không hợp lệ hoặc chồng lấn**
   - **Given:** Bác sĩ đang thao tác tạo khung giờ khám mới trên lịch làm việc của mình.
   - **When:** Bác sĩ nhập `start_time >= end_time` hoặc khoảng thời gian mới bị chồng lấn với một `TimeSlot` đã tồn tại của chính bác sĩ đó.
   - **Then:** Hệ thống từ chối tạo khung giờ, ném lỗi nghiệp vụ (`DomainError`) và hiển thị thông báo lý do cụ thể.

---

## US-04 · Bác sĩ: Check-in bằng mã QR & Ghi hồ sơ khám bệnh

**User Story:**  
> As a Doctor, I want to verify patient check-in via QR code and record medical records, so that clinic visits are accurate and treatment history is preserved.

**Tiêu chí nghiệm thu (Acceptance Criteria):**

1. **Check-in thành công khi quét mã QR đúng ngày khám**
   - **Given:** Lịch hẹn (`Appointment`) đang ở trạng thái chờ khám (`CONFIRMED`) và có mã token QR hợp lệ cho ngày khám hôm nay.
   - **When:** Thực hiện quét/xác thực mã QR đúng vào ngày khám của lịch hẹn.
   - **Then:** Hệ thống xác nhận hợp lệ và chuyển trạng thái lịch hẹn sang `CHECKED_IN`.

2. **Từ chối mã QR sai ngày hoặc sai trạng thái lịch hẹn**
   - **Given:** Bệnh nhân cung cấp mã QR để check-in tại phòng khám.
   - **When:** Mã QR không hợp lệ, quét không đúng ngày khám, hoặc lịch hẹn đang ở trạng thái không thể check-in (ví dụ: đã `CANCELLED` hoặc `COMPLETED`).
   - **Then:** Hệ thống từ chối check-in, ném lỗi trạng thái/xác thực (`InvalidAppointmentStateError` / `InvalidCheckInDateError` / `DomainError`) và giữ nguyên trạng thái hiện tại của lịch hẹn.

3. **Ghi hồ sơ bệnh án và hoàn tất lịch hẹn**
   - **Given:** Lịch hẹn của bệnh nhân đã ở trạng thái `CHECKED_IN`.
   - **When:** Bác sĩ nhập triệu chứng (`symptoms`), chẩn đoán (`diagnosis` không rỗng) và đơn thuốc (`prescription`) để tạo `MedicalRecord`.
   - **Then:** Hệ thống lưu `MedicalRecord` gắn với `appointment_id`, ghi nhận thời điểm `recorded_at`, và tự động chuyển trạng thái lịch hẹn sang `COMPLETED`.

---

## US-05 · Admin: Mở khóa tài khoản bệnh nhân vi phạm hủy muộn

**User Story:**  
> As an Admin, I want to unlock a patient account that was locked due to late cancellations and reset their late-cancellation count, so that the patient can book appointments again.

**Tiêu chí nghiệm thu (Acceptance Criteria):**

1. **Tài khoản đang bị khóa → mở khóa → hoạt động lại & reset bộ đếm**
   - **Given:** Tài khoản bệnh nhân đang ở trạng thái bị khóa do vi phạm hủy muộn quá ngưỡng (`MAX_LATE_CANCELLATIONS = 3`, hủy trước giờ khám dưới `2` giờ), và người dùng đã đăng nhập với vai trò `Admin`.
   - **When:** Admin thực hiện thao tác mở khóa tài khoản cho bệnh nhân đó.
   - **Then:** Tài khoản được chuyển sang trạng thái hoạt động (`is_booking_locked = False`), số lần hủy muộn được đặt lại về `0`, và bệnh nhân có thể đặt lịch khám mới.

2. **Không phải Admin hoặc tài khoản chưa bị khóa / không tồn tại → mở khóa → bị từ chối**
   - **Given:** Người thực hiện không có vai trò `Admin`, hoặc tài khoản bệnh nhân không tồn tại / hiện không ở trạng thái bị khóa.
   - **When:** Gửi yêu cầu mở khóa tài khoản.
   - **Then:** Hệ thống từ chối thao tác, trả về thông báo lỗi tương ứng và giữ nguyên trạng thái tài khoản.
