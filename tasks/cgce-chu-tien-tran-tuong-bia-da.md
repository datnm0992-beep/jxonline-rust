---
status: open
type: task
priority: 4
parent: wob0
deps: [bhsm]
owner:
---

# [Art] Nâng cấp tượng, bia và đá ở Chu Tiên Trấn

## Bối cảnh

Tượng quan văn, quan võ và sư tử đá là điểm nhận ra của trấn. Chúng còn là hình gốc.

## Việc cần làm

Theo thiết kế chung của epic `zgnt` và `tools/art/prompts/upgrade-res.md`. Mọi đường dẫn nằm trong `游戏资源/美术图素/`, trừ chỗ ghi khác.

- `野外/文武官雕塑(fz)/武官/` : `01ab.spr`, `01bd.spr`, `02bf.spr`, `03bh.spr`; `野外/文武官雕塑(fz)/文官/` : `04ab.spr`, `04bh.spr`, `05af.spr`, `06ad.spr`
- `城市/通用/室外/石狮子(fz)/building036/左.spr`, `城市/通用/室外/石碑/石碑1(fz)/石碑1.spr`
- `城市/通用/室外/路标(fz)/building041/小石碑左.spr`, `小石碑右.spr`, `building040/右.spr`
- `城市/通用/室外/小石块.spr`, `野外/小物件/stone_1011.spr`, `stone_1022.spr`, `野外/山石.spr`

## Hoàn thành khi

- [ ] Khung, điểm đặt, số khung hình của mọi file giống hình gốc.
- [ ] `cargo test -p client new_res` đạt.
- [ ] Người dùng đã so sánh hình cũ và mới, và đồng ý.

## Ngoài phạm vi

Nền đất và đường (`野外/wide_road/`).
