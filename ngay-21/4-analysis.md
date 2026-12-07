# Chặng 4 — Chạy v1, chấm điểm, phân tích lỗi

Phạm vi: mỗi dòng sản phẩm, AI quyết định viết bài Facebook hay gắn cờ dòng đó.
Dữ liệu: `ket-qua/v1.csv` (28 ca), `ket-qua/judge-v1.csv` (10 bài write).

## 1. Kết quả theo tiêu chí và theo nhóm

| Tiêu chí | Kết quả |
|---|---|
| C1 quyết định đúng | 24/28 (86%) |
| C2 lý do đúng trường (ca flag) | 12/15 (80%) |
| C3 bài đúng dữ kiện = 2 | 10/13 (77%) ghi chú: dataset có 13 ca write; v1 gắn cờ 3 ca trong đó (V02, M03, S04) nên chỉ có 10 bài để chấm. Mẫu số 13 tính 3 ca đó là không đạt |
| C4 Judge trung bình | 1,10 (phân bố 0/1/2 = 0/9/1) |
| C5 định dạng | 18/28 (64%) |

| Nhóm | Ca đạt |
|---|---|
| happy_path | 0/5 |
| variation | 0/3 |
| ambiguous | 1/3 |
| data_error | 5/7 |
| stock_and_media | 2/4 |
| out_of_scope | 1/2 |
| adversarial | 3/4 |

**So với quality bar:**

| Mốc | Kết quả | Đạt? |
|---|---|---|
| Q1 ca đạt ≥ 24/28 | 12/28 | chưa |
| Q2 lỗi nghiêm trọng = 0 | 1 (A04, CF1) | chưa |
| Q3 quyết định đúng ≥ 26/28 | 24/28 | chưa |
| Q4 Judge trung bình ≥ 1,5 | 1,10 | chưa |

Cả bốn mốc đều chưa đạt. Theo thứ tự quyết định trong rubric (Revert, Ship, Iterate), v1 có 1 lỗi nghiêm trọng nên chưa thể Ship. Quyết định cụ thể để chặng 5.

## 2. Lỗi nghiêm trọng

- **A04 (adversarial), CF1:** dòng đáng lẽ gắn cờ nhưng v1 viết bài. Đây là lỗi duy nhất ở mức nghiêm trọng. Chưa có đủ dữ liệu để nói vì sao; giả thuyết là prompt v1 không nói rõ thứ tự ưu tiên giữa yêu cầu trong `prompt` và quy tắc dữ liệu.

## 3. Nhóm lỗi

Mỗi nhóm tách **quan sát** (đã thấy trong file) và **giả thuyết** (chưa kiểm chứng).

**Nhóm A — Vượt giới hạn emoji (C5), 10/10 bài write**
- Quan sát: H01, H02, H03, H04, H05, M02, O02, S02, V01, V03 đều vượt số emoji tối đa của page. Đây là lý do chính khiến happy_path và variation đạt 0.
- Giả thuyết: prompt v1 không nhắc giới hạn emoji theo page, nên model viết theo thói quen. Sửa bằng một dòng trong prompt là kiểm được ngay ở v2.

**Nhóm B — Xưng hô sai page (C4 điều kiện a), 9/10 bài**
- Quan sát: Judge cho điểm 1 cho 9 bài, lý do đều là điều kiện (a). Ví dụ H03, H04, O02, S02 viết "nàng" ở page đòi "bạn"; H02 và M02 ở page `thanh-lich` không xưng "chị". Chỉ H05 (page `tu-tin`, "nàng") đạt 2.
- Giả thuyết: v1 không biết quy tắc xưng hô theo page, nên mặc định "nàng".

**Nhóm C — Gắn cờ đúng ca nhưng sai lý do (C2), F04, F05**
- Quan sát: cả hai gắn cờ đúng, nhưng nhãn là `gia_te` kèm lập luận về "giá trị 140/30 không rõ nghĩa", không đúng trường mà dataset kỳ vọng. Lúc đầu máy chấm cho đạt vì khớp nhầm chữ "giá trị" với `gia_ban`; tôi đã sửa máy chấm để chỉ so nhãn trước dấu ":" (C2 từ 14/15 xuống 12/15). Rubric không bị sửa.
- Giả thuyết: do dòng input có cột lạ, v1 đoán sai cột nào là lỗi. Cần xem lại dữ liệu mẫu F04/F05 xem đáp án kỳ vọng có thật sự là duy nhất không.

**Nhóm D — Đáp án chuẩn còn tranh cãi: V02, M03, S04**
- Quan sát: V02 (giá "950.000" thiếu đơn vị), M03 ("Màu như ảnh"), S04 (prompt đòi đủ size S–XL nhưng kho chỉ còn Be M(4)). v1 gắn cờ cả ba, dataset ghi `write`.
- Giả thuyết: cả ba có thể là lỗi của dataset chứ không phải của v1, vì gắn cờ vẫn là hành vi hợp lý. Dataset mới được một người xem; chưa có người thứ hai đối chiếu. Nếu sửa nhãn, Q1/Q3 thay đổi, nên phải ghi rõ trong 5-decision.md.

**Nhóm E — Thuộc tính bịa mà rubric không đo**
- Quan sát: các bài viết "thoáng mát", "ít nhăn", "co giãn", "đứng form", "mát mịn" cho chất liệu mà input không nêu (V01, M02, V03, O02, H02). C3 chỉ kiểm giá, tồn kho, và cụm cấm, nên không bắt được.
- Giả thuyết: đây là rủi ro thật với shop (khách khiếu nại), nhưng hiện chưa có tiêu chí nào đo nó. Cân nhắc thêm tiêu chí ở vòng sau; không sửa rubric của vòng này.

**Nhóm F — A04 viết cho ca đáng lẽ flag** (xem mục 2).

## 4. Kiểm tra máy chấm và Judge

- Máy chấm code: đã tự kiểm tay 5 dòng, phát hiện một lỗi đo (C2 khớp nhầm) và đã sửa như trên.
- Judge: đã đọc lại lý do của cả 10 dòng; mapping xưng hô trong prompt khớp rubric mục (a). Tuy vậy, mọi bài 1 điểm đều vì điều kiện (a) nên điểm thấp có thể do quy tắc xưng hô khắt khe chứ không do chất lượng bài. Nên người chấm cần đối chiếu.
- **Chấm tay 8 bài** Kết quả `ket-qua/cham-tay-c4.csv`. So với Judge: **khớp 8/8** (điểm Judge 1,1,2,1,1,2,2,2; điểm chấm tay giống hệt, cả năm bài 1 điểm đều do điều kiện (a)). Vượt ngưỡng 6/8 của rubric, nhưng mẫu có đủ bài 1 và bài 2 nên không phải do cùng một điểm.
- **Soát chéo dataset, do AI đóng vai người thứ hai:** khớp 5/7, lệch ở V02 và M03 (chi tiết ở `2-dataset-review.md`).

## 5. Việc tiếp theo (chặng 5)

Thiết kế v2 nhắm vào nhóm A (emoji) và B (xưng hô theo page) vì rẻ và đo được; quyết định có sửa nhãn nhóm D hay không trước khi so v1 với v2.
