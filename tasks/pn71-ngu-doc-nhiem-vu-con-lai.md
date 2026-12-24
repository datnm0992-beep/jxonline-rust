---
status: done
type: task
priority: 2
parent: 0uix
deps: []
owner: datnm0992-beep
github: 113
---

# [Server] Hiển thị bước nhiệm vụ theo tiến độ đã lưu

## Đặc tả của dự án

Script cập nhật tiến độ bằng GetTask và SetTask với ID dành riêng cho từng nhiệm vụ. Server đọc bảng tùy chọn settings/project_quest_steps.tsv dưới gốc dữ liệu. Bảng có năm cột phân cách bằng tab theo thứ tự TaskId, Step, Title, Location, Hint.

Mỗi cặp TaskId và Step dương ánh xạ tới chỉ dẫn cho việc cần làm ở trạng thái đó. Khi trùng cặp, dùng dòng hợp lệ đầu tiên. Khi chưa bắt đầu, kết thúc hoặc có trạng thái chưa cấu hình, bảng không thêm chỉ dẫn. Lệnh quests cấp dữ liệu cho giao diện F12 qua định dạng hiện có.

## Hoàn thành khi

- [x] Tiến độ đặt qua Lua còn nguyên sau khi lưu và nạp lại nhân vật.
- [x] Lệnh quests trả đúng chỉ dẫn đang hoạt động và bỏ chỉ dẫn khi kết thúc.
- [x] Test pn71 chạy với cấu hình và script giả lập, không cần dữ liệu game.

## Ngoài phạm vi

Chuỗi nhiệm vụ Ngũ Độc gốc, bản đồ, NPC, phần thưởng và thử giao diện trong game.
