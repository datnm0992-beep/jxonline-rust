---
status: open
type: task
priority: 2
parent: zz06
deps: []
owner:
---

# [Môn phái] Đổi phe và lưu môn phái gần nhất

## Bối cảnh

`lua_vm/api/player.rs` chỉ gán tên phái. Getter trong `api/misc.rs` đọc phái hiện tại, setter ở `lua_vm/mod.rs` trỏ đến `cb_noop_zero`.

## Việc cần làm

`SetFaction` (0x0812a860) gọi `LeaveCurFaction` (0x080c3050, đặt phe 4) hoặc `AddFaction` bản chuỗi (0x080c3130). Đối chiếu cả bản số 0x080c30b0 và điều kiện thất bại. Đồng bộ phe đến client. `GetLastFactionNumber` (0x08121ff0) và `SetLastFactionNumber` (0x08121f70) đọc ghi cùng trường riêng tại +0x25ce8. `SavePlayerBaseInfo` (0x080d7b60) lưu `nLastSect`. Thêm trường tương thích dữ liệu cũ vào `jx-role`, nối cả hai chiều trong `listen/mod.rs`. Khi thiếu trường, xác minh cách khởi tạo cho nhân vật chưa có lịch sử.

Trước khi sửa, đối chiếu các nhánh liên quan trong `jx_linux_y` bằng REA MCP và Ghidra 12.2. Ghi kết quả mới vào `RE.md`.

## Hoàn thành khi

- [ ] Test Lua nhập, rời, nhập lại và nhập thất bại. Kiểm tra phe, phái hiện tại, lịch sử và kết quả trả về từng bước.
- [ ] Setter thay lịch sử độc lập. Lưu rồi nạp lại sau xuất sư vẫn đọc đúng lịch sử. Nạp được role cũ thiếu trường mới.

## Ngoài phạm vi

Nhiệm vụ riêng Nga My (`8qvh`) và cờ tuyển đội.
