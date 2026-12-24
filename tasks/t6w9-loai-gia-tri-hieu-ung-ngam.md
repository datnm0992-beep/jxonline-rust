---
status: open
type: task
priority: 2
parent: i4jf
deps: []
owner:
---

# [Server] Xử lý độc, choáng và hệ theo dữ liệu

## Bối cảnh

Độc ngoại công còn cộng một phần theo số nhịp vào sát thương tức thời. `element_effect` vẫn suy hệ theo ID. Cần kiểm tra lại đường choáng vì mã hiện đã đọc `stun_p`.

## Việc cần làm

Phân biệt sát thương trực tiếp và độc theo nhịp trong kết quả đòn. Rà các đường đánh trực tiếp, đạn và PK để lập danh sách giá trị dự phòng còn dùng. Thay bảng hệ theo ID bằng dữ liệu thuộc tính khi đã xác định cách xử lý dữ liệu thiếu. Mỗi giá trị bị bỏ cần có ca tái hiện cụ thể.

Đối chiếu đặc tả trước khi đổi hành vi. Dùng dữ liệu giả lập cho test.

## Hoàn thành khi

- [ ] Test đòn độc với số nhịp cố định, kỹ năng thiếu hệ hoặc thiếu thuộc tính hiệu ứng, và đòn không có `stun_p`. Kiểm tra riêng choáng từ trang bị khi đánh giá kết quả.

## Ngoài phạm vi

Thời gian làm chậm, công thức cộng hưởng và thuộc tính nội công từ trang bị.
