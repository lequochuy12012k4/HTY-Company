<table>
  <tr>
    <td width="100" valign="middle">
      <img src="frontend/public/icon.png" alt="HTY Company Logo" width="100">
    </td>
    <td valign="middle">
      <h1>HTY Company — Hệ thống Quản lý & Cộng tác Tài liệu Nội bộ</h1>
      <p><em>Enterprise-grade Document Management System built with Django REST Framework (MVC) & React TypeScript</em></p>
    </td>
  </tr>
</table>

## 🌐 Đường dẫn Hệ thống & Thông tin Liên hệ

* **Website Production (Cloudflare Workers):** <a href="https://hty-company.quochuy120124.workers.dev" target="_blank">https://hty-company.quochuy120124.workers.dev</a>
* **Interactive API Documentation (Swagger UI):** <a href="https://hty-company.quochuy120124.workers.dev/api/v1/docs" target="_blank">https://hty-company.quochuy120124.workers.dev/api/v1/docs</a>
* **ReDoc Specification:** <a href="https://hty-company.quochuy120124.workers.dev/api/v1/redoc" target="_blank">https://hty-company.quochuy120124.workers.dev/api/v1/redoc</a>
* **Readiness & Dependency Healthcheck:** <a href="https://hty-company.quochuy120124.workers.dev/api/health/ready" target="_blank">https://hty-company.quochuy120124.workers.dev/api/health/ready</a>

> **Ghi chú về dịch vụ Cloud:** Các dịch vụ đám mây miễn phí có thể tự động chuyển sang chế độ tạm nghỉ khi không có truy cập trong thời gian dài. Nếu cần hỗ trợ kiểm tra hoặc demo trực tiếp, xin vui lòng liên hệ:

<table>
  <tr>
    <td style="vertical-align: middle;">
      <a href="https://www.facebook.com/lequochuy12012k4" target="_blank">
        <img src="https://img.shields.io/badge/Facebook-1877F2?style=for-the-badge&logo=facebook&logoColor=white" alt="Facebook">
      </a>
    </td>
    <td style="vertical-align: middle; padding-left: 10px;"><strong style="font-size: 1.2em;">Lê Quốc Huy</strong></td>
  </tr>
  <tr>
    <td style="vertical-align: middle;">
      <a href="mailto:lequochuy12012k4@gmail.com">
        <img src="https://img.shields.io/badge/Gmail-D14836?style=for-the-badge&logo=gmail&logoColor=white" alt="Gmail">
      </a>
    </td>
    <td style="vertical-align: middle; padding-left: 10px;"><strong style="font-size: 1.2em;">lequochuy12012k4@gmail.com</strong></td>
  </tr>
</table>

---

## 📖 Giới thiệu Dự án

**HTY Company** là giải pháp phần mềm quản trị, tìm kiếm và cộng tác tài liệu nội bộ dành cho doanh nghiệp, được thiết kế theo tiêu chuẩn sản xuất hiện đại:
- **Kiến trúc phân tầng sạch:** Tách biệt hoàn toàn Client-side (SPA) và Server-side (REST API) theo mô hình **MVC + Service Layer**.
- **An toàn tuyệt đối trên Client:** Loại bỏ hoàn toàn việc lưu trữ Token trong `localStorage`. Hệ thống sử dụng mô hình kết hợp **In-memory RAM (Access Token)** và **First-party `HttpOnly`, `SameSite=Lax` Cookie (Refresh Token)** thông qua reverse proxy của Cloudflare Worker.
- **Hạ tầng phân tán & Hướng sự kiện (Event-Driven):** Tích hợp Message Broker (Apache Kafka) cùng Search Engine (Elasticsearch / OpenSearch) để bóc tách nội dung tập tin và phục vụ tìm kiếm toàn văn mili-giây mà không gây nghẽn luồng xử lý HTTP chính.

---

## 🛠️ Ngăn xếp Công nghệ (Tech Stack)

