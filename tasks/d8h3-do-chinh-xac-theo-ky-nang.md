---
status: open
type: task
priority: 2
parent: i4jf
deps: []
owner:
---

# [Server] Truyền độ chính xác của kỹ năng tới đòn đánh

## Bối cảnh

Đường đánh quái và PK đã dùng cờ `IsUseAR`. Dữ liệu độ chính xác theo cấp của kỹ năng cần đi cùng kết quả đánh, kể cả khi đạn đến sau.

## Việc cần làm

Đọc `attackrating_p` trong kết quả Lua theo cấp. Ghép với độ chính xác người đánh tại thời điểm tung chiêu và truyền cùng dữ liệu đòn đánh đến nơi kiểm tra trúng. Dùng cùng đường tính cho đòn trực tiếp, đạn và PK. Chốt quy tắc làm tròn và giới hạn trước khi triển khai.

Đối chiếu đặc tả trước khi đổi hành vi. Dùng dữ liệu giả lập cho test.

## Hoàn thành khi

- [ ] Test với cùng đòn và seed cố định, đổi thuộc tính độ chính xác. Kiểm tra `IsUseAR` tắt và đạn đã tung khi người đánh đổi trang bị.

## Ngoài phạm vi

Thời gian làm chậm, công thức cộng hưởng và thuộc tính nội công từ trang bị.
