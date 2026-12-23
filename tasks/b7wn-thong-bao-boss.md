---
status: open
type: task
priority: 2
parent: zz06
deps: [gt2v]
owner:
---

# [Máy chủ] Báo boss xuất hiện và bị hạ đúng một lần

## Bối cảnh

Epic zz06 yêu cầu bổ sung tin khi script chưa tự phát. Hai nguồn cùng gửi có thể gây trùng tin.

## Việc cần làm

Rà soát nơi tạo boss và xử lý chết, lập bảng sự kiện và script cho từng loại boss SHXT có hỗ trợ. Ưu tiên client SHXT 2006, báo rõ từng file nếu phải dùng nguồn server. Chạy script qua VM, theo dõi việc phát tin trong chính sự kiện đó. Chỉ bổ sung tin còn thiếu qua đường phát của `gt2v` (`LuaAddGlobalNews` 0x081325c0). Đối chiếu điều kiện và nội dung với nguồn gốc trước khi làm.

Trước khi sửa, đối chiếu các nhánh liên quan trong `jx_linux_y` bằng REA MCP và Ghidra 12.2. Ghi kết quả mới vào `RE.md`.

## Hoàn thành khi

- [ ] Test cả lúc xuất hiện và bị hạ, mỗi trường hợp có và không có script tự báo. Mỗi người nhận đúng một tin cho mỗi sự kiện cần báo.
- [ ] Hai boss cùng loại xuất hiện gần nhau vẫn có hai tin riêng. Quái thường không phát tin boss.

## Ngoài phạm vi

Lịch xuất hiện, phần thưởng và giao diện.
