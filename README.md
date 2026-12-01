# HTY Company

Ứng dụng quản lý tài liệu nội bộ gồm frontend React và REST API Django. Hệ thống tích hợp PostgreSQL, Redis, Kafka và Elasticsearch.

## Công nghệ

- **Frontend:** React, TypeScript, Vite, Tailwind CSS
- **Backend:** Python 3.12, Django 5.2, Django REST Framework, JWT
- **Dữ liệu và hạ tầng:** PostgreSQL 16, Redis 8, Kafka, Elasticsearch 8
- **Container:** Docker, Docker Compose, Nginx

## Chức năng chính

- Quản lý người dùng, phòng ban, ban và phân quyền theo vai trò.
- Quản lý tài liệu, tác giả, danh mục, thẻ và tìm kiếm.
- Chia sẻ tài liệu, bình luận, liên kết chia sẻ công khai và thao tác hàng loạt.
- Lịch sử hoạt động, thống kê quản trị và thông báo.
- Giới hạn request và quản lý token qua Redis; tích hợp Kafka và Elasticsearch cho xử lý/tìm kiếm.

## Chạy bằng Docker Compose

Cần cài Docker Desktop hoặc Docker Engine có Docker Compose v2.

### Development

Từ thư mục gốc dự án:

```powershell
docker compose --profile dev up --build -d
```

Sau khi các container khởi động:

- Frontend: <http://localhost:5173>
- Backend API: <http://localhost:8000/api>
- Django admin: <http://localhost:8000/admin/>
- Kafka UI: <http://localhost:8080>

Tạo tài khoản quản trị Django:

```powershell
docker compose --profile dev exec backend python manage.py createsuperuser
```

Xem log hoặc dừng môi trường:

```powershell
docker compose --profile dev logs -f backend
docker compose --profile dev down
```

PostgreSQL, Redis, Kafka và Elasticsearch sử dụng Docker volumes để giữ dữ liệu sau khi container dừng. Không thêm `-v` vào lệnh `down` trừ khi chủ ý xóa các volume dữ liệu.

### Production profile (template)

```powershell
docker compose --profile prod up --build -d
```

Frontend được phục vụ qua Nginx tại <http://localhost>; Nginx chuyển tiếp API đến backend. Backend dùng Gunicorn và chạy migrations/collectstatic khi khởi động.

Profile này là cấu hình mẫu để chạy container, chưa thay thế việc chuẩn bị môi trường production. Trước khi đưa lên Internet, hãy thay tất cả thông tin mặc định, cấu hình domain/HTTPS, giới hạn các port chỉ dành cho nội bộ và kiểm tra cấu hình bảo mật của Django. Đặc biệt, `DEBUG` hiện được đọc trực tiếp từ biến môi trường dạng chuỗi trong `backend/config/settings.py`; cần chuyển đổi thành boolean trước khi dựa vào giá trị `"False"` để tắt debug.

## Cấu hình môi trường

Docker Compose đọc file `.env` ở thư mục gốc nếu có. Khi không có file này, Compose dùng các giá trị mặc định khai báo trong `docker-compose.yml`, phù hợp để chạy local nhưng **không dùng cho production**.

Các biến thường cần cấu hình:

| Biến | Ý nghĩa |
| --- | --- |
| `SECRET_KEY` | Django secret key |
| `DEBUG` | Chế độ debug |
| `ALLOWED_HOSTS` | Danh sách host Django cho phép, phân cách bằng dấu phẩy |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD` | Tên database và thông tin đăng nhập PostgreSQL |
| `ACCESS_TOKEN_LIFETIME` | Thời hạn access token, tính bằng giây |
| `REFRESH_TOKEN_LIFETIME` | Thời hạn refresh token, tính bằng giờ |
| `JWT_ISSUER` | Issuer của JWT |
| `EMAIL_BACKEND`, `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_USE_TLS` | Cấu hình gửi email |
| `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `DEFAULT_FROM_EMAIL` | Tài khoản và địa chỉ email gửi |

Compose tự cấu hình host nội bộ cho database, Redis, Kafka và Elasticsearch. Không commit `.env` hoặc secret thật vào repository.

## API

Các route được gắn tiền tố `/api` và không yêu cầu dấu `/` cuối. Một số endpoint chính:

| Method | Endpoint | Mô tả |
| --- | --- | --- |
| `POST` | `/api/auth/register` | Đăng ký |
| `POST` | `/api/auth/login` | Đăng nhập |
| `POST` | `/api/auth/refresh_token` | Làm mới token |
| `GET` | `/api/auth/me` | Thông tin người dùng hiện tại |
| `GET`, `POST` | `/api/users` | Danh sách/tạo người dùng (quyền tùy vai trò) |
| `GET`, `POST` | `/api/documents` | Danh sách/tạo tài liệu |
| `GET` | `/api/search` | Tìm kiếm |
| `GET` | `/api/notifications` | Danh sách thông báo |
| `GET` | `/api/audit-logs` | Nhật ký kiểm toán |

Hầu hết API yêu cầu access token Bearer. Quyền truy cập cụ thể phụ thuộc endpoint và vai trò người dùng.

## Cấu trúc repository

```text
backend/
  apps/                 Django apps: users, documents, audit, notifications
  config/               Django settings, URLs và WSGI
frontend/
  src/                  React UI, API clients, contexts và pages
docker/
  nginx.conf            Nginx config cho frontend development
  nginx.prod.conf       Nginx config cho frontend production
Dockerfile              Multi-stage images cho backend và frontend
docker-compose.yml      Development/production profiles và dịch vụ phụ trợ
.github/workflows/      GitHub Actions CI
```

## Kiểm tra và CI

Chạy backend checks/tests trong container:

```powershell
docker compose --profile dev exec backend python manage.py check
docker compose --profile dev exec backend python manage.py test
```

Chạy frontend lint và build:

```powershell
Set-Location frontend
npm ci
npm run lint
npm run build
```

Workflow [`.github/workflows/ci.yml`](.github/workflows/ci.yml) chạy khi push hoặc pull request. Workflow kiểm tra Django, chạy tests, lint/build frontend, kiểm tra Compose và build các Docker image production.

> Backend hiện chưa có test case; `python manage.py test` sẽ chạy nhưng báo `0 tests`.
