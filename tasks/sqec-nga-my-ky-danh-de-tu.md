---
status: done
type: task
priority: 2
parent: ayuj
deps: []
owner: datnm0992-beep
github: 114
---

# [Lua] Lưu tiến độ và nhận thưởng nhiệm vụ một lần

## Đặc tả của dự án

Cung cấp mô-đun Lua dùng cho nhiệm vụ có một vật phẩm ảo và phần thưởng danh vọng. Script gọi cấp ID task và khóa vật phẩm riêng cho mỗi nhiệm vụ. Tiến độ có ba trạng thái gồm chưa bắt đầu, đang chờ vật phẩm và đã nhận thưởng.

Khi đang chờ, người chơi có thể nhận vật phẩm nếu đang thiếu. Lượt nhận thưởng tiêu thụ một vật phẩm, cộng danh vọng và đánh dấu hoàn tất. Trạng thái hoàn tất được lưu cùng nhân vật và chặn việc nhận lại vật phẩm hoặc thưởng.

## Sử dụng

Triển khai nội dung thư mục script trong gói sqec vào cùng gốc với các script dự án. Gọi Include("script/project/quest_reward.lua") rồi tạo mô-đun bằng ProjectQuestReward(task_id, item_key, reward). Hàm start mở nhiệm vụ, issue_item cấp hoặc cấp lại vật phẩm và claim thực hiện lượt nhận thưởng. Cả ba trả boolean. Script gọi quyết định điều kiện nào cho phép gọi từng hàm.

## Hoàn thành khi

- [x] Tiến độ và vật phẩm còn nguyên sau khi tuần tự hóa và nạp lại nhân vật.
- [x] Nhân vật có thể nhận lại vật phẩm đã mất trong lúc nhiệm vụ đang chờ.
- [x] Chỉ trao thưởng một lần, kể cả sau khi nạp lại nhân vật và có thêm vật phẩm.
- [x] Test sqec chạy qua Lua VM với dữ liệu giả lập, không cần data/client hoặc data/server.

## Ngoài phạm vi

Nội dung nhiệm vụ và gắn mô-đun vào NPC, bản đồ hay hướng dẫn F12.
