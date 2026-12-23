---
status: done
type: task
priority: 2
parent: 0mwk
deps: []
owner: datnm0992-beep
github: 103
---

# [Kỹ năng] Phạm vi hiệu ứng chiến đấu theo ô

## Đặc tả của dự án

- Tọa độ thế giới chia thành ô 32 px trên cả hai trục. Tọa độ âm chia làm tròn xuống. Mỗi ô gồm cạnh dưới và loại cạnh trên.
- Phạm vi N là số ô tối đa từ ô tâm trên mỗi trục, tính cả biên. Phạm vi 0 là một ô, 1 là 3×3, 2 là 5×5, 3 là 7×7 và 4 là 9×9.
- Với phi đạn, kiểm tra giao của cả đoạn di chuyển với vùng ô quanh mục tiêu. Phạm vi va chạm và phạm vi nổ lấy riêng từ cấu hình. Vụ nổ phạm vi 0 khi chạm mục tiêu dùng ô của mục tiêu, các vụ nổ khác dùng ô ở vị trí đạn.
- Sát thương lan trực tiếp, sát thương lan của đạn đơn giản, bùa vùng và lan PK dùng cùng hình học. Kỹ năng không cấu hình sát thương lan chỉ đánh mục tiêu chính. Giữ giới hạn số mục tiêu và hệ số sát thương PK hiện hành.
- Vòng sáng dùng phạm vi của đạn kỹ năng con khi có giá trị dương. Khi thiếu, quy đổi tầm của kỹ năng cha sang số ô và làm tròn lên, tối thiểu một ô.

## Hoàn thành khi

- [x] Các đường áp dụng trên server dùng chung phép kiểm tra vùng ô.
- [x] Test với tọa độ giả lập xác nhận số ô, cạnh, góc, tọa độ âm và đạn đi xuyên qua ô trong một nhịp.
- [x] Test riêng cho task đạt mà không cần dữ liệu game.

## Ngoài phạm vi

Cân bằng trị số kỹ năng, giao diện và tầm chọn mục tiêu.

## Kiểm thử

Chạy `cargo test -p gameserver -- 85l6`. Test chỉ dùng tọa độ tổng hợp.
