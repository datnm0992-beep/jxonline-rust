---
status: open
type: epic
priority: 3
parent:
deps: []
owner:
---

# [Art] Nâng cấp hình của game

## Bối cảnh

Nâng cấp dần hình của game: chi tiết hơn nhưng vẫn giữ "hồn" của hình gốc. Ai muốn dùng hình gốc thì không thấy gì thay đổi.

## Thiết kế chung

- Hình mới nằm trong `tools/art/res`, chỉ hiện khi chạy với `JX_NEW_RES=1`. Hình chưa làm thì dùng hình gốc.
- Không sửa `data/`. Không đổi sát thương, tốc độ, đường bay hay âm thanh.
- Danh sách việc còn lại lấy trực tiếp từ dữ liệu bằng `tools/art/art todo`, gồm skill, hiệu ứng, NPC, công trình và icon. Không tạo sẵn hàng trăm file task.
- Khi nhận một việc, `tools/art/art task <tên>` tạo task con của epic này.
- Nhân vật người chơi, nền đất và giao diện chưa có trong danh sách. Các lớp hình nhân vật phải khớp trong khoảng 8.300 file nên cần kế hoạch riêng.

## Hoàn thành khi

- [ ] `tools/art/art todo` không còn việc nào mà nhóm muốn làm.
