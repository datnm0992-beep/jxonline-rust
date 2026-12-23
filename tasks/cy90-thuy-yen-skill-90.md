---
status: done
type: task
priority: 3
parent: ygzd
deps: [h865]
owner: hukadev
---

# [Art] Nâng cấp hình các skill 90 của Thúy Yên

## Bối cảnh

| Skill | Missile | Hình gốc |
|---|---|---|
| 336 Băng Tung Vô Ảnh | 146 | `Spr/skill/翠烟/mag_cy_01_风云突起.spr` |
| 337 Băng Tâm Tiên Tử | 147 | `Spr/skill/cy/风雪冰天.spr` |
| 338 Phong Tuyết Băng Thiên | 148 | `Spr/skill/cy/xx_风雪冰天.spr` |
| 382 Băng Tâm Tuyết Liên | 188 | `Spr/skill/cy/冰心雪莲爆炸.spr` |

Skill 336 từ cấp 10 gọi skill 382 (hoa sen) khi trúng mục tiêu.

## Việc cần làm

- Làm theo `tools/art/prompts/upgrade-res.md`. Mỗi skill dùng tên file mới, vì skill khác dùng chung hình gốc của 336 và 337.
- Giữ nét cũ: mảnh băng xanh kéo theo bụi tuyết (336), tiên nữ màu xanh tím cầm kiếm bay (337), hoa tuyết tròn rơi (338), hoa sen vỡ thành tuyết (382).
- Kích thước hiển thị giữ như hình gốc để khớp vùng va chạm.

## Hoàn thành khi

- [x] Kích thước, vị trí trên đất và số hướng giống hình gốc.
- [x] `cargo test -p client new_res` đạt.
- [x] Người dùng đã so sánh hình cũ và mới, và đồng ý.

## Ngoài phạm vi

Hiệu ứng ra chiêu, hiệu ứng nổ, sát thương, tốc độ, đường bay và âm thanh.
