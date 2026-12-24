---
status: open
type: task
priority: 3
parent: ygzd
deps: [ndc3]
owner: hukadev
---

# [Art] Nâng cấp NPC Nam trung niên gần sân gạch Ba Lăng Huyện

## Bối cảnh

Nam trung niên 9 (`passerby177`) đứng gần sân gạch Ba Lăng Huyện và nói về công thành chiến. Đường ảnh dùng chung bộ hình này. Làm theo `tools/art/prompts/npc.md`.

## Việc cần làm

- Một mô hình `tools/art/res/npcres/zhong-nian-nan.py`. Không dùng pixel của hình gốc.
- Giữ nét cũ: mũ vải nâu gập về sau có ngọc xanh, tóc đen dài, áo choàng nâu tím hoa văn, đai tím nhạt, áo trong đen có ô vàng, viền xanh xám, ngọc bội xanh.
- Độ phân giải gấp đôi (`@2x`), 8 hướng, 16 khung hình mỗi hướng, chỉ thở như hình gốc, không thêm động tác tay.

## Hoàn thành khi

- [x] Điểm đặt chân, chiều cao và số hướng giống hình gốc.
- [x] `cargo test -p client new_res` đạt.
- [ ] Người dùng đã so sánh hình cũ và mới, và đồng ý.

## Ngoài phạm vi

File đánh: NPC này chỉ đối thoại.
