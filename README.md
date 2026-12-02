<table>
  <tr>
    <td width="100" valign="middle">
      <img src="frontend/public/icon.png" alt="Logo ứng dụng" width="100">
    </td>
    <td valign="middle">
      <h1>HTY Company — Hệ thống Quản lý Tài liệu Nội bộ</h1>
    </td>
  </tr>
</table>

## Link Website & Liên hệ

* **Website (Cloudflare Workers):** <a href="https://hty-company.quochuy120124.workers.dev" target="_blank">https://hty-company.quochuy120124.workers.dev</a>
* **API Docs (Swagger UI):** `https://hty-company.quochuy120124.workers.dev/api/docs` *(hoặc `http://localhost:8000/api/docs` ở Local)*

> Do hệ thống Cloud miễn phí có thể tự ngủ khi không có người truy cập trong thời gian dài, nếu cần hỗ trợ mở lại nhanh hoặc demo trực tiếp, bạn có thể liên hệ tôi qua:

<table>
  <tr>
    <td style="vertical-align: middle;">
      <a href="https://www.facebook.com/lequochuy12012k4" target="_blank">
        <img src="https://img.shields.io/badge/Facebook-1877F2?style=for-the-badge&logo=facebook&logoColor=white" alt="Facebook">
      </a>
    </td>
    <td style="vertical-align: middle; padding-left: 10px;"><strong style="font-size: 1.3em;">Lê Quốc Huy</strong></td>
  </tr>
  <tr>
    <td style="vertical-align: middle;">
      <a href="mailto:lequochuy12012k4@gmail.com">
        <img src="https://img.shields.io/badge/Gmail-D14836?style=for-the-badge&logo=gmail&logoColor=white" alt="Gmail">
      </a>
    </td>
    <td style="vertical-align: middle; padding-left: 10px;"><strong style="font-size: 1.3em;">lequochuy12012k4@gmail.com</strong></td>
  </tr>
</table>

---

## Giới thiệu

**HTY Company** là ứng dụng web quản lý, chia sẻ và tìm kiếm tài liệu nội bộ cho doanh nghiệp, được tái cấu trúc hoàn toàn theo kiến trúc tách biệt **Frontend (SPA)** và **Backend (RESTful API chuẩn MVC + Event-Driven)**:

- **Frontend:** React + TypeScript + Vite + Tailwind CSS v4 (hỗ trợ giao diện Sáng / Tối / Theo thiết bị, proxy `/api/*` qua Cloudflare Workers).
- **Backend:** Django 5.2 + Django REST Framework tổ chức theo mô hình **MVC + Service Layer**, khóa chính **UUID**, tài liệu hóa bằng **Swagger / OpenAPI 3 (`drf-spectacular`)**.
- **Hạ tầng dữ liệu:** PostgreSQL (dữ liệu chính), Redis / Valkey (Token, Rate Limit & Search History), Apache Kafka (xử lý bất đồng bộ), Elasticsearch / OpenSearch (tìm kiếm toàn văn), Supabase Storage S3 (lưu trữ file bền vững).

---

## Công nghệ sử dụng

**Frontend:**
![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS_v4-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)

