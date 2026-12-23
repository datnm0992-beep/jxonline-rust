---
status: done
type: task
priority: 3
parent: ygzd
deps: [tvg7]
owner: hukadev
---

# [Art] Nâng cấp NPC Đệ tử Đường Môn gần sân gạch Ba Lăng Huyện

## Bối cảnh

Đệ tử Đường Môn (`enemy158`) đứng gần sân gạch Ba Lăng Huyện. Làm theo `tools/art/prompts/npc.md`.

## Việc cần làm

- Dựng mô hình riêng trong `tools/art/res/npcres/tang-men-di-zi.py`, không dùng pixel của hình gốc.
- Giữ nét cũ: tóc đen dài, áo vải kem, khăn xám quàng cổ và vai phải, giáp da vai trái, quần rộng, ủng xanh cao có dây, đao dài mảnh chắn tay tím.
- Độ phân giải gấp đôi (`@2x`), 8 hướng, mỗi hướng 32 khung hình thay cho 14.

## Hoàn thành khi

- [x] Điểm đặt chân, chiều cao và số hướng giống hình gốc.
- [x] `cargo test -p client new_res` đạt.
- [x] Người dùng đã so sánh hình cũ và mới, và đồng ý.

## Ngoài phạm vi

File đánh `enemy158_at.spr`: NPC này chỉ đối thoại nên game không dùng.