### Phía Frontend
![React](https://img.shields.io/badge/React_19-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white)
![Tailwind CSS v4](https://img.shields.io/badge/Tailwind_CSS_v4-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)
![Recharts](https://img.shields.io/badge/Recharts-22b5bf?style=for-the-badge&logo=d3.js&logoColor=white)

### Phía Backend
![Python](https://img.shields.io/badge/Python_3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Django 5.2](https://img.shields.io/badge/Django_5.2-092E20?style=for-the-badge&logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/DRF-ff1709?style=for-the-badge&logo=django&logoColor=white)
![Swagger](https://img.shields.io/badge/Swagger_OpenAPI_3-85EA2D?style=for-the-badge&logo=swagger&logoColor=black)

### Cơ sở dữ liệu & Hạ tầng dịch vụ
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)
![Redis](https://img.shields.io/badge/Redis_/_Valkey-DC382D?style=for-the-badge&logo=redis&logoColor=white)
![Apache Kafka](https://img.shields.io/badge/Apache_Kafka-231F20?style=for-the-badge&logo=apachekafka&logoColor=white)
![OpenSearch](https://img.shields.io/badge/Elasticsearch_/_OpenSearch-005571?style=for-the-badge&logo=opensearch&logoColor=white)

### Lưu trữ tập tin & Môi trường triển khai
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Supabase S3](https://img.shields.io/badge/Supabase_Storage_S3-3ECF8E?style=for-the-badge&logo=supabase&logoColor=white)
![Render](https://img.shields.io/badge/Render-46E3B7?style=for-the-badge&logo=render&logoColor=black)
![Cloudflare Workers](https://img.shields.io/badge/Cloudflare_Workers-F38020?style=for-the-badge&logo=cloudflare&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions_CI-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)

---

## 🏛️ Sơ đồ Kiến trúc Hệ thống

```text
               +-------------------------------------------------------------+
               |                  Client (Web Browser)                       |
               |       React 19 + TypeScript + Tailwind v4 (SPA)             |
               +------------------------------+------------------------------+
                                              |
                          Requests (/api/v1/*)|  Static Assets
                                              v
               +-------------------------------------------------------------+
               |             Cloudflare Workers Edge Network                 |
               |  - Phục vụ Static SPA Assets (HTML, JS, CSS, theme-init.js) |
               |  - Reverse Proxy /api/v1/* -> Render Backend                |
               |  - Bảo vệ chống Bot tự động với Cloudflare Turnstile        |
               +------------------------------+------------------------------+
                                              |
                                              | HTTPS Forwarding
                                              v
               +-------------------------------------------------------------+
               |                    Render Web Service                       |
               |           Gunicorn (WSGI) - Django REST Framework           |
               |                                                             |
               |  [Controllers] -> [Services] -> [Repositories/Models]       |
               |  - Phân quyền RBAC (ADMIN / MANAGER / STAFF)                |
               |  - Rate Limiting (Redis) & Trích xuất X-Request-ID          |
               |  - Idempotency & Optimistic Locking (versioning)            |
               +-------+--------------------+-------------------+------------+
                       |                    |                   |
        Ghi/Đọc dữ liệu|    Cache & Sessions|    Tập tin đính kèm
                       v                    v                   v
              +----------------+    +----------------+   +-------------------+
              |  Aiven Postgres|    |  Aiven Valkey  |   |Supabase Storage S3|
              |   (Primary DB) |    | (Redis Engine) |   | (Document Files)  |
              +----------------+    +----------------+   +-------------------+
                       |                    ^
         Sự kiện Kafka |                    | Khử trùng lặp (Dedup)
                       v                    |
              +----------------+            |
              |  Aiven Apache  |------------+
              |     Kafka      |
              +--------+-------+
                       |
            +----------+----------+
            |                     |
            v                     v
   +--------------------+  +--------------------+
   |  Document Consumer |  |Notification Worker|
   | - Bóc tách PDF/DOCX|  | - Deduplication key|
   | - Index OpenSearch |  | - In-app alerts    |
   +----------+---------+  | - Async SMTP Mail  |
              |            +--------------------+
              v
   +--------------------+
   |   Aiven OpenSearch |
   |  (Full-text Search)|
   +--------------------+
```

---

## ✨ Tính năng Nổi bật

### 1. Cơ chế Xác thực & An ninh Vững chắc
- **Chống rò rỉ Token (XSS-proof):** `accessToken` ngắn hạn chỉ nằm trong RAM JavaScript. `refreshToken` dài hạn được bảo vệ an toàn trong Cookie `HttpOnly`, `SameSite=Lax`, `Secure` tại endpoint `/api/v1/auth`.
- **Quản lý Vòng đời Phiên tại Redis:** Hỗ trợ xoay vòng Refresh Token (Token Rotation), lưu trữ mã băm SHA-256 trên Redis; cơ chế Blacklist thu hồi Access Token tức thời khi người dùng đăng xuất.
- **Phòng thủ Đa tầng:**
  - Tích hợp **Cloudflare Turnstile** tại Đăng ký/Đăng nhập để chặn triệt để automated bots.
  - Bộ kiểm soát tốc độ truy cập (Rate Limiting) tại Redis kèm giao diện đếm ngược tự động khi kích hoạt mã lỗi `429 Too Many Requests`.
  - Bộ chuẩn hóa mật khẩu (`StrongPasswordValidator`): độ dài 8–16 ký tự, gồm chữ in hoa, in thường, chữ số, ký tự đặc biệt và nghiêm cấm trùng lặp `username`.
  - Kiểm tra tính xác thực của tập tin tải lên thông qua **Magic Bytes** nhị phân; tự động làm sạch tên tập tin tiếng Việt có dấu sang định dạng an toàn cho S3.
  - Thiết lập nghiêm ngặt các tiêu đề HTTP: `Content-Security-Policy (CSP)`, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `HSTS`.

### 2. Kiểm soát Quyền hạn theo Vai trò (RBAC) & Cơ cấu Doanh nghiệp
- **Cơ cấu Phòng / Ban linh hoạt:** Đăng ký tự động lọc danh sách Ban theo đúng Phòng đã chọn.
- **Admin:** Toàn quyền quản trị nhân sự, khởi tạo hoặc giải thể Phòng/Ban, theo dõi Audit Log và xem biểu đồ phân tích hệ thống.
- **Trưởng phòng (`MANAGER`):** Giám sát và chỉnh sửa nhân viên (`STAFF`) trực thuộc phòng ban của mình; có quyền quản lý thêm/xóa Ban trong phòng ban được phân bổ.
- **Nhân viên (`STAFF`):** Quản lý tài liệu cá nhân, tham gia chia sẻ nội bộ và tương tác tài liệu được cấp quyền.

### 3. Quản lý Tài liệu, Phân loại & Xem trước
- Đảm bảo toàn vẹn dữ liệu đa bảng bằng giao dịch nguyên tử (`transaction.atomic`) kết hợp ghi nhật ký hệ thống (`AuditLog`).
- **Danh mục Phân cấp (Nested Categories) & Thẻ (Tags):** Tổ chức tài liệu theo mô hình cây thư mục đa tầng kết hợp phân loại nhãn linh hoạt.
- **Xem trước Đa định dạng (In-browser Preview):** Đọc trực tiếp không cần tải về với **PDF**, **DOCX** (`docx-preview`), **XLSX** (`SheetJS`), và **TXT/MD/CSV**.
- **Thao tác Hàng loạt (Bulk Operations):** Xóa, chuyển danh mục, gắn thẻ, chia sẻ hàng loạt, tải nén đa tài liệu thành file **ZIP** và xuất dữ liệu thống kê ra **Excel (`.xlsx`) / CSV**.

### 4. Tìm kiếm Toàn văn Đột phá (Kafka + OpenSearch / Elasticsearch)
- Tiến trình chạy nền đồng bộ hóa dữ liệu từ Kafka sang OpenSearch, tự động bóc tách chữ từ tài liệu PDF/DOCX mà không chặn luồng người dùng.
- Hỗ trợ 3 chế độ tìm kiếm: **Smart (Fuzzy + Phrase Prefix)**, **Cụm từ Chính xác (`"..."`)**, và **Ký tự Đại diện (`*`, `?`)**.
- Lọc theo ngày, kích cỡ file, định dạng, phòng ban, tác giả, danh mục cha/con; lưu vết lịch sử tìm kiếm trên Redis và cho phép lưu bộ lọc yêu thích (Saved Searches).

### 5. Chia sẻ, Cộng tác & Trải nghiệm Người dùng
- **Chia sẻ Linh hoạt:** Phân chia rõ ràng tab **Theo Phòng ban** hoặc **Theo Người dùng (qua Email đồng nghiệp)** cùng 3 cấp độ quyền (`OWNER`, `EDITOR`, `VIEWER`).
- **Liên kết Công khai có Mật khẩu & Thời hạn:** Cung cấp URL chia sẻ cho đối tác bên ngoài với tùy chọn mật khẩu bảo vệ, giới hạn số lượt tải (khóa bi quan `select_for_update`) và nút Khóa/Mở khóa/Xóa tức thì.
- **Bình luận Trao đổi:** Hỗ trợ bình luận và phản hồi phân nhánh theo từng tài liệu.
- **Thông báo & Email Bất đồng bộ:** Gửi thông báo trong ứng dụng và chuyển tiếp Email qua Kafka Consumer (có trang cấu hình tùy biến thông báo cho từng cá nhân).
- **Giao diện Hiện đại:** Chuyển đổi giao diện **Sáng / Tối / Theo hệ thống** mượt mà không chớp màn hình; trang Chào mừng (Landing Page) trực quan.

---

## 📂 Cấu trúc Dự án

```text
HTY-Company/
├── backend/                          # Django REST API (Kiến trúc MVC + Service Layer)
│   ├── config/                       # Thiết lập cấu hình hệ thống, URL v1, ASGI/WSGI
│   │   ├── settings.py
│   │   ├── urls.py                   # Điểm định tuyến chính /api/v1/*, Swagger, Health
│   │   └── wsgi.py
│   ├── core/                         # Các module lõi dùng chung
│   │   ├── cache.py                  # Dịch vụ đệm dữ liệu Redis
│   │   ├── exceptions.py             # Bộ chuyển đổi lỗi chuẩn hóa (Throttled 429)
│   │   ├── health.py                 # Kiểm tra tính sẵn sàng các dịch vụ phụ thuộc
│   │   ├── idempotency.py            # Chống trùng lặp Idempotency-Key & ConflictError 409
│   │   ├── middleware.py             # CSP, Tracing Request ID qua X-Request-ID
│   │   ├── pagination.py             # Phân trang chuẩn hóa
│   │   ├── test_utils.py             # FakeRedis và IsolatedMedia phục vụ kiểm thử
│   │   ├── throttling.py             # Chống spam dựa trên khóa Redis
│   │   ├── turnstile.py              # Xác thực server-side Cloudflare Turnstile
│   │   ├── utils.py                  # Trích xuất metadata client IP/User-Agent
│   │   └── validators.py             # Kiểm tra Magic bytes, dung lượng & mật khẩu mạnh
│   ├── apps/
│   │   ├── users/                    # Module định danh, người dùng & cơ cấu tổ chức
│   │   │   ├── controllers/          # Tầng Controller (AuthController, UserController,...)
│   │   │   ├── middleware/           # Tầng Middleware xác thực JWT Redis
│   │   │   ├── models/               # Tầng Model (User, Department, Division)
│   │   │   ├── permissions/          # Tầng Phân quyền vai trò RBAC
│   │   │   ├── serializers/          # Tầng Serialization & Data Validation
│   │   │   └── services/             # Tầng Nghiệp vụ (AuthService, UserService,...)
│   │   ├── documents/                # Module nghiệp vụ tài liệu, tìm kiếm & chia sẻ
│   │   │   ├── controllers/          # DocumentController, CollaborationController,...
│   │   │   ├── management/commands/  # Worker Kafka đồng bộ OpenSearch & Reindex CLI
│   │   │   ├── models/               # Document, Author, Category, Tag, Share, Comment,...
│   │   │   ├── serializers/          # DocumentSerializer, BulkSerializer,...
│   │   │   └── services/             # DocumentService, KafkaProducer, OpenSearchService,...
│   │   ├── audit/                    # Module ghi nhận nhật ký kiểm toán & thống kê
│   │   │   ├── controllers/          # AnalyticsController, AuditLogController
│   │   │   ├── models/               # AuditLog Model
│   │   │   ├── serializers/          # AuditLogSerializer
│   │   │   └── services/             # AnalyticsService, AuditService
│   │   └── notifications/            # Module thông báo nội bộ & gửi thư
│   │       ├── controllers/          # NotificationController
│   │       ├── management/commands/  # Worker Kafka xử lý thông báo và email bất đồng bộ
│   │       ├── models/               # Notification, NotificationPreference
│   │       └── services/             # NotificationService, NotificationProducer
│   ├── Dockerfile                    # Docker build phục vụ môi trường Production (Render)
│   ├── start.sh                      # Shell script chạy migrate, background workers & gunicorn
│   ├── manage.py
│   └── requirements.txt
├── frontend/                         # Ứng dụng Single Page Application (React + Vite + TS)
│   ├── public/                       # Tài nguyên tĩnh, favicon, logo icon.png, theme-init.js
│   ├── worker/
│   │   └── index.js                  # Cloudflare Worker đóng vai trò Reverse Proxy /api/v1/*
│   ├── src/
│   │   ├── api/                      # Axios client (interceptor refresh token, tokenStore)
│   │   ├── components/               # TurnstileWidget, PreviewModal, ThemeSwitcher, Layout
│   │   ├── context/                  # AuthContext, ThemeContext
│   │   ├── pages/                    # Toàn bộ trang giao diện chức năng của hệ thống
│   │   ├── types/                    # Định nghĩa kiểu dữ liệu TypeScript (Auth, Doc, Admin)
│   │   ├── App.tsx                   # Định tuyến đường dẫn ứng dụng
│   │   └── index.css                 # Thiết lập cấu hình Tailwind CSS v4 & Dark mode
│   ├── wrangler.jsonc                # Cấu hình triển khai Cloudflare Workers SPA
│   ├── package.json
│   └── vite.config.ts                # Cấu hình Vite & Development Proxy /api/v1/*
├── .github/
│   └── workflows/
│       └── ci.yml                    # CI Pipeline: Kiểm tra Backend Tests & Build Frontend
├── docker-compose.yml                # Cụm hạ tầng phục vụ phát triển Local (Postgres, Redis, Kafka, ES)
└── ALL IN ONE/                       # Tài liệu thiết kế ERD, lược đồ quan hệ và thuyết trình
```

---

## 🚀 Hướng dẫn Cài đặt & Vận hành Môi trường Cục bộ (Local)

### Yêu cầu Tiên quyết
- Docker Engine & Docker Compose
- Python 3.11 hoặc 3.12
- Node.js phiên bản 20 trở lên & npm
- Git

---

### Bước 1: Sao chép Mã nguồn & Bật Hạ tầng Dịch vụ Docker
```powershell
git clone https://github.com/lequochuy12012k4/HTY-Company.git
cd HTY-Company

# Khởi động PostgreSQL, Redis, Kafka, Kafka UI, Elasticsearch trên Docker
docker compose up -d
```
> Kiểm tra bảng điều khiển Kafka UI tại `http://localhost:8080` và Elasticsearch tại `http://localhost:9200`.

---

### Bước 2: Thiết lập & Khởi chạy Backend Django

1. Mở cửa sổ Terminal tại thư mục `backend/`:
```powershell
cd backend
python -m venv .venv

# Trên Windows PowerShell:
.venv\Scripts\Activate.ps1
# Trên Linux/macOS:
# source .venv/bin/activate

pip install -r requirements.txt
```

2. Tạo tập tin cấu hình biến môi trường `backend/.env`:
```env
DEBUG=True
SECRET_KEY=django-insecure-local-development-secret-key-hty-company-2026
ALLOWED_HOSTS=localhost,127.0.0.1
CORS_ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173

DB_NAME=hty_company
DB_USER=hty_admin
DB_PASSWORD=hty_password_123
DB_HOST=localhost
DB_PORT=5432

REDIS_URL=redis://localhost:6379/0
KAFKA_BOOTSTRAP_SERVERS=localhost:9092
SEARCH_BACKEND=elasticsearch
ELASTICSEARCH_URL=http://localhost:9200

ACCESS_TOKEN_LIFETIME=15
REFRESH_TOKEN_LIFETIME=7
JWT_ISSUER=hty-company-api
TURNSTILE_SECRET_KEY=
```

3. Khởi tạo cơ sở dữ liệu và tài khoản Quản trị cấp cao:
```powershell
python manage.py migrate
python manage.py createsuperuser
```

4. Chạy đồng bộ các tiến trình Backend (mở 3 cửa sổ Terminal riêng biệt):
```powershell
# Terminal 1: REST API Web Server
python manage.py runserver

# Terminal 2: Worker lắng nghe Kafka đồng bộ dữ liệu tìm kiếm
python manage.py run_document_consumer

# Terminal 3: Worker lắng nghe Kafka xử lý Thông báo & Thư điện tử
python manage.py run_notification_consumer
```
> Tài liệu Swagger UI khả dụng tại: `http://localhost:8000/api/v1/docs`

---

### Bước 3: Thiết lập & Khởi chạy Frontend React

1. Mở cửa sổ Terminal tại thư mục `frontend/`:
```powershell
cd frontend
npm install
```

2. Tạo tập tin biến môi trường `frontend/.env`:
```env
VITE_API_URL=/api/v1
VITE_TURNSTILE_SITE_KEY=
```

3. Khởi chạy máy chủ phát triển Vite:
```powershell
npm run dev
```
> Truy cập ứng dụng tại: `http://localhost:5173`

---

## 🧪 Kiểm thử Tự động (Automated Testing & CI/CD)

Dự án cung cấp sẵn bộ kiểm thử tích hợp tự động toàn diện được cô lập bằng `FakeRedis` và hệ thống tập tin media giả lập trong bộ nhớ:
- Kiểm thử luồng Đăng ký, Đăng nhập, Xoay vòng Refresh Token, Thu hồi Blacklist.
- Kiểm thử Phân quyền 3 vai trò (RBAC) giữa Quản trị viên, Trưởng phòng và Nhân viên.
- Kiểm thử bảo mật tập tin (chặn đuôi giả mạo qua Magic Bytes).
- Kiểm thử tính lũy đẳng (`Idempotency-Key`) chống trùng lặp dữ liệu và tập tin tải lên.
- Kiểm thử Khóa lạc quan (`Optimistic Locking`) ngăn chặn xung đột ghi đồng thời (mã lỗi `409 Conflict`).
- Kiểm thử liên kết chia sẻ công khai có mật khẩu và giới hạn tải tối đa.

Chạy kiểm thử cục bộ:
```powershell
cd backend
python manage.py test --keepdb
```

Hệ thống tích hợp sẵn luồng **GitHub Actions CI** (`.github/workflows/ci.yml`) tự động kích hoạt kiểm thử trên môi trường PostgreSQL sạch và kiểm tra khả năng biên dịch TypeScript của Frontend mỗi khi có thay đổi đẩy lên nhánh `main` hoặc `master`.

---

## ☁️ Quy trình Triển khai Hạ tầng Đám mây (Cloud Deployment 24/7)

Hệ thống sẵn sàng vận hành liên tục trên hạ tầng đám mây không mất phí bản quyền:
1. **Aiven (`aiven.io`):** Đăng ký dịch vụ miễn phí cho PostgreSQL, Valkey (Redis), Apache Kafka (kết nối SASL_SSL) và OpenSearch.
2. **Supabase (`supabase.com`):** Tạo Bucket `hty-media` chuẩn S3, cấp quyền Access Key để lưu trữ tập tin tài liệu an toàn.
3. **Render (`render.com`):** Kết nối Git và triển khai Web Service chạy từ `backend/Dockerfile` cùng `backend/start.sh` (tự động gom tiến trình Gunicorn và các Consumer vào một instance).
4. **Cloudflare Workers (`dash.cloudflare.com`):** Triển khai Frontend với lệnh `npx wrangler deploy` kết hợp file `worker/index.js` làm Reverse Proxy định tuyến an toàn toàn bộ lưu lượng `/api/v1/*` về máy chủ Render Backend.

---


## 🤝 Lời Cảm ơn & Đóng góp

Chân thành cảm ơn bạn đã quan tâm và theo dõi dự án **HTY Company**! Mọi phản hồi, câu hỏi kỹ thuật hoặc đóng góp cải tiến tính năng xin vui lòng gửi về thông qua phần Issues trên repository hoặc qua thông tin liên hệ ở đầu trang.