**Backend:**
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django_5.2-092E20?style=for-the-badge&logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/DRF-ff1709?style=for-the-badge&logo=django&logoColor=white)
![Swagger](https://img.shields.io/badge/Swagger_OpenAPI_3-85EA2D?style=for-the-badge&logo=swagger&logoColor=black)

**Database, Search & Message Queue:**
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)
![Redis](https://img.shields.io/badge/Redis_/_Valkey-DC382D?style=for-the-badge&logo=redis&logoColor=white)
![Apache Kafka](https://img.shields.io/badge/Apache_Kafka-231F20?style=for-the-badge&logo=apachekafka&logoColor=white)
![Elasticsearch](https://img.shields.io/badge/Elasticsearch_/_OpenSearch-005571?style=for-the-badge&logo=elasticsearch&logoColor=white)

**Storage & Deploy:**
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Supabase](https://img.shields.io/badge/Supabase_S3-3ECF8E?style=for-the-badge&logo=supabase&logoColor=white)
![Render](https://img.shields.io/badge/Render-46E3B7?style=for-the-badge&logo=render&logoColor=black)
![Cloudflare Workers](https://img.shields.io/badge/Cloudflare_Workers-F38020?style=for-the-badge&logo=cloudflare&logoColor=white)

---

## Tính năng chính

### 1. Xác thực & Bảo mật nâng cao
- **Không lưu Token vào `localStorage`:** `accessToken` chỉ lưu trên **bộ nhớ RAM** (`tokenStore.ts`), `refreshToken` lưu trong **First-party `HttpOnly`, `SameSite=Lax` Cookie** (thông qua Cloudflare Worker `/api/*` proxy cùng domain), chống đánh cắp token qua XSS và không bị trình duyệt Ẩn danh/Safari chặn cookie.
- **JWT + Redis:** Access Token chứa `role`, `username`, `department`, `iss`; Refresh Token xoay vòng (Rotation) và lưu **mã băm SHA-256** trên Redis; hỗ trợ Blacklist Access Token khi đăng xuất.
- **Chống spam (Rate Limiting):** Giới hạn request theo UUID (khi đã đăng nhập) hoặc IP bằng key Redis (`hty_company:ratelimit:*`), trả về thông báo tiếng Việt kèm bộ **đếm ngược thời gian chờ** trên giao diện Đăng nhập / Đăng ký.
- **Mật khẩu & File an toàn:** Bắt buộc mật khẩu 8–16 ký tự (hoa, thường, số, ký hiệu, không trùng username); kiểm tra **Magic Bytes** thực tế khi upload (`.pdf`, `.docx`, `.xlsx`, `.txt`, `.md`, `.csv`); tự chuẩn hóa tên file tiếng Việt không dấu trước khi lưu Supabase S3; tải file qua API có xác thực token.

### 2. Quản lý Nhân sự & Phòng/Ban (RBAC 3 vai trò)
- **Đăng ký thông minh:** Chọn **Phòng** trước rồi mới hiển thị danh sách **Ban** tương ứng trực thuộc phòng đó.
- **Admin:** Toàn quyền CRUD người dùng, tạo/xóa **Phòng & Ban**, xem thống kê Analytics và Nhật ký Audit Log.
- **Trưởng phòng (`MANAGER`):** Xem & chỉnh sửa nhân viên (`STAFF`) thuộc phòng mình, thêm/xóa **Ban** trong phòng của mình.
- **Nhân viên (`STAFF`):** Xem/sửa hồ sơ cá nhân, quản lý tài liệu và chia sẻ nội bộ.

### 3. Quản lý Tài liệu, Phân loại, Tác giả & Xem trước
- Upload, chỉnh sửa, xóa, đánh dấu yêu thích tài liệu (đảm bảo toàn vẹn dữ liệu bằng `Django Transaction` + `Audit Log`).
- **Nested Categories & Tags:** Danh mục cây cha-con phân cấp và gắn nhiều thẻ (`Tags`).
- **Quản lý Tác giả:** CRUD tác giả, tìm kiếm qua Elasticsearch và hỗ trợ **phân trang**.
- **Xem trước trực tiếp trên trình duyệt:** Hỗ trợ **PDF**, **DOCX** (`docx-preview`), **XLSX** (`SheetJS`), **TXT/MD/CSV**.
- **Thao tác hàng loạt (Bulk Operations):** Xóa, di chuyển danh mục, gắn tag, chia sẻ hàng loạt, tải nhiều file thành **ZIP** và xuất metadata ra **Excel (`.xlsx`) / CSV**.

### 4. Tìm kiếm thông minh (Kafka + Elasticsearch / OpenSearch)
- Mọi thay đổi ở Tài liệu, Tác giả, Danh mục, Thẻ, Quyền chia sẻ được bắn qua **Kafka** để Worker cập nhật bất đồng bộ sang **Elasticsearch / OpenSearch** (tự trích xuất văn bản bên trong PDF/DOCX).
- Hỗ trợ 3 chế độ tìm kiếm: **Smart (Fuzzy + Prefix)**, **Exact Phrase (`"..."`)**, **Wildcard (`*`)**, kèm highlight an toàn (`DOMPurify`).
- Lọc nâng cao theo ngày tạo/cập nhật, dung lượng, định dạng, phòng ban, tác giả, danh mục (bao gồm danh mục con), tag; lưu lịch sử tìm kiếm trên **Redis** và **Saved Searches** trên PostgreSQL.

### 5. Chia sẻ, Cộng tác, Thông báo & Thống kê
- **Chia sẻ nội bộ:** Tách tab **Theo Phòng** và **Theo Người dùng (nhập Email)** với quyền `OWNER`, `EDITOR`, `VIEWER`.
- **Link chia sẻ công khai:** Có thời hạn hết hạn, tùy chọn mật khẩu bảo vệ, giới hạn lượt tải (`select_for_update`), nút **Copy / Khóa / Mở khóa / Xóa**.
- **Bình luận:** Thảo luận và trả lời bình luận trên từng tài liệu.
- **Hệ thống Thông báo:** Tạo thông báo trong ứng dụng & gửi Email bất đồng bộ qua **Kafka Consumer**, hỗ trợ bật/tắt tùy chọn theo từng người dùng.
- **Admin Analytics & Audit Log:** Biểu đồ **Recharts**, đếm phiên đang online từ Redis, tra cứu nhật ký hệ thống chi tiết.
- **Giao diện linh hoạt:** Landing Page riêng khi chưa đăng nhập, chuyển đổi mượt mà **Sáng / Tối / Theo thiết bị** trên toàn hệ thống.

---

## Cấu trúc dự án

```text
HTY-Company/
├── backend/                          # Django REST API (MVC + Service Layer)
│   ├── config/                       # settings.py, urls.py (Swagger/ReDoc/Health), wsgi.py
│   ├── core/                         # throttling.py, pagination.py, validators.py, exceptions.py, utils.py
│   ├── apps/
│   │   ├── users/                    # Auth (HttpOnly Cookie + Redis), CRUD Users, Department & Division
│   │   ├── documents/                # Documents, Authors, Categories, Tags, Shares, Comments, ES/OS, Kafka
│   │   ├── audit/                    # AuditLog & Admin Analytics
│   │   └── notifications/            # In-app Notifications, Preferences & Email Kafka Consumer
│   ├── Dockerfile
│   ├── start.sh                      # Chạy migrate + 2 Kafka Consumers + Gunicorn
│   ├── manage.py
│   └── requirements.txt
├── frontend/                         # React + TypeScript + Vite + Tailwind CSS v4
│   ├── worker/
│   │   └── index.js                  # Cloudflare Worker proxy /api/* -> Render Backend
│   ├── src/
│   │   ├── api/                      # tokenStore (RAM), axiosClient (Cookie + Auto Refresh), API modules
│   │   ├── components/               # MainLayout, ProtectedRoute, ThemeSwitcher, Preview/Upload Modals
│   │   ├── context/                  # AuthContext, ThemeContext
│   │   ├── pages/                    # Landing, Login, Register, Documents, Detail, PublicShare, Users, Analytics, AuditLogs...
│   │   ├── types/                    # TypeScript interfaces
│   │   ├── App.tsx
│   │   └── index.css
│   ├── wrangler.jsonc                # Cấu hình Cloudflare Workers + Static Assets SPA
│   ├── package.json
│   └── vite.config.ts                # Proxy /api -> localhost:8000 khi dev local
├── docker-compose.yml                # Hạ tầng Local: PostgreSQL, Redis, Kafka + Kafka UI, Elasticsearch
└── ALL IN ONE/                       # Tài liệu thuyết trình, ERD, lược đồ quan hệ & phân tích chuẩn hóa
```

---

## Hướng dẫn Cài đặt và Chạy ứng dụng (Local)

### Yêu cầu hệ thống
- Docker & Docker Compose
- Python 3.11+
- Node.js 18+ & npm
- Git

### 1. Clone dự án & Khởi động hạ tầng Docker
```bash
git clone https://github.com/lequochuy12012k4/HTY-Company
cd HTY-Company
docker compose up -d
```
*(Kiểm tra Kafka UI tại `http://localhost:8080` và Elasticsearch tại `http://localhost:9200`).*

### 2. Cài đặt & Chạy Backend (`backend/`)
```bash
cd backend
python -m venv .venv

# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

Tạo file `backend/.env`:
```env
DEBUG=True
SECRET_KEY=django-insecure-change-this-in-production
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
JWT_ISSUER=hty-company-api
```

Chạy migration và tạo tài khoản Admin:
```bash
python manage.py migrate
python manage.py createsuperuser
```

Mở **3 cửa sổ Terminal** (đều đã kích hoạt `.venv` trong `backend/`) để chạy đồng bộ toàn hệ thống:
```bash
# Terminal 1: API Server (Swagger UI tại http://localhost:8000/api/docs)
python manage.py runserver

# Terminal 2: Worker đồng bộ Elasticsearch qua Kafka
python manage.py run_document_consumer

# Terminal 3: Worker xử lý Thông báo & Email qua Kafka
python manage.py run_notification_consumer
```

### 3. Cài đặt & Chạy Frontend (`frontend/`)
Mở Terminal mới tại thư mục gốc `HTY-Company`:
```bash
cd frontend
npm install
```

Tạo file `frontend/.env`:
```env
VITE_API_URL=/api
```
*(Nhờ `server.proxy` trong `vite.config.ts`, mọi gọi `/api` sẽ tự động chuyển về `http://localhost:8000/api` cùng origin để `HttpOnly Cookie` hoạt động chuẩn như trên Production).*

Chạy Frontend:
```bash
npm run dev
```
Truy cập ứng dụng tại **`http://localhost:5173`**.

---

## Triển khai Cloud Miễn phí (24/7)

Hệ thống được thiết kế chạy trên hạ tầng Cloud 0đ:
1. **Aiven (`aiven.io`):** PostgreSQL, Valkey (Redis), Apache Kafka (`SASL_SSL` + CA Cert) và OpenSearch (`SEARCH_BACKEND=opensearch`).
2. **Supabase Storage (`supabase.com`):** Lưu trữ file tài liệu bền vững qua giao thức S3 (`USE_S3=True`).
3. **Render (`render.com`):** Build từ `backend/Dockerfile` + `backend/start.sh` (chạy chung Gunicorn và 2 Kafka Consumers).
4. **Cloudflare Workers (`dash.cloudflare.com`):** Build `frontend/` (`npm run build` -> `dist`) và deploy qua `npx wrangler deploy` (`wrangler.jsonc` + `worker/index.js` proxy `/api/*` sang Render Backend).

---

## Cảm ơn

Cảm ơn bạn đã ghé thăm dự án! Nếu bạn có bất kỳ câu hỏi hoặc góp ý nào, xin vui lòng liên hệ với tôi qua thông tin ở đầu trang.