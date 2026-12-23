---
status: open
type: task
priority: 2
parent: 0mwk
deps: []
owner: datnm0992-beep
github: 108
---

# [Client] Nga My: vẽ skill con 243, 329, 331 đúng cấp, đúng vị trí

## Bối cảnh

Client vẽ skill con của Nga My ở sai cấp và sai vị trí. Nên phát hành cùng `8jtw`, để hình khớp với sát thương của server. PR #133 sửa các hàm cạnh đó trong `hud_ui.rs` cho Thúy Yên, nên có thể có xung đột nhỏ khi merge.

## Việc cần làm

- `effective_start_skill` (`bins/client/src/hud_ui.rs:351`) bỏ qua cấp, nên 329 và 331 hiện từ cấp 1. Dùng `skill_startevent` theo cấp: từ **cấp 11**.
- 331 dùng số viên viết cứng 2 / 3 / 4 (`hud_ui.rs:327`). Số đúng là 1 (cấp 1-14), 2 (15-19), 3 (cấp 20).
- 331 phải xuất phát quanh người đánh, không phải ở mục tiêu.
- 243 phải vẽ theo cấp 1, không theo cấp của 82.

Nơi vẽ skill con: `bins/client/src/jx_features.rs:2834`.

## Hoàn thành khi

- [ ] 328 và 380 cấp 10 không vẽ skill con, cấp 11 có vẽ.
- [ ] 331 vẽ đúng số viên và xuất phát quanh người đánh.
- [ ] Đã thử 82, 328, 380 trong game.
- [ ] Có test cho các điểm trên, `cargo test -p client` đạt.

## Ghi chú kiểm thử

- Ba unit test với dữ liệu giả lập đã đạt trên bản sao kiểm thử. Đã kiểm tra mốc 10/11 của 328 và 380, cấp cố định của 243, số viên của 331 ở cấp 1/11/14/15/19/20 và vị trí xuất phát quanh người đánh.
- Giữ `open` vì thiếu `data/client`. Lệnh `cargo test -p client` dừng khi nhúng tám file `cursors/*.cur`. Bản sao kiểm thử dùng dữ liệu con trỏ rỗng và lọc test đọc con trỏ, báo 211 đạt và 24 lỗi ở các nhóm giao diện, phông chữ và dữ liệu. Test đối chiếu script thật tự bỏ qua.
- Cần chạy lại với dữ liệu SHXT 2006 và Lua 5.4, sau đó thử 82, 328 và 380 trong game trước khi đánh dấu hoàn thành.

## Ngoài phạm vi

Sát thương của skill con trên server, thuộc `8jtw`.
