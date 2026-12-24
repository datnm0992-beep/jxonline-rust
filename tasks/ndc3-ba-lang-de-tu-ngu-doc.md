---
status: open
type: task
priority: 3
parent: ygzd
deps: [tnh2]
owner: hukadev
---

# [Art] Nâng cấp NPC Đệ tử Ngũ Độc gần sân gạch Ba Lăng Huyện

## Bối cảnh

Đệ tử Ngũ Độc (`enemy167`) đứng gần sân gạch Ba Lăng Huyện. Làm theo `tools/art/prompts/npc.md`.

## Việc cần làm

- Một mô hình `tools/art/res/npcres/wu-du-di-zi.py`. Không dùng pixel của hình gốc.
- Giữ nét cũ: áo xanh sậm không tay, khăn trùm bịt mặt chỉ hở mắt, đai xanh nhạt, tay trần có bao cổ tay, xà cạp xám, dao găm tay trái.
- Độ phân giải gấp đôi (`@2x`), 8 hướng, 16 khung hình mỗi hướng, chỉ thở như hình gốc, không thêm động tác tay.

## Hoàn thành khi

- [x] Điểm đặt chân, chiều cao và số hướng giống hình gốc.
- [x] `cargo test -p client new_res` đạt.
- [ ] Người dùng đã so sánh hình cũ và mới, và đồng ý.

## Ngoài phạm vi

File đánh: NPC này chỉ đối thoại.
