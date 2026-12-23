---
status: done
type: task
priority: 3
parent: ygzd
deps: [vdg6]
owner: hukadev
---

# [Art] Nâng cấp NPC Đệ tử Thiên Vương gần sân gạch Ba Lăng Huyện

## Bối cảnh

Đệ tử Thiên Vương (`enemy165`) đứng gần sân gạch Ba Lăng Huyện. Làm theo `tools/art/prompts/npc.md`.

## Việc cần làm

- Dựng mô hình riêng trong `tools/art/res/npcres/tian-wang-di-zi.py`, không dùng pixel của hình gốc.
- Giữ nét cũ: mũ mềm đỏ có dải vàng, áo vàng sậm viền vàng sáng hở cổ, đai trắng xám, quần đỏ nâu buộc dưới gối, xà cạp xám, giày đen trắng, tay trái đưa lên cạnh trán.
- Độ phân giải gấp đôi (`@2x`), 8 hướng, mỗi hướng 48 khung hình thay cho 19.

## Hoàn thành khi

- [x] Điểm đặt chân, chiều cao và số hướng giống hình gốc.
- [x] `cargo test -p client new_res` đạt.
- [x] Người dùng đã so sánh hình cũ và mới, và đồng ý.

## Ngoài phạm vi

Các đệ tử môn phái khác.
