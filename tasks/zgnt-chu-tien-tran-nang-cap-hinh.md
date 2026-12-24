---
status: open
type: epic
priority: 3
parent: ygzd
deps: []
owner:
---

# [Epic] Nâng cấp hình khu thị trấn Chu Tiên Trấn

## Bối cảnh

Chu Tiên Trấn (朱仙镇, map 100) có khu thị trấn nằm trong khoảng `50600,49200` đến `56000,52200` (tọa độ màn hình, dạng dùng cho `art map`). Khu này dùng 143 file hình công trình, cây và đồ vật, hầu hết còn là hình gốc. 10 trong 38 NPC đứng trong trấn đã có hình mới vì dùng chung bộ hình với Ba Lăng Huyện.

## Thiết kế chung

- Hình mới chỉ hiện với `JX_NEW_RES=1`. Không sửa `data/`.
- Mỗi cụm là một task và một script mô hình trong `tools/art/res/map/`, dùng `tools/art/lib/build3d.py`. Không dùng pixel của hình gốc.
- Giữ đường viền, cách cắt thành từng file, số khung hình và tông màu trung bình của hình gốc. Giữ vẻ cũ kỹ: đá mòn, vữa bong, gỗ sẫm.
- Các file này dùng chung với map khác, nên không thêm thứ chỉ hợp với một chỗ. Số map dùng chung ghi ở từng task.
- Tường và phần lớn nhà cũng có ở Ba Lăng Huyện. Trước khi làm, kiểm tra PR và nhánh đang mở để không làm trùng.
- Xem tại chỗ bằng `tools/art/art map <x,y> 100`.

## Hoàn thành khi

- [ ] Mọi task con đã `done`.
- [ ] Người dùng đã xem cả khu thị trấn với `JX_NEW_RES=1` và đồng ý.

## Ngoài phạm vi

Vùng hoang dã quanh trấn, nền đất, mặt nước, thú và quái, đường đi và va chạm.
