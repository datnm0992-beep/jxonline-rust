---
status: open
type: task
priority: 2
parent: yveq
deps: []
owner: datnm0992-beep
---

# [Kỹ năng] Thiên Nhẫn: ngoại công Chiến Nhẫn (135, 141, 142, 361)

## Bối cảnh

Bốn kỹ năng ngoại công nhánh Chiến Nhẫn gồm:
- `135` Tàn Dương Như Huyết (`Child=54`, `Rad=270`, `EqtLimit=3`, `IsUseAR=0`)
- `141` Liệt Hỏa Tình Thiên (`Form=3`, `Child=56`, `Num=16`, `EqtLimit=3`, `IsUseAR=0`)
- `142` Thâu Thiên Hoán Nhật (`Child=69`, `EqtLimit=3`, `IsUseAR=1`, `Rad=60`)
- `361` Vân Long Kích (`Child=169`, `EqtLimit=3`, `IsUseAR=1`, `Rad=60`)

## Việc cần làm

- Kiểm tra `IsUseAR` (`142`, `361` phải tung chính xác; `135`, `141` không tung chính xác) và `EqtLimit=3` (cần mâu).
- Kiểm tra `141` tỏa vòng 16 viên (`MisslesForm=3`, `ChildSkillNum=16`) theo `KMissle`/`KSkills` trong `re/dump/jx_linux_y`.
- Kiểm tra sát thương, chí mạng, hút máu/mana (nếu có) và cộng dồn ở cấp 1, 10, 20.
- Ghi chú các hàm gốc đã đối chiếu vào `RE.md`.

## Hoàn thành khi

- [ ] `135`, `141`, `142`, `361` đúng `IsUseAR`, `EqtLimit`, hình dạng đạn và sát thương cấp 1/10/20.
- [ ] Có unit test, `cargo test -p gameserver` đạt.

## Ngoài phạm vi

Không sửa nhánh Ma Nhẫn (`138`, `145`, `148`, `362`).

## Đặc tả triển khai của dự án

- Lệnh `cast` kiểm tra vũ khí và trạng thái chiến đấu trước khi đặt đạn vòng gây sát thương. Đội hình và số viên dùng cấu hình đã giải theo cấp qua Lua.
- Bảng thử khai báo `EqtLimit` và `IsUseAR` cho 135, 141, 142 và 361. Dùng trị số giả lập để kiểm chứng các chỉ số sát thương, chí mạng, hút máu và hút mana ở cấp 1, 10 và 20.
- Hai test `zero_ne4` chạy với Lua 5.4.8 và bảng thử đi kèm. Không cần dữ liệu game.
- Giữ task mở. Chưa xác minh trị số bản gốc, chưa thử trong game và chưa đạt toàn bộ bộ test server.
