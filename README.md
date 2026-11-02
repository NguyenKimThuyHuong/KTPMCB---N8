# KTPMCB---N8
kiểm thử phần mềm cơ bản - 2611COMP130701 - HK1 - 2026-2027 - nhóm 8 - thứ 4 ca 3
# KẾ HOẠCH KIỂM THỬ NHÁP (TEST PLAN DRAFT)
**Dự án:** Trợ lý AI sinh câu hỏi trắc nghiệm tự động  
**Môn học:** Kiểm thử phần mềm cơ bản (COMP1307)  
**Nhóm:** 08 - Lớp COMP1307  

---

## 1. Giới thiệu & Mục tiêu
- **Mục tiêu:** Xây dựng kế hoạch kiểm thử toàn diện cho hệ thống Trợ lý AI sinh câu hỏi trắc nghiệm từ tài liệu.
- **Phạm vi kiểm thử (In-Scope):**
  - Chức năng tải file tài liệu (PDF/TXT/Docx) và phân đoạn dữ liệu.
  - Chức năng cấu hình (số lượng, độ khó, dạng câu hỏi).
  - Chức năng gọi API Gemini và nhận kết quả sinh câu hỏi.
  - Chức năng xuất dữ liệu câu hỏi ra file JSON/Excel.
- **Ngoài phạm vi (Out-of-Scope):** Kiểm thử hiệu năng hệ thống chịu tải > 10.000 user cùng lúc.

---

## 2. Chiến lược & Kỹ thuật kiểm thử
- **Kiểm thử hộp đen (Black-box Testing):**
  - Phân lớp tương đương (EP) & Phân tích giá trị biên (BVA) cho độ dài tài liệu và số lượng câu hỏi.
  - Bảng quyết định (Decision Table) cho các trạng thái phản hồi API và hợp lệ của file.
- **Kiểm thử hộp trắng (White-box Testing):**
  - Kiểm thử đơn vị (Unit Test) cho hàm `validate_input_file()` và `parse_ai_response_to_json()`.
  - Phân tích đồ thị dòng kiểm soát (CFG) và đo độ bao phủ nhánh ($\ge 80\%$).
- **Kiểm thử hệ thống AI (Hướng C):**
  - Kiểm thử thuộc tính (Property-based), kiểm thử ảo giác (Hallucination) với bộ câu hỏi chuẩn.
  - Kiểm thử Prompt Injection và tính ổn định giữa các lần chạy.

---

## 3. Công cụ & Môi trường
- **Công cụ kiểm thử đơn vị:** `pytest` (Python)
- **Công cụ API/UI:** Postman / Playwright
- **Tự động hóa CI/CD:** GitHub Actions
- **Quản lý lỗi & tiến độ:** GitHub Issues

---

## 4. Tiêu chí đầu vào & Đầu ra (Entry/Exit Criteria)
- **Tiêu chí đầu vào (Entry Criteria):** Mã nguồn module chính đã đẩy lên GitHub, đặc tả yêu cầu đã được duyệt.
- **Tiêu chí đầu ra (Exit Criteria):** 100% ca kiểm thử được thực thi, $\ge 90\%$ Pass, không còn lỗi mức Severe/Critical.
