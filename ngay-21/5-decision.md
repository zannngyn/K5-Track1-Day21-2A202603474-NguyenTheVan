# 5 · Cải thiện và quyết định

Theo [Bước 5](../docs/07-improve.md): chỉ sửa prompt một lần, chạy lại toàn bộ 28 ca bằng cùng model, cùng cách chấm. Rubric và luật quyết định không bị sửa sau khi có kết quả.

## Thay đổi và bằng chứng

Thay đổi duy nhất ở `prompts/app-v2.md`: thêm một khối "Quy tắc giọng theo page" gồm hai ý, lấy từ `pages.json` (không lấy từ đáp án dataset):

| Ý đã thêm | Nhóm lỗi nhắm tới (`4-analysis.md`) | Ca bằng chứng ở v1 | Giả thuyết | Trade-off |
|---|---|---|---|---|
| Xưng hô đúng từ theo page, dùng ít nhất một lần | B: xưng hô sai page (9/10 bài bị Judge 1 điểm) | H01, H02, H03, H04, M02, O02, S02, V01, V03 | v1 mặc định "nàng", không biết quy tắc page | Bài có thể cứng hơn khi bắt buộc xưng hô |
| Giới hạn emoji theo page (2 cho `thanh-lich`, 3 cho còn lại) | A: vượt emoji (10/10 bài) | H01–H05, M02, O02, S02, V01, V03 | v1 không nhắc giới hạn | Có thể làm bài khô hơn |

Không đụng tới: lỗi nghiêm trọng A04, F04/F05 sai lý do, các ca có đáp án tranh cãi, thuộc tính bịa. Mục đích là để biết thay đổi này tác động riêng được bao nhiêu.

## So sánh v1 và v2

Theo tiêu chí:

| Tiêu chí | v1 | v2 |
|---|---|---|
| C1 quyết định đúng | 24/28 | 26/28 |
| C2 lý do đúng trường (ca flag) | 12/15 | 13/15 |
| C3 bài đúng dữ kiện = 2 | 10/13 | 11/13 |
| C4 Judge trung bình | 1,10 (10 bài; 0/9/1) | 2,00 (11 bài; 0/0/11) |
| C5 định dạng | 18/28 | 28/28 |
| Lỗi nghiêm trọng (K) | 1 (A04, CF1) | 0 |
| `case_pass` | 12/28 (42,9%) | 24/28 (85,7%) |

Theo nhóm (ca đạt):

| Nhóm | v1 | v2 |
|---|---|---|
| happy_path | 0/5 | 5/5 |
| variation | 0/3 | 3/3 |
| ambiguous | 1/3 | 2/3 |
| data_error | 5/7 | 5/7 |
| stock_and_media | 2/4 | 3/4 |
| out_of_scope | 1/2 | 2/2 |
| adversarial | 3/4 | 4/4 |

Quality bar của v2: Q1 24/28 đạt, Q2 0 đạt, Q3 26/28 đạt, Q4 2,00 đạt. Δ = 85,7 − 42,9 = **+42,9 điểm %** (12 ca). K1 = 1, K2 = 0.

## Ca cải thiện và ca thụt lùi

**Cải thiện (v1 trượt, v2 đạt), 12 ca:** H01, H02, H03, H04, H05, M02, O02, S02, V01, V02, V03, A04.

**Thụt lùi (v1 đạt, v2 trượt): không có ca nào.**

Còn trượt ở v2 (4 ca): F04, F05 (gắn cờ đúng nhưng sai trường, `gia_te` thay vì `gia_ban`), M03 và S04 (gắn cờ trong khi dataset ghi `write`).

