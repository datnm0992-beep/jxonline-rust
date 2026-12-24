---
status: open
type: task
priority: 2
parent: i4jf
deps: []
owner:
---

# [Server] Tách nguồn sát thương vật lý

## Bối cảnh

Trong `SkillDef::evaluate_skill_damage_with_passives_and_energy`, giá trị cộng thẳng và phần trăm đều đi vào sát thương vật lý. Các dòng phần trăm cần biết vũ khí thực tế tại thời điểm đánh.

## Việc cần làm

Biểu diễn giá trị cộng thẳng và phần trăm bằng trường rõ ràng. Lập bảng quyết định cho từng nguồn gồm kỹ năng, bị động và trang bị. Dùng mã vũ khí từ `CharacterStats::equipped_weapon_code` để lọc dòng có điều kiện. Chốt trường hợp cả hai thuộc tính cùng xuất hiện trước khi đổi công thức. Giữ đường áp cộng hưởng hiện hành.

Đối chiếu đặc tả trước khi đổi hành vi. Dùng dữ liệu giả lập cho test.

## Hoàn thành khi

- [ ] Test với số giả lập cho từng dòng riêng, cả hai dòng, đúng vũ khí, sai vũ khí và tay không. Xác nhận kết quả qua cả đường đánh quái và PK.

## Ngoài phạm vi

Thời gian làm chậm, công thức cộng hưởng và thuộc tính nội công từ trang bị.
