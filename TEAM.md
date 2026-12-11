# TEAM — Lab 25 Vision Agent

- **Tên nhóm:** GiCungDuoc
- **Level/lớp:** L3A
- **Link repo nhóm:** https://github.com/MinhDucDepZaiJ/K5-L3A-Track3-Day25-GiCungDuoc-VisionAgent.git

> Thông tin thành viên ở đây phải khớp `submission/group_info.json` và mục 0 của `submission/report.md` (họ tên, MSSV, vai trò).
> Repo là public: chỉ ghi họ tên và MSSV, **không** ghi số điện thoại, email, địa chỉ.

# Thành viên

| STT | Họ và tên | MSSV | Vai trò | Đóng góp chính |
|---|---|---|---|---|
| 1 | TODO | TODO | Infra & Sweep Lead | TODO |
| 2 | TODO | TODO | Data & Probe Lead | TODO |
| 3 | Nguyễn Quỳnh Trang | 2A202603477 | Core Pipeline Lead | Hoàn thiện enforce_consistency và overlay; gán gold, chạy 3 ảnh main trên endpoint thật; kiểm chứng prediction–trace; viết mục 4 và mục 7 báo cáo, bổ sung test và các hàm geometry còn thiếu để đánh giá kết quả. |
| 4 | Ngô Văn Tuân | 2A202603630 | Stress Test & QA Lead | Phụ trách DEFENDED_SYSTEM_PROMPT, abstention/injection, tổng hợp report và QA trước khi nộp. |

Nhóm 3 người: xoá dòng 4 ở đây, trong `submission/group_info.json` và trong mục 0 của `submission/report.md`. Chia phần Stress Test & QA cho 3 người và ghi rõ trong cột đóng góp.

Data & Probe Lead viết `src/lab25/geometry.py` (kể cả `wilson_ci`) và Bước 3. Core Pipeline Lead viết `enforce_consistency`, chạy main/overlay, và soạn mục 7 (ca chữ viết tay) của report. Stress Test & QA Lead viết `DEFENDED_SYSTEM_PROMPT` và các mục còn lại của report.

# Cá nhân

INDIVIDUAL — mỗi thành viên tự khai đóng góp và điều đã học.

Mỗi thành viên sao chép mục mẫu bên dưới, đổi tiêu đề thành họ tên không dấu và MSSV của mình, rồi **tự** điền.

## HoVaTen-MSSV

- Vai trò:
- Phần đã làm (file / commit):
- Điều đã hiểu được:
- Khó khăn và cách xử lý:

## NgoVanTuan-2A202603630

- Vai trò: Stress Test & QA Lead (vai 4).
- Phần đã làm (file / commit): TODO: cập nhật theo công việc thực tế.
- Điều đã hiểu được: TODO: tự điền sau khi thực hành.
- Khó khăn và cách xử lý: TODO: cập nhật theo công việc thực tế.

## NguyenQuynhTrang-2A202603477

- Vai trò: Core Pipeline Lead (vai 3).
- Phần đã làm (file / commit): Hoàn thiện `enforce_consistency` trong `src/lab25/pipeline.py`, chuẩn hoá decision/reason, loại box khi abstain và ghi `consistency_fix` khi sửa đầu ra không nhất quán. Hoàn thiện `norm1000_to_pixels` và `draw_overlay` trong `src/lab25/overlay.py`. Bổ sung `prediction_errors` và `wilson_ci` trong `src/lab25/geometry.py`, kế thừa `iou` và `box_errors` từ main của nhóm. Gán gold cho ba ảnh main bằng `annotate_boxes.py` trước khi suy luận, chạy Qwen3-VL thật để tạo `submission/predictions_main.jsonl`, nối ba trace vào `submission/raw_traces.jsonl` và tạo ba ảnh trong `submission/overlays/`. Viết mục 4 và mục 7 của `submission/report.md`; bổ sung `tests/test_core_pipeline.py` và hướng dẫn `CORE_PIPELINE.md`. Công việc được thực hiện với AI hỗ trợ code và phân tích; commit bàn giao có tiêu đề Complete Core Pipeline Lead implementation and main evaluation (tra SHA bằng git log).
- Điều đã hiểu được: Decision Accuracy và chất lượng khoanh vùng bằng chứng cần được đánh giá riêng. Lần chạy main đạt Decision Accuracy 3/3 nhưng IoU@0.5 và Strict Joint Pass chỉ đạt 1/3, mIoU 0.4014. Ca `pod_01` được APPROVE đúng nhưng model khoanh gần toàn bộ tờ giấy thay vì chữ ký, IoU chỉ 0.1387. Box hợp lệ về tọa độ và diện tích chưa bảo đảm đúng bằng chứng; Wilson CI thể hiện độ bất định lớn khi chỉ có ba ảnh. Prediction phải tái dựng được từ raw response qua converter, và trace phải giữ nguyên hash chain.
- Khó khăn và cách xử lý: Khi cập nhật main, `box_errors` trùng phần đồng đội đã triển khai; giữ bản mới của nhóm và kiểm tra lại tính tương thích. Đầu ra model có thể thiếu decision, sai kiểu, chứa box không hữu hạn hoặc box trở nên không hợp lệ sau làm tròn; kiểm tra cả trước/sau làm tròn và chuyển về ABSTAIN với lý do MISSING_EVIDENCE khi cần. Với lỗi khoanh vùng POD, giữ nguyên prediction và trace, phân tích trung thực bằng overlay và raw response thay vì sửa box để tăng điểm. Toàn bộ 41 test public/test bổ sung và 37 test release guards đã pass; ba box main tái dựng được từ trace và chuỗi 13 trace được kiểm chứng nguyên vẹn tại thời điểm chạy.
