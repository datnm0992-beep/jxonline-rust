---
status: open
type: task
priority: 3
parent: 0uix
deps: []
owner: datnm0992-beep
github: 45
---

# [Lua] ShowLadder mở cửa sổ xếp hạng

## Bối cảnh

Danh vọng (`AddRepute`, `GetRepute`) và bảng xếp hạng đã có: lệnh `ladder` trên server (`bins/gameserver/src/listen.rs:5544`) và cửa sổ `bins/client/src/rank_ui.rs`. Còn thiếu hàm Lua `ShowLadder`. 13 file script gọi hàm này.

## Việc cần làm

- Đọc hàm gốc `LuaShowLadder` `0x081236e0` để biết tham số.
- Thêm `ShowLadder` vào bảng hàm trong `bins/gameserver/src/lua_vm.rs`. Hàm mở cửa sổ xếp hạng ở đúng các bảng mà script chọn, dùng lại dữ liệu của lệnh `ladder`.

## Hoàn thành khi

- [ ] Một script gốc gọi `ShowLadder` mở đúng bảng trong game.
- [ ] Có test cho tham số của hàm, `cargo test -p gameserver` đạt.
- [ ] `RE.md` có các hàm gốc vừa dùng, nếu chưa có.

## Ngoài phạm vi

Thêm loại bảng xếp hạng mới.

## Đặc tả của dự án và kiểm thử

`ShowLadder(id)` nhận ID từ 1 đến 25 theo giao thức `ladder` của dự án. Hàm trả 1 khi ghi nhận yêu cầu mở bảng và trả 0 với tham số không hợp lệ. Client chọn bảng theo ID và dùng lại đường truy vấn hiện có.

Test Lua dùng script giả lập và chạy độc lập với dữ liệu game. Giữ task mở cho đến khi thử trong game và chạy đạt bộ test server đầy đủ. Đặc tả này không xác nhận tương thích với script gốc.
