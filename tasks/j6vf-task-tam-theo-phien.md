---
status: open
type: task
priority: 2
parent: zz06
deps: []
owner:
---

# [Nhân vật] Giới hạn biến task tạm trong phiên chơi

## Bối cảnh

`listen/mod.rs` sao chép `task_temps` khi ghi và nạp role. `jx-role/src/schema.rs` có trường tương ứng.

## Việc cần làm

`SetTaskTemp` (0x08130320) và `GetTaskTemp` (0x081303f0) gọi `SetClearVal` (0x080e3a60) và `GetClearVal` (0x080e3a40). Đối chiếu `ClearTempVar` (0x080e3cf0) và `KPlayerTask::Save` (0x080e3da0). Giữ biến trong bộ nhớ phiên, bỏ qua trường cũ khi đọc và loại khỏi dữ liệu ghi. Kiểm tra cả đường đăng nhập dùng lại nhân vật trong bộ nhớ.

Trước khi sửa, đối chiếu các nhánh liên quan trong `jx_linux_y` bằng REA MCP và Ghidra 12.2. Ghi kết quả mới vào `RE.md`.

## Hoàn thành khi

- [ ] Kiểm tra biên ID 255 và 256. Test Lua ghi và đọc cùng ID ở task thường và tạm. Chuyển bản đồ và lưu giữa phiên vẫn giữ hai giá trị độc lập.
- [ ] Phiên mới chỉ còn task thường. Kiểm tra dữ liệu ghi không chứa `task_temps` và nạp được role cũ có biến tạm khác 0 mà không khôi phục chúng.

## Ngoài phạm vi

Thay đổi nội dung nhiệm vụ và bộ đếm thời gian.
