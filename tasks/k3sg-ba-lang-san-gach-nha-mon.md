---
status: open
type: task
priority: 3
parent: ygzd
deps: [h865]
owner: hukadev
---

# [Art] Nâng cấp sân gạch và cổng nha môn ở Ba Lăng Huyện

## Bối cảnh

Khu trung tâm là sân gạch phía sau cổng chào, có cổng nha môn, tường trắng, hai sư tử đá và trống. Các file hình này có thể dùng chung với map khác.

## Việc cần làm

- Sân gạch: `road005.spr`, tạo bằng `tools/art/res/map/san-gach.py`. Mọi cạnh ô gạch phải ghép được với nhau.
- Cổng nha môn: `house092/psd(fz)/a.spr`, tạo bằng `tools/art/res/map/nha-mon.py`.
- Tường trắng `135.spr` và `45.spr`, trống `b1.spr`, hai sư tử đá: tạo bằng `tools/art/res/map/san-nha-mon.py`.
- Dựng mô hình riêng, không dùng pixel của hình gốc. Giữ vẻ cũ và tông màu trung bình của hình gốc.

## Hoàn thành khi

- [x] Khung và điểm đặt của mọi frame giống hình gốc, các phần ghép vẫn khớp.
- [x] `cargo test -p client new_res` đạt.
- [x] Người dùng đã đồng ý với sân gạch.
- [ ] Người dùng đã đồng ý với cổng nha môn, tường, trống và sư tử đá.

## Ngoài phạm vi

Đường đá xanh, chòi canh, các nhà phía sau, cây cối và NPC.
