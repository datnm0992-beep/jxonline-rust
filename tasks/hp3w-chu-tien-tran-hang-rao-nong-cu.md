---
status: open
type: task
priority: 4
parent: wob0
deps: [bhsm]
owner:
---

# [Art] Nâng cấp hàng rào, nông cụ và đồ vật ở Chu Tiên Trấn

## Bối cảnh

Sân nhà dân có hàng rào, đống rơm, xe, cối đá và chum vại còn là hình gốc.

## Việc cần làm

Theo thiết kế chung của epic `zgnt` và `tools/art/prompts/upgrade-res.md`. Mọi đường dẫn nằm trong `游戏资源/美术图素/`, trừ chỗ ghi khác.

- `城市/通用/室外/室外墙壁/墙壁/wall026竹篱笆墙1/` và `wall028木篱笆墙1/`, mỗi thư mục có `(45).spr` và `(135).spr`
- `城市/通用/室外/` : `草架(fz)/b1.spr`, `草垛(fz)/c1.spr`, `草垛(fz)/c2.spr`, `轮车(fz)/轮车.spr`, `轮车(fz)/轮车-1.spr`, `架子车(fz)/架子车.spr`, `石碾(fz)/石碾-1.spr`, `石碾(fz)/石碾-2.spr`, `井/building061(fz)/061-1.spr`, `筛子.spr`, `竹笼.spr`, `犁.spr`
- `城市/通用/室内/家具/架子(fz)/` : `fitmenta035药架/草药架-2.spr`, `fitmenta035药架/fitmenta035_2.spr`, `铁匠铺的兵器架/a4.spr`
- `城市/通用/室内/附属物件/地面物品/` : `麻袋.spr`, `酒坛.spr`, `缸.spr`, `木桶.spr`, `too1034木盆.spr`, `too1030酒坛.spr`, `too1029酒坛.spr`, `fitmenta096扫帚.spr`, `fitmenta014盆栽.spr`; `桌上物品/` : `too1041.spr`, `too1039.spr`, `too1025.spr`
- `野外/小物件/桶10_22.spr`, `城市/通用/室内/照明物.spr`
- Đèn lồng, cờ và đồ vật có chuyển động đứng trong trấn: `游戏资源/地图动画/城市村镇/city-moc*.spr`

## Hoàn thành khi

- [ ] Khung, điểm đặt, số khung hình của mọi file giống hình gốc.
- [ ] `cargo test -p client new_res` đạt.
- [ ] Người dùng đã so sánh hình cũ và mới, và đồng ý.

## Ngoài phạm vi

NPC và mặt nước.
