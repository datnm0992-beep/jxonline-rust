---
status: open
type: task
priority: 3
parent: ygzd
deps: [h865]
owner: hukadev
---

# [Art] Nâng cấp NPC Lễ Quan ở sân gạch Ba Lăng Huyện

## Bối cảnh

Lễ Quan (`passerby181`) đứng giữa sân gạch. Đây là NPC làm thử đầu tiên, để chốt phong cách trước khi làm các NPC khác.

## Việc cần làm

- Dựng mô hình riêng trong `tools/art/res/npcres/li-guan.py`, không dùng pixel của hình gốc.
- Hai file: `passerby181_st.spr` (đứng yên, 19 khung hình) và `passerby181_pst.spr` (cử chỉ, 21 khung hình), mỗi file 8 hướng.
- Giữ nét cũ: áo gấm xanh lá, tạp dề xanh đậm, thắt lưng màu kem, mũ đen. Tông màu trung bình gần với hình gốc.

## Hoàn thành khi

- [x] Kích thước, điểm đặt chân, số hướng và số khung hình giống hình gốc.
- [x] `cargo test -p client new_res` đạt.
- [ ] Người dùng đã so sánh hình cũ và mới, và đồng ý.

## Ngoài phạm vi

Các NPC khác trong sân.
