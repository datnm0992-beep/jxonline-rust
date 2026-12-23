---
status: open
type: task
priority: 2
parent: zz06
deps: []
owner:
---

# [Nhân vật] Tách điểm đăng nhập và điểm hồi sinh khi chết

## Bối cảnh

`lua_vm/api/world.rs` và `listen/commands.rs` dùng chung `rev_pos`. VM chưa đăng ký `SetTempRevPos`.

## Việc cần làm

`SetRevPos` (0x0812b660) gọi `KPlayer::SetRevivalPos` (0x080c48c0), cập nhật cả hai điểm khi tra cứu thành công. Khi nạp role, điểm chết được khởi tạo từ điểm đăng nhập. Giữ định dạng `rev_pos` cũ, thêm điểm chết trong phiên. `SetTempRevPos` (0x08123ce0) chỉ đổi điểm chết. Một đối số tra ID trên bản đồ hiện tại, từ ba đối số đọc bản đồ và tọa độ, 0 hoặc 2 đối số không đổi. Đối chiếu nhánh tra cứu lỗi (map 57, tọa độ 0xc720 và 0x18f40) và đơn vị trước khi chuyển đổi. Rà soát lệnh hồi sinh, đăng nhập và API đọc vị trí.

Trước khi sửa, đối chiếu các nhánh liên quan trong `jx_linux_y` bằng REA MCP và Ghidra 12.2. Ghi kết quả mới vào `RE.md`.

## Hoàn thành khi

- [ ] Test gọi Lua với 0, 1, 2, 3 đối số và ID sai. Đặt điểm thường A rồi điểm tạm B, chết về B, đăng nhập lại dùng A.
- [ ] Đặt lại điểm thường hợp lệ cập nhật cả hai. Kiểm tra ID thường sai và nạp role cũ chỉ có `rev_pos`.

## Ngoài phạm vi

Thay đổi dữ liệu bản đồ hoặc luật phạt chết.
