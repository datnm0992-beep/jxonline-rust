---
status: open
type: task
priority: 2
parent: 0mwk
deps: []
owner: datnm0992-beep
github: 104
---

# [Kỹ năng] Nga My: tốc độ đánh và ra chiêu của 252

## Bối cảnh

`attackspeed_v` và `castspeed_v` của bị động 252 chưa đến được nhịp đánh. Khối cộng chỉ số viết cứng theo mã skill đã bị bỏ khỏi `main`.

## Việc cần làm

Đưa `attackspeed_v` và `castspeed_v` của skill bị động, đọc từ Lua, vào nhịp đánh.

- Mã: `compute_equip_bonuses` và `attack_interval_ms` (`bins/gameserver/src/player.rs:3692`).
- Gốc: `KNpcAttribModify::AttackSpeedV` `0x080ae6b0`, `CastSpeedV` `0x080ae680`, `AddPhysicsDamageP` `0x080b18a0`.

Địa chỉ hàm là của `re/dump/jx_linux_y`. Bảng giá trị đầy đủ ở epic `0mwk`.

## Hoàn thành khi

- [ ] Giá trị của 77, 79 ở cấp 1, 10, 20 và của 252 ở cấp 1, 10, 20, 30 bằng bảng ở epic.
- [ ] Tốc độ đánh và ra chiêu của 252 làm nhịp đánh nhanh hơn, dùng giá trị 12 / 28 / 46 ở cấp 1 / 10 / 20.
- [ ] Tốc độ chạy của 86 chỉ đến từ vòng sáng đang bật.
- [x] Có test chứng minh không có phần cộng viết cứng theo mã skill.
- [ ] Có test cho các điểm trên, `cargo test -p gameserver` đạt.
- [ ] `RE.md` có các hàm gốc vừa dùng, nếu chưa có.

## Ngoài phạm vi

`coldenhance_p` của 252, thuộc `7hc7`.

## Đặc tả triển khai của dự án

Server đọc `attackspeed_v` và `castspeed_v` từ Lua khi nạp bảng kỹ năng. Khi tính nhịp đánh, chỉ cộng kỹ năng bị động đã học và đáp ứng điều kiện vũ khí, theo cấp hiệu dụng. Kỹ năng vật lý dùng tốc độ đánh, kỹ năng phi vật lý dùng tốc độ ra chiêu. Dòng trạng thái báo cùng giá trị với nhịp đánh.

Test `uk2n` chạy với Lua 5.4.8 và bảng giả lập. Test kiểm tra hai loại tốc độ ở cấp 1, 10, 20 và 30, điều kiện vũ khí, kỹ năng chủ động và kỹ năng 252 không có chỉ số Lua. Thay đổi chỉ số bị động trong test không đổi tốc độ chạy.

Giữ task mở vì chưa xác minh bảng trị số gốc, chưa thử vòng sáng 86 trong game và chưa đạt toàn bộ bộ test server.
