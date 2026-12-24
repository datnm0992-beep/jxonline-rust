---
status: open
type: task
priority: 3
parent: zgnt
deps: [lb1t]
owner: hvhai
---

# [Art] Nâng cấp hai cầu vòm, bờ kè và lan can kênh ở Chu Tiên Trấn

## Bối cảnh

Hai cầu vòm ở quanh `53850,50900` và `55000,50900`, cùng bờ kè dọc kênh. `building045` có ở 5 map, bờ kè `ht_1015` ở 25 map, lan can `wall007` ở 5 map.

## Việc cần làm

Theo thiết kế chung của epic `zgnt` và `tools/art/prompts/upgrade-res.md`.

- `游戏资源/美术图素/城市/通用/室外/桥(fz)/building045/tga/a.spr`, `a1.spr`, `游戏资源/美术图素/城市/通用/室外/桥(fz)/building045/垂直/b.spr`, `b1.spr`
- `游戏资源/美术图素/野外/河提/ht_1014(135).spr`, `ht_1015(45).spr`, `ht_1015(135).spr`
- `游戏资源/美术图素/城市/通用/室外/阑干/wall007道观墙1栏杆(fz)/weilan-3.spr`

Dùng lại đá của `tools/art/res/map/shi-qiao.py` để khớp với ba cầu đá.

## Hoàn thành khi

- [ ] Khung, điểm đặt, số khung hình của mọi file giống hình gốc và các phần ghép vẫn khớp trên map 100.
- [ ] `cargo test -p client new_res` đạt.
- [ ] Người dùng đã so sánh hình cũ và mới, và đồng ý.

## Ngoài phạm vi

Mặt nước và hoa sen.
