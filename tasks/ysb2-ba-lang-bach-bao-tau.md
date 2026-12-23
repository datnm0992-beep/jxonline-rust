---
status: done
type: task
priority: 3
parent: ygzd
deps: [lgn1]
owner: hukadev
---

# [Art] Nâng cấp NPC Bạch Bào Tẩu ở sân gạch Ba Lăng Huyện

## Bối cảnh

Bạch Bào Tẩu (`enemy081`) đứng gần sân gạch. Làm theo phong cách đã chốt ở task `lgn1`. Một số boss dùng chung bộ hình này nên cũng đổi theo.

## Việc cần làm

- Dựng mô hình riêng trong `tools/art/res/npcres/ye-sou.py`, không dùng pixel của hình gốc.
- Giữ nét cũ: tóc râu bạc, tay chắp sau lưng, áo trắng viền xanh, vai áo rộng, vạt trước mở hình chữ A, gấu áo cuộn trên đất. Vải cũ, hơi bẩn.
- Độ phân giải gấp đôi (`@2x`), 8 hướng, mỗi hướng 64 khung hình thay cho 10: thở, đưa tay phải ra trước, nhìn sang bên, gật đầu, chớp mắt, râu và vạt áo lay động.
- Đưa phần dùng chung cho nhân vật vào `tools/art/lib/person3d.py`; hình Lễ Quan không đổi.

## Hoàn thành khi

- [x] Điểm đặt chân, chiều cao và số hướng giống hình gốc.
- [x] `cargo test -p client new_res` đạt.
- [x] Người dùng đã so sánh hình cũ và mới, và đồng ý.

## Ngoài phạm vi

Các NPC khác trong sân.
