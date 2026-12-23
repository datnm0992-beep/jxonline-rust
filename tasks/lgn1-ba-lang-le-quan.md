---
status: done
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
- Giữ nét cũ: ngực rộng, eo hẹp, áo gấm xanh lá, tạp dề xanh đậm rủ nếp và hở hai bên, mũ mềm có đuôi cong, mặt không râu, một tay chống hông. Màu trầm, vải cũ, gấu áo bẩn.
- Độ phân giải gấp đôi (`@2x`), 8 hướng, mỗi hướng 64 khung hình thay cho 19: thở, chống hông, nhìn sang bên, chớp mắt, vải và tóc lay động.
- Client vẽ được sprite `@2x` cho NPC. Khi không bật `JX_NEW_RES`, hình gốc không đổi.

Client chỉ phát động tác đứng thứ nhất, nên cử chỉ chống hông nằm trong cùng một file với động tác đứng.

## Hoàn thành khi

- [x] Điểm đặt chân, chiều cao và số hướng giống hình gốc.
- [x] `cargo test -p client new_res` đạt.
- [x] Người dùng đã so sánh hình cũ và mới, và đồng ý.

## Ngoài phạm vi

Các NPC khác trong sân.
