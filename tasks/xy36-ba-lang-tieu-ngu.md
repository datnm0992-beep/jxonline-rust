---
status: done
type: task
priority: 3
parent: ygzd
deps: [zn37]
owner: hukadev
---

# [Art] Nâng cấp NPC Tiểu Ngư gần sân gạch Ba Lăng Huyện

## Bối cảnh

Bé gái Tiểu Ngư (`passerby165`) đứng gần sân gạch Ba Lăng Huyện. Làm theo `tools/art/prompts/npc.md`.

## Việc cần làm

- Một mô hình `tools/art/res/npcres/xiao-yu.py`. Không dùng pixel của hình gốc.
- Giữ nét cũ: tóc đen hai bím, khăn trắng sóng xanh trên vai, áo vàng rộng có hoa sẫm, tua đỏ bên hông trái, quần vá rộng, chân trần.
- Độ phân giải gấp đôi (`@2x`), 8 hướng, 16 khung hình mỗi hướng, chỉ thở như hình gốc, không thêm động tác tay.

## Hoàn thành khi

- [x] Điểm đặt chân, chiều cao và số hướng giống hình gốc.
- [x] `cargo test -p client new_res` đạt.
- [x] Người dùng đã so sánh hình cũ và mới, và đồng ý.

## Ngoài phạm vi

File đánh: NPC này chỉ đối thoại.
