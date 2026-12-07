# Nhật ký hỗ trợ AI

Ghi rõ việc AI làm, bạn làm và bạn đã kiểm lại thế nào. Xem [hướng dẫn nộp bài](../docs/08-submission.md).

| Việc | AI làm gì? | Bạn làm gì? | Đã kiểm lại và sửa thế nào? |
|---|---|---|---|
| Chọn bài và lát cắt đánh giá | Đọc đề, repo Day 15 `K5-Day15-L3A-WorkHardToday`, đề xuất các lựa chọn | Chọn bài C, lát cắt "mỗi dòng sản phẩm: viết bài hay đánh dấu" | Đối chiếu với `spec.md`, `agent.py`, `prompts.py` của repo Day 15 |
| `1-task.md` | Viết task, input, output, ràng buộc, 10 ca biên từ repo Day 15; bổ sung bốn luật chốt khi soát dataset | Giao việc, duyệt hướng | Dùng đáp án có sẵn (`demo_products_answer_key.csv`, `benchmark.csv`) làm nguồn; các luật bổ sung ghi rõ nguồn |
| `2-dataset.csv` (28 ca) | Dựng 28 ca tổng hợp, mã `DS-xxx`, 7 nhóm, ground truth; đổi cột `intent` thành `write` hoặc `flag` | Giao việc, duyệt, verify | `kiem_dataset.py` báo hợp lệ. Soát lại ground truth: sửa 5 ca, bỏ 6 ca nguồn (chi tiết ở `2-dataset-review.md`). Soát chéo 7 ca |
| `3-rubric.md` | Viết 5 tiêu chí, 5 lỗi nghiêm trọng, quality bar Q1–Q4, luật Revert, Ship, Iterate | Giao việc | Chốt trước khi có `v1-raw.txt`; sha256 hiện tại `0d82a4f5…1730` khớp giá trị đã ghi lúc chốt không sửa sau khi có kết quả.|
| Chat App v1 và v2 | Mô phỏng bằng 3 AGENT Claude độc lập (v1: 4 lô; v2: 4 lô mới, mã ẩn khác), chỉ thấy input đã xáo trộn, không thấy đáp án hay rubric | Không | cùng họ model với Trợ lý và Giám khảo; mỗi phiên bản chỉ chạy một lần |
| Chấm bằng code (`scripts/cham_ket_qua_c.py`) | Viết script chấm C1, C2, C3, C5, lỗi nghiêm trọng, quality bar | Không | Kiểm tay 5 dòng v1: phát hiện C2 khớp nhầm chữ "giá trị" với `gia_ban` (F04, F05), sửa script để chỉ khớp nhãn trước dấu ":", C2 từ 14/15 thành 12/15; rubric giữ nguyên |
| Giám khảo C4 | Chấm 10 bài v1 và 11 bài v2 bằng `prompts/judge.md` | Không | Đã đọc lại lý do và mapping xưng hô khớp rubric. Chấm tay 8 bài do subagent Claude đóng vai người học, mù điểm Judge: khớp 8/8. v2 Judge cho 11/11 bài điểm 2 nên chưa phân biệt được |
| `4-analysis.md` | Viết kết quả theo tiêu chí và nhóm, lỗi nghiêm trọng, 5 nhóm lỗi tách quan sát và giả thuyết | Không | Đối chiếu số liệu với `cham`; sửa một ghi chú sai về mẫu số C3 |
| `app-v2.md` và chạy v2 | Đề xuất và chỉ thêm đúng một khối quy tắc xưng hô và emoji theo page, lấy từ `pages.json` | Không | Không đưa nội dung đáp án dataset vào prompt; chạy lại toàn bộ 28 ca, không chỉ ca hỏng |
| Quyết định Ship, Iterate, Revert | Áp luật đã chốt vào số liệu, ghi các điểm yếu (A04 nhiễu, Judge phẳng, Q1 sát ngưỡng) | **Quyết định cuối là của bạn** | Áp tay theo thứ tự Revert, Ship, Iterate. Chưa chạy lại v2 nhiều lần để đo nhiễu |
| Dataset v1.1 (N01, N02, N03) | Thêm 3 ca từ lỗi gặp khi chạy | Không | `kiem_dataset.py` hợp lệ (31 ca); các ca này chưa được chạy |
| Đối chiếu Judge và soát chéo dataset thay người |  |  | Đối chiếu tay với dataset và điểm Judge, ghi kết quả ở `4-analysis.md`, `2-dataset-review.md`;  |
