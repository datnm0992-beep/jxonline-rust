---
status: open
type: task
priority: 2
parent: zz06
deps: []
owner:
---

# [Lua] Phát thông báo đến đúng người chơi

## Bối cảnh

`lua_vm/mod.rs` gắn cả ba API vào `cb_msg2player`, chỉ gửi cho người gọi.

## Việc cần làm

`Msg2SubWorld` (0x0811bd10) gọi `KPlayerChat::SendSystemInfo` (0x081df070) với hai đối số đầu bằng 0. Theo tiếp hàm nhận để xác nhận phạm vi. `AddGlobalNews` (0x081325c0) và `AddGlobalCountNews` (0x081323e0) gọi `BroadcastGlobal` với loại tin khác nhau. Tách callback, chuyển sự kiện qua vòng xử lý máy chủ, giữ loại tin và tham số đếm. Xác minh đơn vị, giới hạn chuỗi và giá trị trả về trước khi ánh xạ sang giao thức Rust.

Trước khi sửa, đối chiếu các nhánh liên quan trong `jx_linux_y` bằng REA MCP và Ghidra 12.2. Ghi kết quả mới vào `RE.md`.

## Hoàn thành khi

- [ ] Test từng API với người gọi, người cùng bản đồ và người khác bản đồ. Đối chiếu tập người nhận với bản gốc, mỗi người nhận đúng một bản tin mỗi lần phát.
- [ ] Test tin thường và tin đếm với hai giá trị đếm khác nhau, kiểm tra nội dung, loại tin và tham số ở đầu nhận. Tin riêng vẫn chỉ đến người gọi.

## Ngoài phạm vi

Giao diện tin chạy (`e1y6`) và việc kích hoạt tin boss (`b7wn`).
