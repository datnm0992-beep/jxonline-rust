# Công cụ nâng cấp hình

Hình mới nằm trong `tools/art/res`. Hình gốc trong `data/` không bao giờ bị sửa.

## Bật và tắt

| Muốn dùng | Lệnh |
|---|---|
| Hình gốc (mặc định) | `./start.sh` |
| Hình mới | `JX_NEW_RES=1 ./start.sh` |
| Hình mới trên Windows | `set JX_NEW_RES=1`, rồi `start-client.cmd` |
| Tắt riêng một hình | `tools/art/art use 357 old` |

Hình nào chưa làm thì client tự dùng hình gốc. Chỉ client đọc công tắc này, server không đổi.

## So sánh không cần mở game

```bash
tools/art/art see
```

Ô **View** có bốn cách xem:

- **in the game** (chỉ cho kỹ năng): nhân vật thi triển lên một con quái ở sân gạch Ba Lăng Huyện, hình gốc bên trái và hình đang bật bên phải, cùng một lúc. Chính code của gameserver và client chơi lại đòn đánh (`skill_scene.rs` ở cả hai bên), nên số đạn, đường bay, lúc trúng đòn và kỹ năng nối tiếp giống trong game. Với bẫy, quái tự đi vào. Kỹ năng và hiệu ứng thứ hai của nó là một mục trong danh sách, ví dụ 362 và 363: một lần thi triển cho thấy cả hai. Ở các chế độ xem khác, chọn từng hình ở ô **Effect**. Kéo **Direction** và **Distance** để đổi hướng và khoảng cách. Hình của kỹ năng nối tiếp được xem qua kỹ năng gốc, ví dụ 363 qua 362. Lần đầu cần build game nên có thể lâu vài phút. Cần dữ liệu server ở `data/server`, hoặc chỉ đường dẫn bằng `JX_SERVER_DATA`.
- **side by side**: hình gốc và mọi phiên bản cạnh nhau, có chuyển động, hướng, phóng to và màu nền.
- **slider**: chồng hai phiên bản lên nhau, rê chuột để kéo đường chia.
- **on the map**: vẽ cả khu vực trên map với toàn bộ hình mới, rê chuột để so sánh. Nhập số map và ID của hình, hoặc tọa độ `x,y`.

Xem thẳng một chỗ trên map, không cần mở trang trên (`53` là Ba Lăng Huyện):

```bash
tools/art/art map fang-wu-067-2 53
tools/art/art map 51240,50547 53    # một điểm bất kỳ trên map
```

## Làm một hình

```bash
tools/art/art todo              # còn những gì chưa làm
tools/art/art todo skill        # danh sách của một nhóm
tools/art/art task gaibang-359  # in tiêu đề (dòng đầu) và nội dung cho một GitHub issue
```

Sau đó đưa cho agent prompt trong `prompts/upgrade-res.md`. Vẽ tay cũng được: `art export` ghi khung hình ra PNG, `art png` đóng lại thành sprite.

Đặt tên thư mục, ID, script và đường dẫn hình mới bằng phiên âm (pinyin) của tên gốc, không dấu, chữ thường, nối bằng `-`: 丐帮 là `gai-bang`, 石狮大右 là `shi-shi-da-you`. Bảng chữ ở `lib/pinyin.tsv`. Tên tiếng Việt ghi ở `name` trong `res.toml`. Chữ Hán chỉ còn ở địa chỉ file gốc trong dữ liệu game.

### Làm một NPC

Đưa cho agent câu này: `Upgrade the NPC <tên>. Follow tools/art/prompts/npc.md.` Các lệnh agent sẽ dùng:

```bash
tools/art/art new-npc ye-sou-st enemy081 NormalStand1   # tạo thư mục, bảng và kích thước
tools/art/art draft ye-sou-st 0,8                       # xem nhanh cạnh hình gốc, khoảng 20 giây
tools/art/art render ye-sou-st v1                       # làm đủ khung hình, đóng gói và kiểm tra
```

### Làm hình vật phẩm

Hình vật phẩm là hình trong túi đồ, rương và cửa hàng, không phải trang bị trên người. Đưa cho agent câu này: `Upgrade the item pictures of <nhóm>. Follow tools/art/prompts/item.md.` Các lệnh agent sẽ dùng:

```bash
tools/art/art new-item chui-01 spr/item/equip/closeweapon/obj-adha01.spr   # tạo thư mục và kích thước
tools/art/art item v1 chui-01 chui-02                                      # vẽ và đóng gói, gọi một lần cho cả nhóm
tools/art/art use chui-01 v1                                               # bật hình mới
```

Quy tắc chung cho agent nằm ở `tools/art/AGENTS.md`.

Muốn sửa một hình đã xong: `art copy 357 v1 v2`, sửa `v2/params.toml`, rồi `art build 357 v2`. Phiên bản cũ vẫn còn.

Cần Python 3.11 trở lên. Cần thêm Blender cho `test`, `build`, `draft`, `render`, `item`, `png`, `map` và các chế độ **in the game** (cần thêm Rust) và **on the map**. Trên Windows, gọi `python tools/art/art`.
