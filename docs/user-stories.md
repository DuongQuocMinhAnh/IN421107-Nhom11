> **US-01 · Bệnh nhân: đặt lịch khám theo khung giờ trống**
> 1. Tài khoản hợp lệ (`is_booking_locked = False`), khung giờ còn trống (`is_booked = False`) ➔ đặt lịch ➔ tạo `Appointment` và đánh dấu `is_booked = True`
> 2. Khung giờ đã có người đặt (`is_booked = True`) ➔ đặt lịch ➔ bị từ chối (`SlotAlreadyBookedError`, không trùng lịch)
> 3. Tài khoản đang bị khóa quyền đặt lịch (`is_booking_locked = True`) ➔ đặt lịch ➔ bị từ chối (`PatientBookingLockedError`)

> **US-02 · Bệnh nhân: hủy lịch hẹn & kiểm soát hủy muộn**
> 1. Hủy đúng hạn (trước giờ khám ≥ 2 giờ) ➔ hủy lịch ➔ giải phóng khung giờ (`is_booked = False`), giữ nguyên `late_cancel_count`
> 2. Hủy muộn (trước giờ khám < 2 giờ) chạm ngưỡng 3 lần ➔ hủy lịch ➔ tăng `late_cancel_count` và tự động bật `is_booking_locked = True` (khóa quyền đặt lịch)

> **US-05 · Quản trị viên: mở khóa tài khoản bệnh nhân vi phạm**
> 1. Tài khoản bệnh nhân đang bị khóa (`IsBookingLocked = True`) ➔ Admin thực hiện mở khóa ➔ chuyển cờ khóa về `False` và đặt lại `CancellationCount = 0`
> 2. Tài khoản bệnh nhân đang hoạt động bình thường (`IsBookingLocked = False`) ➔ Admin thao tác mở khóa ➔ hệ thống thông báo tài khoản hiện không ở trạng thái khóa