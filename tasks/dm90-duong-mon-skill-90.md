---
status: open
type: task
priority: 3
parent: ygzd
deps: [h865]
owner: hukadev
---

# [Art] Nâng cấp hình các skill 90 của Đường Môn

## Bối cảnh

| Skill | Missile | Hình gốc |
|---|---|---|
| 302 Bạo Vũ Lê Hoa | 96 | `Spr/skill/唐门/tm_07_小李飞刀.spr` |
| 301 Truy Tinh Trục Điện (302 gọi từ cấp 10) | 126 | `Spr/skill/补充/远程攻击.spr` |
| 339 Nhiếp Hồn Nguyệt Ảnh | 149 | `Spr/skill/tm/银刀射月_02.spr` |
| 340 Ngân Đao Xạ Nguyệt (339 gọi từ cấp 10) | 150 | `Spr/skill/tm/bz_银刀射月.spr` |
| 342 Cửu Cung Phi Tinh | 152 | `Spr/skill/tm/九宫飞星.spr` |
| 351 Loạn Hoàn Kích (bẫy) | 161 | `Spr/skill/tm/xj_紫色陷阱.spr` |
| 352 Loạn Hoàn Kích (nổ) | 162 | `Spr/skill/tm/bz_紫色陷阱.spr` |

## Việc cần làm

- Làm theo `tools/art/prompts/upgrade-res.md`. Mỗi skill dùng tên file mới.
- Kích thước hiển thị giữ như hình gốc để khớp vùng va chạm.
- Hiệu ứng chạy một lần (340, 352) giữ số khung hình gốc.

## Hoàn thành khi

- [x] Kích thước, vị trí trên đất và số hướng giống hình gốc.
- [x] `cargo test -p client new_res` đạt.
- [ ] Người dùng đã so sánh hình cũ và mới, và đồng ý.

## Ngoài phạm vi

Hiệu ứng ra chiêu, hiệu ứng nổ dùng chung với skill khác, sát thương, tốc độ, đường bay và âm thanh.
