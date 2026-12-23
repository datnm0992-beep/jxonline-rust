---
status: done
type: task
priority: 3
parent: ygzd
deps: [lwu5]
owner: hukadev
---

# [Art] Nâng cấp NPC Đệ tử Võ Đang gần sân gạch Ba Lăng Huyện

## Bối cảnh

Đệ tử Võ Đang (`enemy169`) đứng gần sân gạch Ba Lăng Huyện. Đây là NPC đầu tiên trong nhóm đệ tử môn phái. Làm theo `tools/art/prompts/npc.md`.

## Việc cần làm

- Dựng mô hình riêng trong `tools/art/res/npcres/wu-dang-di-zi.py`, không dùng pixel của hình gốc.
- Giữ nét cũ: áo xanh viền trắng, hình thái cực trước và sau, tay áo rộng màu cam, tóc búi cài trâm vàng, râu ngắn, kiếm tua đỏ sau lưng, tay trái đưa lên vuốt râu.
- Độ phân giải gấp đôi (`@2x`), 8 hướng, mỗi hướng 48 khung hình thay cho 14.

## Hoàn thành khi

- [x] Điểm đặt chân, chiều cao và số hướng giống hình gốc.
- [x] `cargo test -p client new_res` đạt.
- [x] Người dùng đã so sánh hình cũ và mới, và đồng ý.

## Ngoài phạm vi

Các đệ tử môn phái khác.
