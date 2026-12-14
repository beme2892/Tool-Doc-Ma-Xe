# Tool Đọc Mã Khung & Mã Máy Bằng AI (EasyOCR)

Phần mềm tự động nhận diện mã khung (Frame) và mã máy (Machine) từ ảnh chụp, xuất ra file Excel. Sử dụng công nghệ OCR siêu nhẹ của EasyOCR.

## Tính năng
- Giao diện đồ họa (GUI) thân thiện, không cần dùng dòng lệnh.
- Tự động bỏ qua khoảng trắng, ký tự đặc biệt (dấu gạch ngang, tia sét...).
- Nhập tiền tố linh hoạt: Phần mềm tự động ghép tiền tố + hậu tố đọc được.
- Xuất file Excel 2 cột: Số Khung và Số Máy.

## Hướng dẫn sử dụng cho người dùng cuối (Tải file EXE)
1. Tải file `DocMaXe.exe` từ mục **Releases**.
2. Mở phần mềm, chọn thư mục chứa ảnh.
3. Nhập tiền tố Mã Khung và Mã Máy.
4. Nhấn "BẮT ĐẦU ĐỌC ẢNH".
5. Mở file `KetQua_DocAnh.xlsx` trong thư mục ảnh.

## Hướng dẫn dành cho Developer (Build từ source)
1. Cài đặt Python 3.9+
2. Clone repo này.
3. Nhấp đúp vào file `build_exe.bat` để tự động cài thư viện và tạo file EXE.