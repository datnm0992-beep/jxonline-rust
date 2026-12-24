---
status: open
type: task
priority: 2
parent: i4jf
deps: []
owner:
---

# [Server] Tách thuộc tính tăng sát thương sét

## Bối cảnh

`EquipBonuses` đã có giá trị tăng sét. Cần kiểm tra đường thực sự dùng giá trị này và bổ sung dữ liệu theo cấp từ Lua.

## Việc cần làm

Tách dữ liệu sét khỏi các hệ khác trong kết quả tính đòn. Liệt kê nguồn tăng sét từ kỹ năng và trang bị, xác định cách ghép và thời điểm áp kháng trước khi sửa. Dùng kết quả chung cho đánh quái và PK.

Đối chiếu đặc tả trước khi đổi hành vi. Dùng dữ liệu giả lập cho test.

## Hoàn thành khi

- [ ] Test một kỹ năng có và không có dòng tăng sét, cùng một món giả lập. Kiểm tra các hệ khác giữ kết quả hiện có.

## Ngoài phạm vi

Thời gian làm chậm, công thức cộng hưởng và thuộc tính nội công từ trang bị.
