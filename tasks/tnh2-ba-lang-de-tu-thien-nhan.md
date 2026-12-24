---
status: open
type: task
priority: 3
parent: ygzd
deps: [emd9]
owner: hukadev
---

# [Art] Nâng cấp NPC Đệ tử Thiên Nhẫn gần sân gạch Ba Lăng Huyện

## Bối cảnh

Đệ tử Thiên Nhẫn (`enemy162`) đứng gần sân gạch Ba Lăng Huyện. Hắc Sát Đệ tử dùng chung bộ hình này. Làm theo `tools/art/prompts/npc.md`.

## Việc cần làm

- Một mô hình `tools/art/res/npcres/tian-ren-di-zi.py`. Không dùng pixel của hình gốc.
- Giữ nét cũ: nón lá che mặt, vai choàng nâu đỏ viền sáng, áo khoác tím sậm hở ở chân trái, đai nhạt viền vàng, đao cong sau lưng.
- Độ phân giải gấp đôi (`@2x`), 8 hướng, 16 khung hình mỗi hướng, chỉ thở như hình gốc, không thêm động tác tay.

## Hoàn thành khi

- [x] Điểm đặt chân, chiều cao và số hướng giống hình gốc.
- [x] `cargo test -p client new_res` đạt.
- [ ] Người dùng đã so sánh hình cũ và mới, và đồng ý.

## Ngoài phạm vi

File đánh: NPC này chỉ đối thoại.
