---
status: open
type: task
priority: 3
parent: ygzd
deps: [h865]
owner: hukadev
---

# [Art] Nâng cấp hình skill 362 Thiên Ngoại Lưu Tinh của Thiên Nhẫn

## Bối cảnh

| Skill | Missile | Hình gốc |
|---|---|---|
| 362 Thiên Ngoại Lưu Tinh | 171 | `Spr/skill/tr/zd_业火焚城.spr` |
| 363 Nghiệp Hỏa Phàn Thành (362 gọi từ cấp 10) | 170 | `Spr/skill/tr/业火焚城.spr` |

## Việc cần làm

- Làm theo `tools/art/prompts/upgrade-res.md`. Mỗi skill dùng tên file mới.
- Kích thước hiển thị, vị trí và số khung hình giữ như hình gốc để khớp vùng va chạm.

## Hoàn thành khi

- [x] Vị trí trên đất, bề rộng và số khung hình giống hình gốc.
- [x] `cargo test -p client new_res` đạt.
- [ ] Người dùng đã so sánh hình cũ và mới, và đồng ý.

## Ngoài phạm vi

Hiệu ứng ra chiêu, hiệu ứng nổ dùng chung với skill khác, sát thương, tốc độ, đường bay và âm thanh.
