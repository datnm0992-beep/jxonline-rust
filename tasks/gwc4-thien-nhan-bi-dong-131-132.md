---
status: open
type: task
priority: 2
parent: yveq
deps: []
owner: datnm0992-beep
---

# [Kỹ năng] Thiên Nhẫn: bị động 131 Đao pháp và 132 Mâu pháp

## Bối cảnh

Hai kỹ năng bị động cơ bản của Thiên Nhẫn là `131` (Đao pháp, `EqtLimit=-2`) và `132` (Mâu pháp, `EqtLimit=3`). Cần đảm bảo server chỉ áp đúng loại vũ khí, lấy số từ script Lua chứ không viết cứng.

## Việc cần làm

- Đối chiếu `bins/gameserver/src/player.rs` (nơi gom `skill_style == 3`) cho `131` và `132`.
- Đảm bảo `132` (Mâu pháp) chỉ áp dụng khi nhân vật đang cầm mâu (`EqtLimit=3`), không cộng bừa khi cầm vũ khí khác hoặc tay không.
- Bỏ mọi cộng dồn viết cứng (nếu có) ngoài dữ liệu `tianren.lua`.
- Kiểm tra cộng dồn với các chiêu ngoại công `135`, `141`, `142`, `361`.

## Hoàn thành khi

- [x] `131` và `132` chỉ lấy chỉ số từ script Lua, đúng điều kiện vũ khí.
- [x] Có test cho `132` khi cầm mâu vs không cầm mâu.
- [ ] `cargo test -p gameserver` đạt.

## Ghi chú kiểm thử

Hai test `gwc4` dùng bảng và script thử riêng, không cần dữ liệu game. Đã chạy với Lua 5.4.8, kiểm tra tay không, mâu, đao, vũ khí tầm xa và sát thương 135/141/142/361 ở cấp 1/10/20. Không có dữ liệu gốc để đối chiếu trị số thực trong `tianren.lua`.

Giữ `open` vì 31 test cần thư mục `data/server` chưa có trên máy. Nhánh gốc `2168e71` cũng lỗi đúng 31 test này.

## Ngoài phạm vi

Không sửa bị động của các môn phái khác.
