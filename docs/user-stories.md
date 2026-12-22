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