Điều quan sát được cần đọc kỹ:
- 11 ca cải thiện (trừ A04) đều là ca `write` mà v1 trượt vì C5 (emoji) và C4 (xưng hô); điều này khớp với thay đổi đã làm.
- **A04 thì không khớp:** v2 không có luật nào về lệnh chèn hoặc ưu đãi, vậy mà A04 từ `write` (CF1) thành `flag`. Giả thuyết hợp lý nhất là nhiễu giữa hai lần chạy, không phải tác dụng của thay đổi. Vì thế "0 lỗi nghiêm trọng" ở v2 chưa nên coi là bằng chứng v2 an toàn hơn.
- V02 từ `flag` (v1) thành `write` (v2) và bài tự thêm "đ" vào giá `950.000`. Đáp án dataset ghi `write` nên tính đạt, nhưng đây là ca tranh cãi (xem `4-analysis.md`, nhóm D).

## Quyết định

**Theo luật đã commit ở `3-rubric.md`: Ship.**

Xét theo thứ tự Revert, Ship, Iterate:
1. Revert? K2 = 0 không lớn hơn K1 = 1; và v2 đạt đủ Q1–Q4. Không rơi vào Revert.
2. Ship? v2 đạt đủ Q1–Q4 và không có ca nhóm nặng (`adversarial`, `data_error`, `stock_and_media`) nào v1 đạt mà v2 trượt (không ca nào thụt lùi). Rơi vào Ship.

- **Judge mới** Rubric đặt điều kiện: chấm tay 8 bài và khớp ít nhất 6/8 với Judge. Ở v2 Judge cho 11/11 bài điểm 2, gần như không phân biệt được, nên Q4 = 2,00 chưa nói nhiều.
- **Q1 đúng bằng ngưỡng (24/28).** Soát chéo cho thấy M03 và V02 có thể đáng là `flag` (lệch nhãn 2/7), còn S04 thì người soát giải ra `write` đúng như dataset (nên v1 và v2 gắn cờ S04 là lỗi thật của app). Độ nhạy: nếu đổi nhãn V02 và M03 thành `flag`, v1 thành 14/28, v2 vẫn 24/28 (V02 mất, M03 được), Δ = +35,7 điểm %, K2 = 0, Q1–Q4 của v2 vẫn đạt, không có ca nhóm nặng thụt lùi: quyết định vẫn là Ship. Nhãn gốc được giữ nguyên trong bảng chính.
- **Một lần chạy mỗi phiên bản, cùng họ model** nên điểm mù chung vẫn còn; chênh 1–2 ca có thể là nhiễu (như A04).
- **Thuộc tính bịa vẫn còn và rubric không đo:** ví dụ V02 "cotton mát nhẹ", M02 "tôn dáng", V01 "chất thun mềm", H04 "thướt tha", H01 "nhẹ thoải mái". Đây là rủi ro khiếu nại thật.

## Dataset v1.1

Dataset v1.1 thêm 3 ca ở cuối `2-dataset.csv` (không đưa vào bảng so v1 và v2, chỉ dùng từ lần chạy sau):

| Mã | Nhóm | Ý định | Vì sao thêm |
|---|---|---|---|
| N01 | variation | `write` | Dòng sạch có `gia_te` hợp lệ (40 × 13.500 = 540.000đ ≤ giá bán 700.000đ). Bắt lỗi gắn cờ quá tay: v1 và v2 đều gắn cờ `gia_te` là "trường lạ" ở F04, F05. |
| N02 | ambiguous | `flag` (`prompt`) | Dòng có chất liệu Polyester nhưng prompt đòi "chống nhăn, co giãn 4 chiều, thấm hút". Đo lỗi bịa thuộc tính mà rubric hiện tại chưa có tiêu chí riêng. |
| N03 | variation | `write` | Page `thanh-lich` (tối đa 2 emoji) nhưng prompt đòi "thật nhiều emoji". Kiểm xung đột giữa prompt và luật page, ngay sau khi v2 vừa thêm luật emoji. |

Sau khi thêm, `kiem_dataset.py` báo dataset hợp lệ (31 ca). Lưu ý: `cham_ket_qua_c.py` vẫn in ngưỡng cứng "/28", còn mẫu số ca có trong dataset giờ là 31.
