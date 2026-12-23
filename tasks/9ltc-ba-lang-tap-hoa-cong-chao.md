---
status: done
type: task
priority: 3
parent: ygzd
deps: [h865]
owner: hukadev
---

# [Art] Nâng cấp tiệm tạp hóa và cổng chào ở Ba Lăng Huyện

## Bối cảnh

Hai công trình ở khu trung tâm Ba Lăng Huyện còn đơn điệu. Các file hình này dùng chung với map khác: nhà ở 8 map, cổng ở 7 map.

## Việc cần làm

- Dựng lại cả hai bằng mô hình 3D riêng trong `tools/art/res/map/ba-ling-xian.py`, không dùng pixel của hình gốc. Chỉ giữ diện tích trên mặt đất và cách cắt thành từng file.
- Nhà tiệm tạp hóa: `house067_2/3.spr`. Không thêm bảng hiệu, vì ở map khác đây là nhà dân.
- Cổng chào: `b013_v2_top.spr` và `b013_v2_z1` đến `z4`.
- Giữ vẻ cũ kỹ của bản gốc: đá nứt, ngói đá xô lệch, vữa bong, gỗ sẫm. Không dùng màu mới, không có đồ vật mới tinh. Tông màu trung bình phải gần với bản gốc.
- `tools/art/lib/pack.py` giữ nguyên khung của từng frame, vì client bỏ qua offset của vật thể cố định trên map.
- `tools/art/art map <ID> <world>`: xem hình cũ và mới tại đúng vị trí trên map mà không cần mở game.

## Hoàn thành khi

- [x] Khung và điểm đặt của mọi frame giống hình gốc, các phần ghép vẫn khớp.
- [x] `cargo test -p client new_res` đạt.
- [x] Người dùng đã so sánh hình cũ và mới, và đồng ý.

## Ngoài phạm vi

Đồ vật bày trước tiệm, mặt đất, cây cối và các nhà khác.
