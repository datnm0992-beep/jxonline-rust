---
status: open
type: task
priority: 2
parent: sh4n
deps: [fyee]
owner: datnm0992-beep
---

# [Server] Đồ tím và lệnh nhận đồ tím trong thẻ quản trị

## Bối cảnh

Server Rust chưa có đồ tím. Bản gốc tạo đồ tím bằng `KItemGenerator::Gen_EnchasableEquipment` (`0x08073120`, `re/dump/src/KItemGenerator.c`) và đặt `nItemQuality = 2`.

Trong server Rust, `quality = 2` đang là Hoàng Kim (`bins/gameserver/src/item.rs`). Đồ tím cần một giá trị riêng, và mọi chỗ so sánh `quality >= 2` phải được kiểm tra lại. Phía client, `fyee` chọn giá trị `3` cho đồ tím.

## Việc cần làm

- Mỗi món tím có 6 ô dòng ma pháp (`nGeneratorLevel[0..5]`): `-1` là ô trống, `0` là không có ô, số dương là số dòng (tính từ 1) trong `magicattriblevel.txt`.
- Sinh giá trị từng dòng theo khoảng min-max của bảng, bằng seed của món đồ, như `KItem::SetAttrib_MA`.
- Không tạo ngựa tím. `detail = 11` không nhận dòng, theo hàm gốc.
- Lưu và đọc lại được 6 ô khi đăng xuất, cất rương, giao dịch.
- Gửi số ô trống và các dòng xuống client. Bảng gợi ý hiện từng ô, kể cả ô trống.
- Thẻ quản trị (`bins/gameserver/src/admin_card.rs`) thêm hai mục, chọn món giống "Trang bị xanh ngẫu nhiên":
  - "Trang bị tím ngẫu nhiên": 6 dòng khác nhau, hợp với loại trang bị, cấp dòng ngẫu nhiên.
  - "Trang bị tím 6 ô trống".
- `magicattriblevel.txt` lấy từ server 6.0 nếu client SHXT 2006 không có. Ghi nguồn vào `DATA.md`.

## Hoàn thành khi

- [x] Hai mục mới cho ra đúng món, có test cho dòng không trùng và hợp loại trang bị.
- [x] Đồ tím giữ nguyên các dòng và ô trống khi dựng lại nhân vật từ dữ liệu đã lưu.
- [ ] Đồ tím hiện viền tím và tên tím.

## Ngoài phạm vi

Quái rơi đồ tím. Thao tác khảm (`1r6q`).

## Đặc tả triển khai của dự án

- Dùng phẩm chất 3 và lưu sáu ô trong danh sách thuộc tính hiện có. Mã thuộc tính 0 đánh dấu ô trống. Các dòng đã điền có hiệu lực khi mặc món còn độ bền.
- Hai lựa chọn quản trị dùng nhóm trang bị cấp 10 như mục trang bị xanh. Mục ngẫu nhiên chọn sáu mã thuộc tính khác nhau từ bảng thuộc tính hiện có của dự án, lọc theo loại trang bị, hệ và cấp dòng. Nếu thiếu dòng hợp lệ, không cấp món. Mục ô trống chỉ cần mẫu trang bị.
- Dùng bảng giả lập để thử cả hai mục, kiểm tra dữ liệu túi và rương qua JSON và kiểm tra tooltip phía client. Giữ task mở vì chưa kiểm tra viền tím trong game và chưa đối chiếu bảng dữ liệu được nhắc trong đặc tả ban đầu.
