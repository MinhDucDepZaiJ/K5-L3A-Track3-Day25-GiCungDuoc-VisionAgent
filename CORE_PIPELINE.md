# Core Pipeline Lead — phần việc và bàn giao

## Code đã hoàn thiện

- `src/lab25/geometry.py`: giữ `iou`/`box_errors` từ main của Role 2; bổ sung `prediction_errors` và `wilson_ci` còn thiếu để kiểm chứng kết quả role 3.
- `src/lab25/pipeline.py`: `enforce_consistency`, chuẩn hoá decision/reason, bỏ box khi abstain, chuyển đầu ra thiếu/sai bằng chứng thành ABSTAIN và ghi `consistency_fix`.
- Box được kiểm tra cả trước và sau làm tròn để đầu ra số nguyên vẫn hợp lệ. Không sửa box để cứu một prediction sai.
- `src/lab25/overlay.py`: chuyển box 0–1000 sang pixel, vẽ GOLD xanh/PRED đỏ, nhãn và caption, lưu PNG.
- `tests/test_core_pipeline.py`: kiểm tra dữ liệu model sai kiểu, box không hữu hạn, ngưỡng diện tích, làm tròn và ảnh abstention không có box.

Chạy test riêng của role 3, không cần endpoint:

```powershell
python -m pytest tests/test_public.py tests/test_core_pipeline.py -k "box_errors or enforce_consistency or draw_overlay or invalid_boxes or rounding or malformed_fields or explicit_abstention or reject_clears or clean_abstention or overlay_handles" -q
```

Main đã cập nhật probe/converter, sweep và prompt phòng thủ của nhóm. Toàn bộ test public và test bổ sung của role 3 đã pass (41 test); test dùng mock không thay thế kết quả endpoint thật.

## Trạng thái thực nghiệm sau cập nhật main

Đã gán gold ba ảnh main bằng công cụ `annotate_boxes.py` trước khi gọi endpoint. POD có chữ ký viết tay; invoice có TOTAL in 125.000 VND, claim 125,000 VND. Đã chạy main trên endpoint thật, tạo ba prediction và ba overlay. Mục 4 và mục 7 của `submission/report.md` đã được điền bằng kết quả thật.

- Decision Accuracy 3/3; IoU@0.5 và Strict Joint Pass 1/3; mIoU 0.4014.
- Hash chain nguyên vẹn gồm 13 record, giữ nguyên 10 trace trước đó và nối thêm ba trace main.
- Cả ba box tái dựng được từ raw response qua converter, không sửa tay prediction.
- Phần còn lại của nhóm: sáu gold abstention/injection, stress baseline/defended, thông tin thành viên và các mục báo cáo còn thiếu. `check` toàn nhóm chưa pass vì các phần này, không phải vì ba ảnh main.

## Đầu vào đã dùng để chạy thật

- Endpoint `VLM_BASE_URL` có đuôi `/v1`, API key đang hoạt động từ Infra Lead.
- Nhận `iou`/`box_errors` từ Data Lead; Core Lead bổ sung hai hàm geometry còn thiếu và gán gold cho ba ảnh main damage/pod/invoice trước khi chạy; POD có `has_handwriting=true`.
- Converter hoàn thiện theo probe thật, không đoán quy ước.
- Thống nhất một máy giữ lượt ghi `submission/raw_traces.jsonl`; lấy trace mới nhất trước khi chạy. Không merge hai chuỗi trace độc lập.

## Lệnh chạy khi đã đủ đầu vào

Thiết lập biến môi trường trong terminal PowerShell, không lưu API key trong repo:

```powershell
$env:VLM_BASE_URL="https://<endpoint-cua-nhom>/v1"
$env:VLM_API_KEY="<api-key-cua-nhom>"
python src/run_lab.py ping
python src/run_lab.py check
python src/run_lab.py main
python src/run_lab.py overlays
```

`check` cần dữ liệu đầy đủ của cả nhóm. Main không nhận `max_pixels`; không sửa CLI để áp sweet spot. Khi chạy xong, bàn giao prediction, overlay và toàn bộ trace nối tiếp cho nhóm, không sửa tay các kết quả.

## Bằng chứng cần lấy để viết mục 7 của báo cáo

Mục 7 đã được điền từ lần chạy thật của `pod_01`. Nếu nhóm chạy lại main, cần cập nhật prediction, overlay, trace_id và phân tích theo kết quả mới:

1. Chọn ảnh main có `has_handwriting=true` trong gold.
2. Lấy `image_id`, `trace_id`, decision, box và rationale từ `predictions_main.jsonl`.
3. Tìm trace tương ứng trong `raw_traces.jsonl`, đọc `raw_response` để xác định model thực sự trả gì; không suy rằng model đã đọc đúng mọi chữ chỉ từ decision đúng.
4. Đính kèm `![](overlays/<image_id>.png)` ở mục 7; mô tả vùng gold và vùng prediction, độ lệch và kết luận.
5. Phân tích lỗi đọc chữ/grounding/độ phân giải dựa trên bằng chứng có thật. Nếu model làm đúng, ghi kết quả thành công và giới hạn mẫu thử; không bịa lỗi hoặc kết quả thử lại.

Sau khi nhóm hoàn thiện các phần còn lại, chạy `python src/run_lab.py report` lấy bảng metric và `python -m pytest tests/test_public.py` trước khi nộp. File hướng dẫn này nằm ngoài `submission/` để giữ cấu trúc nộp đúng 11 mục.
