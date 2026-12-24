---
status: open
type: task
priority: 4
parent: wob0
deps: [bhsm]
owner:
---

# [Art] Nâng cấp sen, lau sậy, cỏ và hoa ở Chu Tiên Trấn

## Bối cảnh

Kênh trong trấn có khoảng 50 cụm sen và 95 cụm lau sậy. Mặt đất có lá rụng, cỏ và hoa.

## Việc cần làm

Theo thiết kế chung của epic `zgnt` và `tools/art/prompts/upgrade-res.md`. Mọi đường dẫn nằm trong `游戏资源/美术图素/`, trừ chỗ ghi khác.

- `城市/通用/室外/荷花.spr`, `野外/芦苇2.spr`, `野外/树叶.spr`
- `城市/通用/室外/花草/` : `大叶丛.spr`, `草.spr`, `草丛.spr`, và trong `垂直/`: `大叶丛.spr`, `草.spr`, `花丛.spr`, `草丛.spr`
- `野外/花花草草/` : `地面grass_1025_03.spr`, `grass_1025_03.spr`, `地面flower_1028_04.spr`, `flower_1028_01.spr`, `flower_1028_02.spr`, `flower_1028_04.spr`, `flower_1028_06.spr`, `flower_1028_12.spr`
- `门派/五毒教/室外/植物(fz)/2.spr`

## Hoàn thành khi

- [ ] Khung, điểm đặt, số khung hình của mọi file giống hình gốc.
- [ ] `cargo test -p client new_res` đạt.
- [ ] Người dùng đã so sánh hình cũ và mới, và đồng ý.

## Ngoài phạm vi

Mặt nước và sóng nước (`地图动画/水波/`).
