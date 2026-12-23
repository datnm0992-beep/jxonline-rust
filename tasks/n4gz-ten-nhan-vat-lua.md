---
status: open
type: task
priority: 2
parent: zz06
deps: []
owner:
---

# [Lua] Trả tên nhân vật cho GetName

## Bối cảnh

`lua_vm/api/misc.rs` trả cố định “Thiếu hiệp”.

## Việc cần làm

`LuaGetPlayerName` (0x08124d50) lấy chỉ số người chơi, đẩy tên của người đó hoặc `nil` khi không tìm thấy. Truyền tên từ nhân vật đang chạy script vào ngữ cảnh Lua ở mọi nơi tạo ngữ cảnh. Kiểm tra cả trường hợp tái sử dụng VM.

Trước khi sửa, đối chiếu các nhánh liên quan trong `jx_linux_y` bằng REA MCP và Ghidra 12.2. Ghi kết quả mới vào `RE.md`.

## Hoàn thành khi

- [ ] Chạy cùng đoạn Lua lần lượt cho hai nhân vật, trong đó có tên tiếng Việt. Mỗi lần nhận đúng một giá trị, đúng tên.
- [ ] Không có người chơi thì nhận `nil`, không lộ tên từ lần gọi trước.

## Ngoài phạm vi

Đổi tên nhân vật và tên NPC.
