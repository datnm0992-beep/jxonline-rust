---
status: open
type: task
priority: 2
parent: yveq
deps: []
owner: datnm0992-beep
---

# [Kỹ năng] Thiên Nhẫn: skill vùng và tường lửa (138, 148, 362)

## Bối cảnh

Nhánh Ma Nhẫn có ba kỹ năng vùng/đạn đặc biệt:
- `138` Thôi Sơn Điền Hải (`Form=0`, `Child=55`, `Num=10`, `Rad=400`) — tường lửa 10 viên.
- `148` Ma Diệm Thất Sát (`Form=6`, `Child=58`, `Rad=570`, `StartEvent=1:192`).
- `362` Thiên Ngoại Lưu Tinh (`Form=6`, `Child=171`, `Rad=420`, `VanishedEvent=1:363`).

## Việc cần làm

- Đối chiếu `KSkills` / `KMissle` trong `re/dump/jx_linux_y` cho cách đặt và thời gian tồn tại của:
  - `138` (10 viên hàng ngang / tường lửa).
  - `148` (vùng lửa tại mục tiêu).
  - `362` (vùng rơi xuống tại mục tiêu trước khi nổ ra `363`).
- Đảm bảo phạm vi trúng đòn tính đúng theo ô (`KMissle` `DmgRange`) và không tự thay bằng splash giả.
- Cập nhật `RE.md` với hàm gốc vừa RE.

## Hoàn thành khi

- [ ] `138`, `148`, `362` tạo vùng trúng và số đạn đúng bản gốc trên server.
- [ ] Có unit test, `cargo test -p gameserver` đạt.

## Ngoài phạm vi

Kích hoạt chiêu con `192` và `363` thuộc task `570r`. Vẽ phía client thuộc task `l05g`.

## Đặc tả triển khai của dự án

- Đạn vùng đứng yên có thời gian tồn tại dùng luồng mô phỏng đạn của server. Tường đứng yên đặt tại điểm đích, vuông góc với hướng ngắm. Số viên, khoảng cách và thời gian lấy từ cấu hình. Vùng đặt tại mục tiêu dùng điểm đích làm tâm.
- Mỗi vùng đứng yên dùng hình vuông theo ô 32 px. `DmgRange` là số ô tối đa trên mỗi trục, tính cả biên. Vùng định kỳ tuân theo khoảng cách giữa các lần gây sát thương. Vùng chỉ cấu hình nổ hết hạn chờ hết thời gian rồi mới gây sát thương.
- Test `o3fl` dùng bảng giả lập, kiểm tra số viên, vị trí, thời gian tồn tại, biên ô và sát thương khi hết hạn. Test chạy không cần dữ liệu game.
- Giữ task mở vì chưa đối chiếu các trị số bản gốc và chưa chạy đạt bộ test server đầy đủ.
