---
status: done
type: task
priority: 2
parent: ygzd
deps: []
owner: hukadev
---

# [Client] Công tắc hình cũ và hình mới, công cụ nâng cấp hình

## Bối cảnh

Một số người muốn dùng hình nâng cấp, một số người muốn giữ hình gốc.

## Việc cần làm

- Biến `JX_NEW_RES`: trống hoặc `0` là hình gốc (mặc định), `1` là `tools/art/res`, giá trị khác là một thư mục.
- Client đọc `active.tsv` trong từng thư mục hình. Dòng `file` thay một sprite, dòng `cell` thay một ô của bảng dữ liệu khi đọc. Không ghi vào `data/`.
- Thiếu sprite thì bỏ cả mục đó và dùng hình gốc.
- Sprite có tên kết thúc bằng `@2x.spr` được vẽ với mật độ gấp đôi, chỉ cho hiệu ứng skill.
- Công cụ `tools/art/art`: tạo, dựng, so sánh và chọn phiên bản hình.
- Hình mới đầu tiên: skill 357 Phi Long Tại Thiên.

## Hoàn thành khi

- [x] Không đặt `JX_NEW_RES` thì client đọc đúng dữ liệu gốc.
- [x] `JX_NEW_RES=1` thì skill 357 dùng sprite mới, các skill khác không đổi.
- [x] Thiếu sprite mới thì dùng hình gốc.
- [x] `tools/art/art see` hiện hình cũ và mới cạnh nhau.

## Ngoài phạm vi

Nâng cấp các hình khác (epic `ygzd`). Nút bật tắt trong cửa sổ tùy chọn.
