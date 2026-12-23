---
status: open
type: task
priority: 3
parent: ygzd
deps: [ysb2]
owner: hukadev
---

# [Art] Nâng cấp NPC Long Ngũ, đủ 5 động tác

## Bối cảnh

Long Ngũ (`enemy199`) đứng ở sân gạch Ba Lăng Huyện và 7 thôn khác. Boss Long Ngũ dùng chung bộ hình này nên cũng đổi theo. Làm theo `tools/art/prompts/npc.md`.

## Việc cần làm

- Một mô hình `tools/art/res/npcres/long-wu.py` cho 5 file: đứng, đi, đánh, trúng đòn, chết. Không dùng pixel của hình gốc.
- Giữ nét cũ: áo xanh cũ hở ngực, giáp da vai trái, đai xanh đậm, quần rộng, tóc nâu đỏ buộc cao, kiếm tay phải, vỏ kiếm tay trái, vệt sáng xanh khi chém, đánh rơi kiếm khi chết.
- Độ phân giải gấp đôi, nhiều khung hình hơn. Trừ động tác đứng, thời gian của mỗi động tác giữ như hình gốc.

## Hoàn thành khi

- [ ] Điểm đặt chân, chiều cao, số hướng và thời gian động tác giống hình gốc.
- [x] `cargo test -p client new_res` đạt.
- [ ] Người dùng đã so sánh hình cũ và mới, và đồng ý.

## Ngoài phạm vi

Âm thanh, sát thương và nhiệm vụ của Long Ngũ.
