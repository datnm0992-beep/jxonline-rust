---
status: done
type: task
priority: 2
parent: zgnt
deps: []
owner: hvhai
---

# [Công cụ] `tools/art/art` chạy được trên Linux

## Bối cảnh

Trên Linux, `art todo` báo thiếu `settings/Missles.txt` vì file trên đĩa là `settings/missles.txt`. Game không phân biệt chữ hoa và chữ thường, và macOS cũng vậy, nên lỗi chỉ lộ ra trên Linux.

## Việc cần làm

- Mở bảng dữ liệu và `MapList.ini` qua `real()`, là hàm tìm file không phân biệt hoa thường đã có sẵn.
- `lib/backlog.py` tìm thư mục `Spr` không phân biệt hoa thường. Trước đó danh sách thiếu nhóm skill, hiệu ứng, NPC và vật phẩm.
- `new-file` phát hiện hình đã có dù đường dẫn khác hoa thường.
- Thông báo thiếu Blender chỉ cách cài cho cả hệ điều hành khác.

## Hoàn thành khi

- [x] `art todo` liệt kê đủ năm nhóm trên Linux.
- [x] `art find 357` và `art new-file` chạy được trên Linux.
- [x] `art map 53000,50400 100` vẽ được khu trung tâm Chu Tiên Trấn trên Linux.

## Ngoài phạm vi

Hình mới.
