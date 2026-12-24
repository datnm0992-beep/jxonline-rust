---
status: done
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
- Kích thước hiển thị và vị trí giữ như hình gốc để khớp vùng va chạm. 362 giữ số khung hình gốc; 363 dùng 54 khung, mỗi tick một khung, để không lặp lại giữa chừng.
- Client vẽ 362 rơi nhanh dần như bản gốc và 363 cháy đủ 54 tick tại chỗ.

## Hoàn thành khi

- [x] Vị trí trên đất và bề rộng giống hình gốc.
- [x] `cargo test -p client new_res` đạt.
- [x] Người dùng đã so sánh hình cũ và mới, và đồng ý.

## Ngoài phạm vi

Hiệu ứng ra chiêu, hiệu ứng nổ dùng chung với skill khác, sát thương, đường bay trên server và âm thanh.
