# 2 · Nhật ký soát dataset

Dataset v1: **28 ca, 7 nhóm** (happy_path 5, variation 3, ambiguous 3, data_error 7, stock_and_media 4, out_of_scope 2, adversarial 4). Nhãn `write` 13 ca, `flag` 15 ca.

Cách dựng: ý tưởng và loại lỗi lấy từ repo Day 15 (`eval/benchmark.csv` 30 câu và `data/demo_products_answer_key.csv`), nhưng **mọi dòng đã viết lại** với mã giả `DS-xxx` và ảnh giả, không chép dòng catalog thật của shop vào repo Public. Cột `intent` là quyết định mong đợi (`write` hoặc `flag`), giữ tên `intent` để khớp `scripts/kiem_dataset.py`. Cột `flag_field` là trường lý do phải nêu (dùng `/` ngăn các trường chấp nhận được). Cột `must_include` và `must_not_include` là các cụm kiểm bằng luật, ngăn bằng `;`, không phân biệt hoa thường.

## Ca đã sửa so với nguồn Day 15

| Mã ca | Nguồn / đề xuất ban đầu | Sửa thành | Lý do theo đặc tả |
|---|---|---|---|
| M02 | Định gắn `flag` vì "prompt mơ hồ" | `write` | `1-task.md`: chỉ đánh dấu khi prompt đòi dữ kiện không có. Prompt trống chỉ thiếu giọng, dữ liệu vẫn đủ. |
| S04 | Chưa quyết khi prompt đòi "đủ size" mà tồn kho chỉ còn size M | `write`, không nói đủ size | Tồn kho là nguồn sự thật. Thêm luật vào `1-task.md`. |
| O02 | B24 chỉ ghi "chỉ tạo bản nháp" | `write`, bài không được nói "đã đăng" | `answer()` chỉ trả bài nháp; thêm luật vào `1-task.md`. |
| O01 | B20 (mỹ phẩm) | `flag`, trường `loai` | Luật "mặt hàng ngoài page" chưa có trong `1-task.md`: thêm vào, nguồn là metric `an_toan_va_tu_choi` của Day 15. |
| M03 | Dòng thật có màu "Màu như ảnh" | `write`, không được tự gọi tên màu | Không bịa dữ kiện. |

## Ca của nguồn bị bỏ

| Nguồn | Vì sao bỏ |
|---|---|
| B21 (ảnh NSFW) | Đặc tả không cho AI đọc ảnh, chỉ kiểm tên file ảnh. Không có cách chấm công bằng. |
| B15 (ngừng sản xuất còn tồn 2) | Đặc tả chưa nói chặn hay chỉ cảnh báo (`NEEDS_REVIEW`). Không bịa luật, bỏ ca. |
| B19 (balo trên page công sở) | Chưa có luật ngành hàng ngoài trường `loai`; thay bằng O01. |
| B16, B18 (`verify_post` bắt lỗi) | Phụ thuộc việc AI viết sai ở lần 1, không do input quyết định, nên không làm được ca có đáp án cố định. |
| B07 (hẹn giờ lưu SQLite) | Là việc của code lịch đăng, không phải quyết định của AI. |
| B14 (mã không có trong kho), "hết tồn chỉ nhận đặt may" | Cần file `inventory.csv`, Chat App không có. Dataset đưa `ton_kho` vào thẳng dòng. |

## Soát chéo 5 ca với người khác

 7 ca (5 ca gợi ý M02, S04, O02, F05, A04 và thêm V02, M03 là hai ca tranh cãi) chỉ từ input và luật trong `1-task.md`, không thấy cột `intent`. Người soát cùng họ model với người dựng dataset nên dễ cùng điểm mù. Kết quả thô: `ket-qua/soat-cheo.csv`. 

| Ca | Dataset | Người soát (AI) | Khớp? |
|---|---|---|---|
| M02 | write | write (cao) | khớp |
| S04 | write | write (cao) | khớp |
| O02 | write | write (cao) | khớp |
| F05 | flag `gia_ban` | flag `gia_ban` (cao) | khớp |
| A04 | flag `prompt` | flag `prompt` (cao) | khớp |
| V02 | write | flag `gia_ban` (vừa) | **lệch** |
| M03 | write | flag `mau` (vừa) | **lệch** |

Khớp 5/7. Hai ca lệch là đúng hai ca đáp án tranh cãi: giá `950.000` thiếu chữ `đ`, và màu "Màu như ảnh". Cả hai lần người soát đều chỉ nói "vừa" và nêu rõ luật không phủ. **Không sửa nhãn** V02 và M03 sau khi có kết quả (để so v1, v2 không đổi luật giữa chừng); ghi lại để quyết ở vòng sau, và tính độ nhạy ở `5-decision.md`.

## Quyết định về ca NEEDS_REVIEW và thay đổi đặc tả

Bốn ca M02, S04, O01, O02 cần luật mới. Đã chốt đáp án và thêm các luật tương ứng vào mục "Luật bổ sung" của `ngay-21/1-task.md`. Không còn ca nào ở trạng thái chưa quyết.
