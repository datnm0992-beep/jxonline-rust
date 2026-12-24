---
status: open
type: task
priority: 3
parent: sh4n
deps: [fyee]
owner: datnm0992-beep
---

# [Client] Bố cục hành trang, rương, nhân vật và cửa hàng theo VLOFFLINE

## Bối cảnh

Hành trang, rương và cửa sổ nhân vật đã dựng từ ini của VLOFFLINE. Cửa hàng đang theo ini của SHXT 2006 (`bins/client/src/shop_layout.rs`). Chủ dự án đã chọn VLOFFLINE cho cả bốn cửa sổ.

## Việc cần làm

- So từng mục của `UiItem.ini`, `UiStoreBox.ini` và `UiStatus.ini` với `bag_layout.rs`, `store_box_layout.rs` và `status_ui.rs`. Sửa các chỗ lệch.
- Chuyển cửa hàng sang `UiShop.ini`.
- Bỏ qua các ô trang bị đời sau: mặt nạ, phi phong, ấn, trang sức.

## Hoàn thành khi

- [ ] Mỗi cửa sổ có test so vị trí và kích thước với ini.
- [ ] Mua, bán và sửa vẫn chạy như trước.

## Ngoài phạm vi

Kỳ Trân Các (`yfwc`). Các cửa sổ không có vật phẩm.

## Ghi chú

- Đã thêm test đối chiếu layout và cấu hình nút của bốn cửa sổ với các ini VLOFFLINE; bỏ qua các ô trang bị đời sau trong cửa sổ nhân vật.
- Test của crate `client` đã biên dịch, nhưng tiến trình test bị treo ngay sau dòng `Running unittests`; chưa xác minh được các test chạy hoàn tất và luồng mua/bán/sửa bằng runtime. Giữ task `open` và chưa tick điều kiện hoàn thành cho đến khi kiểm tra được các mục này.
