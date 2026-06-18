# MiniMart POS System (CNPM - Nhóm 1)

Đây là hệ thống quản lý bán hàng (POS) dành cho siêu thị mini, bao gồm Frontend (React/Vite) và Backend (Python Flask + SQL Server).

## 1. Yêu cầu hệ thống
- **Node.js** (Phiên bản 18+ để chạy Frontend)
- **Python** (Phiên bản 3.9+ để chạy Backend)
- **SQL Server** (Hoặc SQL Server LocalDB)

## 2. Hướng dẫn cài đặt & Triển khai

### 2.1. Cấu hình Backend (Python Flask)
1. Mở terminal, di chuyển vào thư mục `backend`:
   ```bash
   cd backend
   ```
2. Cài đặt các thư viện Python cần thiết:
   ```bash
   pip install -r requirements.txt
   ```
3. Cấu hình cơ sở dữ liệu trong file `.env`:
   - Mở file `.env` và kiểm tra cấu hình kết nối SQL Server (ví dụ: `DB_SERVER=(localdb)\MSSQLLocalDB`).
   - Kiểm tra các thông tin tích hợp PayOS nếu cần test chức năng thanh toán.
4. Khởi tạo cơ sở dữ liệu (tạo bảng & seed dữ liệu mẫu):
   ```bash
   python recreate_db.py
   python seed_products.py
   ```
5. Chạy server backend:
   ```bash
   python app.py
   ```
   *Backend sẽ chạy ở địa chỉ: `http://localhost:5000`*

### 2.2. Cấu hình Frontend (React / Vite)
1. Mở một terminal khác, di chuyển vào thư mục `frontend`:
   ```bash
   cd frontend
   ```
2. Cài đặt các gói npm:
   ```bash
   npm install
   ```
3. Khởi chạy Frontend:
   ```bash
   npm run dev
   ```
   *Frontend sẽ chạy ở địa chỉ: `http://localhost:5173`*

## 3. Chức năng chính
- Bán hàng, tính tiền, áp dụng khuyến mãi/giảm giá điểm.
- Thanh toán đa kênh: Tiền mặt, chuyển khoản QR, PayOS (Thẻ Visa/ATM).
- Quản lý sản phẩm, nhân sự, khách hàng, nhà cung cấp, khuyến mãi.
- Dashboard thống kê doanh thu và báo cáo.
