---
status: done
type: task
priority: 3
parent: ygzd
deps: [tmd8]
owner: hukadev
---

# [Art] Nâng cấp NPC Đệ tử Nga Mi gần sân gạch Ba Lăng Huyện, đứng và đánh

## Bối cảnh

Đệ tử Nga Mi (`enemy056`) đứng gần sân gạch Ba Lăng Huyện. Boss Diệu Như và Diệu Như dùng chung bộ hình này và có đánh, nên làm cả động tác đánh. Làm theo `tools/art/prompts/npc.md`.

## Việc cần làm

- Một mô hình `tools/art/res/npcres/e-mei-di-zi.py` cho 2 file: đứng và đánh. Không dùng pixel của hình gốc.
- Giữ nét cũ: ni cô cạo đầu, áo dài xanh ô liu có hoa văn, áo choàng trắng viền đỏ sậm, tay áo rất rộng, đai trắng dây xanh, kiếm mảnh tay phải, vỏ kiếm tay trái.
- Độ phân giải gấp đôi (`@2x`), 8 hướng. Đứng: 48 khung hình. Đánh: 20 khung hình, giữ tổng thời gian 1,44 giây.

## Hoàn thành khi

- [x] Điểm đặt chân, chiều cao và số hướng giống hình gốc; thời gian đánh giống hình gốc.
- [x] `cargo test -p client new_res` đạt.
- [x] Người dùng đã so sánh hình cũ và mới, và đồng ý.

## Ngoài phạm vi

Sát thương và kỹ năng của Diệu Như.
