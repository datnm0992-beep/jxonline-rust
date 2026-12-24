---
status: done
type: task
priority: 3
parent: ygzd
deps: [tk38]
owner: hukadev
---

# [Art] Nâng cấp NPC Bán tôm cá 2 gần sân gạch Ba Lăng Huyện

## Bối cảnh

Người bán tôm cá (`passerby076_2`) đứng gần sân gạch Ba Lăng Huyện. Hình là một cảnh gồm lưới, người và năm thùng cá, chỉ có một hướng. Làm theo `tools/art/prompts/npc.md`.

## Việc cần làm

- Một mô hình `tools/art/res/npcres/mai-yu-2.py`. Không dùng pixel của hình gốc.
- Giữ nét cũ: lưới vắt trên hai cặp cọc chéo, nón lá rộng, áo xanh tay trắng, đai vàng xanh, quần tím sậm đến gối, chân trần, tay chống cằm, năm thùng gỗ có cá bạc.
- Độ phân giải gấp đôi (`@2x`), 1 hướng, 16 khung hình, chỉ thở như hình gốc; lưới, nước và cá đứng yên.

## Hoàn thành khi

- [x] Điểm đặt chân, chiều cao và số hướng giống hình gốc.
- [x] `cargo test -p client new_res` đạt.
- [x] Người dùng đã so sánh hình cũ và mới, và đồng ý.

## Ngoài phạm vi

File đánh: NPC này chỉ đối thoại.
