# User Stories – ClinicHub

---

## US-05 · Admin: Mở khóa tài khoản bệnh nhân vi phạm hủy muộn

**User Story:**  
> As an Admin, I want to unlock a patient account that was locked due to late cancellations and reset their late-cancellation count, so that the patient can book appointments again.

**Tiêu chí nghiệm thu (Acceptance Criteria):**

1. **① Tài khoản đang bị khóa ➜ mở khóa ➜ hoạt động lại & reset bộ đếm**
   - **Given:** Tài khoản bệnh nhân đang ở trạng thái bị khóa do vi phạm hủy muộn quá ngưỡng (`MAX_LATE_CANCELLATIONS = 3`, hủy trước giờ khám dưới `24` giờ), và người dùng đã đăng nhập với vai trò `Admin`.
   - **When:** Admin thực hiện thao tác mở khóa tài khoản cho bệnh nhân đó.
   - **Then:** Tài khoản được chuyển sang trạng thái hoạt động, số lần hủy muộn được đặt lại về `0`, và bệnh nhân có thể đặt lịch khám mới.

2. **② Không phải Admin hoặc tài khoản chưa bị khóa / không tồn tại ➜ mở khóa ➜ bị từ chối**
   - **Given:** Người thực hiện không có vai trò `Admin`, hoặc tài khoản bệnh nhân không tồn tại / hiện không ở trạng thái bị khóa.
   - **When:** Gửi yêu cầu mở khóa tài khoản.
   - **Then:** Hệ thống từ chối thao tác, trả về thông báo lỗi tương ứng và giữ nguyên trạng thái tài khoản.
