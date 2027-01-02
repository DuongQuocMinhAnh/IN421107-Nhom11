# ĐT03: ClinicHub – Đặt lịch phòng khám

[![ClinicHub CI](https://github.com/DuongQuocMinhAnh/IN421107-Nhom11/actions/workflows/ci.yml/badge.svg)](https://github.com/DuongQuocMinhAnh/IN421107-Nhom11/actions/workflows/ci.yml)

> **Học phần:** IN4211 – Phát triển phần mềm hướng đối tượng  
> **Công nghệ:** Python (FastAPI Clean Architecture + Streamlit + PostgreSQL)

---

## 1. Hướng dẫn chạy bằng Docker

Sao chép tệp cấu hình môi trường mẫu và khởi chạy đồng thời 3 container (`db`, `api`, `ui`):

```bash
cp .env.example .env
docker compose up -d --build
```

Để dừng hệ thống:

```bash
docker compose down
```

---

## 2. Đường dẫn Swagger & Giao diện

- **FastAPI Swagger UI:** http://localhost:8000/docs
- **Streamlit UI:** http://localhost:8501

---

## 3. Tài khoản mẫu cho từng vai trò

| Vai trò | Email / Tên đăng nhập | Mật khẩu |
| --- | --- | --- |
| **Patient** | `patient@clinichub.local` | `Patient@123` |
| **Doctor** | `doctor@clinichub.local` | `Doctor@123` |
| **Admin** | `admin@clinichub.local` | `Admin@123` |

---

## 4. Cách chạy kiểm thử

Di chuyển vào thư mục `backend/` và chạy `pytest` kèm kiểm tra độ bao phủ mã nguồn (đạt ngưỡng tối thiểu $\ge 50\%$):

```bash
cd backend
pytest --cov=src --cov-report=term-missing --cov-fail-under=50
```

---

## 5. Bảng phân công thành viên

| STT | Họ và tên | MSSV | Vai trò | Nhiệm vụ cụ thể |
| --- | --- | --- | --- | --- |
| 1 | **Dương Quốc Minh Anh** | `0024416257` | Nhóm trưởng | Thiết kế kiến trúc Clean Architecture, Domain & Application, Docker, CI/CD, tích hợp hệ thống |
| 2 | **Phan Nguyễn Bảo Như** | `0024415701` | Thành viên | Phát triển Infrastructure (PostgreSQL, ORM, JWT, Argon2id, QR) & Presentation (FastAPI Routers) |
| 3 | **Nguyễn Ngọc Phương Quỳnh** | `0024416846` | Thành viên | Phát triển Frontend Streamlit (`pages/`, `api_client.py`), viết Unit/Integration Tests & tài liệu |
