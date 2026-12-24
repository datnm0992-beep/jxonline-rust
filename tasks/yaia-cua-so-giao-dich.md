---
status: open
type: task
priority: 3
parent: sh4n
deps: [fyee]
owner: datnm0992-beep
---

# [Client] Cửa sổ giao dịch với bố cục riêng

## Bối cảnh

Giao dịch hiện chỉ có lệnh chat `/dua`, `/tien`, `/khoa`, `/huy` (`bins/client/src/chat_ui.rs`). Server đã có quy trình hai bước. Việc này chuyển từ epic `oaq6` sang.

## Việc cần làm

- Dựng cửa sổ với bố cục riêng, phân biệt rõ phần của hai bên và có bước xác nhận trước khi trao đổi.
- Có ô đồ và tiền của hai bên, nút khóa, xác nhận và hủy.
- Kéo thả đồ từ hành trang vào ô giao dịch.
- Ô vật phẩm dùng chung cách vẽ của `fyee`.
- Đóng cửa sổ là hủy giao dịch.

## Hoàn thành khi

- [ ] Hai người chơi giao dịch đồ và tiền chỉ bằng cửa sổ.
- [ ] Đổi đồ hoặc tiền sau khi khóa thì xử lý đúng luật server hiện có.
- [ ] Bố cục riêng hiển thị rõ hai bên, các mục giao dịch và nút thao tác. Có test cho hành vi nhập tiền và kiểm tra bố cục trên client đang chạy.

## Ngoài phạm vi

Luật giao dịch trên server.

## Ghi chú kiểm tra

- Mở cửa sổ bằng Ctrl+Shift+T. Nhấc vật phẩm trong hành trang rồi đặt vào phần giao dịch. Với đồ xếp chồng có thể đặt một món, cả chồng hoặc nhập số lượng.
- Sáu test giao dịch hiện có của gameserver đạt. Test nhập ngân lượng đạt khi chạy riêng bằng rustc.
- Test binary của client biên dịch được nhưng lỗi STATUS_ACCESS_VIOLATION lúc khởi động trên Windows GNU. Cần thử giao dịch với hai client và kiểm tra bố cục trong game trước khi đánh dấu các mục hoàn thành.
