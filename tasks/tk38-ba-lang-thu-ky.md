---
status: open
type: task
priority: 3
parent: ygzd
deps: [xy36]
owner: hukadev
---

# [Art] Nâng cấp NPC Thư ký gần sân gạch Ba Lăng Huyện

## Bối cảnh

Thư ký (`passerby028`) đứng gần sân gạch Ba Lăng Huyện. Làm theo `tools/art/prompts/npc.md`.

## Việc cần làm

- Một mô hình `tools/art/res/npcres/shu-ji.py`. Không dùng pixel của hình gốc.
- Giữ nét cũ: hai búi tóc nâu, băng trán tím, áo trắng tay ngắn viền xanh lá sậm, đai tím, quần kaki đến gối, xà cạp xanh nhạt, hài đen.
- Độ phân giải gấp đôi (`@2x`), 8 hướng, 16 khung hình mỗi hướng, chỉ thở như hình gốc.

## Hoàn thành khi

- [x] Điểm đặt chân, chiều cao và số hướng giống hình gốc.
- [x] `cargo test -p client new_res` đạt.
- [ ] Người dùng đã so sánh hình cũ và mới, và đồng ý.

## Ngoài phạm vi

File đánh: NPC này chỉ đối thoại.
