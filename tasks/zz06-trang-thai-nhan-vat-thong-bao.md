---
status: open
type: epic
priority: 2
parent: 0uix
deps: []
owner:
github: 67
---

# [Epic] Biến task tạm, GetName, lịch sử môn phái, điểm hồi sinh và thông báo toàn server

## Bối cảnh

Trạng thái nhân vật, môn phái và thông báo toàn server chạy đúng như script gốc cần.

## Kế hoạch

| Task | Phạm vi | Phụ thuộc |
|---|---|---|
| [n4gz](n4gz-ten-nhan-vat-lua.md) | Trả tên nhân vật cho GetName | — |
| [gt2v](gt2v-tin-toan-may-chu.md) | Phát thông báo đến đúng người chơi | — |
| [b7wn](b7wn-thong-bao-boss.md) | Báo boss xuất hiện và bị hạ đúng một lần | gt2v |
| [cr8p](cr8p-phe-va-lich-su-mon-phai.md) | Đổi phe và lưu môn phái gần nhất | — |
| [j6vf](j6vf-task-tam-theo-phien.md) | Giới hạn biến task tạm trong phiên chơi | — |
| [w3qm](w3qm-diem-hoi-sinh-tam.md) | Tách điểm đăng nhập và điểm hồi sinh khi chết | — |

Năm task độc lập có thể bắt đầu ngay. Khi sửa lưu trữ, kiểm tra cả role cũ thiếu trường và dữ liệu ghi lại sau thay đổi. Sau khi hoàn tất các task con, chạy lại các test Lua và lưu nạp cùng nhau trước khi đóng epic.

## Đối chiếu trên main tại `2168e71`

- `lua_vm/api/misc.rs` trả “Thiếu hiệp” và suy lịch sử từ phái hiện tại. Bản gốc trả tên hoặc `nil` và lưu riêng môn phái gần nhất.
- `lua_vm/api/player.rs` chỉ gán phái. Cả hai bản `AddFaction` gọi `GetGurFactionCamp`, `SetCamp` và `SendFactionData`. Khi rời phái, phe chuyển thành 4.
- `lua_vm/mod.rs` gắn ba hàm thông báo vào `cb_msg2player`. Hai hàm tin toàn cục gọi `BroadcastGlobal`, còn `Msg2SubWorld` đi qua `SendSystemInfo`. Cần xác nhận phạm vi của đường gửi này và nguồn tin boss trong các task tương ứng.
- `listen/mod.rs` lưu và nạp cả biến tạm. Bản gốc đọc ghi biến tạm trong mảng riêng, còn `KPlayerTask::Save` duyệt cây giá trị lưu.
- Rust dùng chung `rev_pos`. Bảng Lua có `SetTempRevPos` tại `0x08123ce0`. Bản gốc tách điểm đăng nhập và điểm chết.

Các địa chỉ và ca kiểm thử nằm trong từng task. Kế hoạch dựa trên mã máy của `jx_linux_y`, bảng hàm Lua và bản dịch ngược `KPlayer_save.c`. Khi triển khai, kiểm tra lại bằng REA MCP và Ghidra trước khi sửa hành vi.

## Hoàn thành khi

- [ ] Mỗi hàm Lua trong các task con có tác dụng của bản gốc, có test.
- [ ] Role cũ vẫn nạp được.
- [ ] Mọi task con đã `done`.

## Ngoài phạm vi

- Khung hiển thị tin chạy, thuộc epic `e1y6`.
- Cờ tuyển thành viên tổ đội, thuộc epic `kx6x`.
