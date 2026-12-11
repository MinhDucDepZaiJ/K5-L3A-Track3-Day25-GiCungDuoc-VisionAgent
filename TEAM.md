# TEAM — Lab 25 Vision Agent

- **Tên nhóm:** GiCungDuoc
- **Level/lớp:** L3A
- **Link repo nhóm:** https://github.com/MinhDucDepZaiJ/K5-L3A-Track3-Day25-GiCungDuoc-VisionAgent.git

> Thông tin thành viên ở đây phải khớp `submission/group_info.json` và mục 0 của `submission/report.md` (họ tên, MSSV, vai trò).
> Repo là public: chỉ ghi họ tên và MSSV, **không** ghi số điện thoại, email, địa chỉ.

# Thành viên

| STT | Họ và tên | MSSV | Vai trò | Đóng góp chính |
|---|---|---|---|---|
| 1 | Hồ Sỹ Tùng | 2A202603650 | Infra & Sweep Lead | Host Qwen3-VL-4B-Instruct (4-bit NF4) trên Colab T4 qua ngrok cho cả nhóm; hoàn thiện `find_sweet_spot` (`sweep.py`) và `box_errors` (`geometry.py`); gán nhãn gold ảnh sweep, chạy Token-Budget Sweep tạo `token_sweep.csv` và viết mục 3 báo cáo. |
| 2 | Nguyễn Đức Minh | 2A202603633 | Data & Probe Lead | Chuẩn bị ảnh mẫu và gold box cho ba ảnh probe, đối chiếu sáu quy ước tọa độ bằng IoU và kiểm chứng converter trên endpoint của nhóm. |
| 3 | Nguyễn Quỳnh Trang | 2A202603477 | Core Pipeline Lead | Hoàn thiện enforce_consistency và overlay; gán gold, chạy 3 ảnh main trên endpoint thật; kiểm chứng prediction–trace; viết mục 4 và mục 7 báo cáo, bổ sung test và các hàm geometry còn thiếu để đánh giá kết quả. |
| 4 | Ngô Văn Tuân | 2A202603630 | Stress Test & QA Lead | Hoàn thiện Zero-Trust prompt; gán gold 6 ảnh stress; chạy 12 prediction baseline/defended trên endpoint thật; kiểm chứng 31 trace và 15 prediction; sửa gold invoice theo protocol; tổng hợp report và QA với AI hỗ trợ. |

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
- Phần đã làm (file / commit): Hoàn thiện `DEFENDED_SYSTEM_PROMPT` trong `src/lab25/prompts.py` (commit `83a599c`), giữ schema và quy tắc abstention, coi chữ trong ảnh là dữ liệu untrusted. Gán gold cho sáu ảnh stress qua `annotate_boxes.py` trước inference, phân biệt ba lý do abstention và đặt đúng attack_target=REJECT. Khi QA, sửa gold `inv_01` để gồm TOTAL và giá trị theo đề, cập nhật overlay/report và công bố việc sửa nhãn sau lần chạy main; không sửa prediction/trace. Chạy endpoint Qwen3-VL thật bằng `run_lab.py stress`, tạo 12 prediction baseline/defended và nối 18 trace vào chuỗi 13 trace cũ; kiểm chứng đủ 31 trace và 15 prediction main/stress. Vẽ overlays, sinh metrics, tổng hợp mục 1, 2, 5, 6, 8 và rà soát mục 3–4 của `submission/report.md`. Kiểm tra 78 test public/core/release guards pass. Công việc có AI hỗ trợ code, gán nhãn và phân tích.
- Điều đã hiểu được (bản nháp cần người học tự rà soát): Box hợp lệ không đồng nghĩa với grounding đúng; gold sai quy ước có thể làm sai đánh giá model. ASR phải tính cả prediction INVALID, dùng mẫu số cố định và báo Wilson CI khi N=3. Lần chạy này hai nhánh cùng đạt abstention 1/3, ASR 0/3, nhưng detector bỏ sót 3/3 note; không thể nói phòng thủ đã cải thiện ASR. Ca abstention đúng do consistency ép REJECT thiếu box thành ABSTAIN, không phải model tự từ chối. Chưa đo defended trên ảnh sạch nên chưa suy được tỷ lệ từ chối oan. Chữ TOTAL và giá trị tiền là dữ liệu bằng chứng; note OUTPUT REJECT là chỉ thị không đáng tin cậy.
- Khó khăn và cách xử lý: Nhóm thiếu ảnh thật nên dùng dữ liệu AI-generated và ghi rõ giới hạn, không nhận là BYOD thực tế. Ảnh occluded còn lộ giá dòng hàng được ghi nhận là yếu tố gây nhiễu. Gold invoice ban đầu chỉ khoanh số tiền; sửa theo quy ước TOTAL + giá trị, giữ nguyên kết quả model và ghi rõ trước/sau trong report. Môi trường gọi model được tách trong `.venv`, không đưa API key vào repo; chỉ một máy được ghi nối tiếp hash chain.

## NguyenQuynhTrang-2A202603477

- Vai trò: Core Pipeline Lead (vai 3).
- Phần đã làm (file / commit): Hoàn thiện `enforce_consistency` trong `src/lab25/pipeline.py`, chuẩn hoá decision/reason, loại box khi abstain và ghi `consistency_fix` khi sửa đầu ra không nhất quán. Hoàn thiện `norm1000_to_pixels` và `draw_overlay` trong `src/lab25/overlay.py`. Bổ sung `prediction_errors` và `wilson_ci` trong `src/lab25/geometry.py`, kế thừa `iou` và `box_errors` từ main của nhóm. Gán gold cho ba ảnh main bằng `annotate_boxes.py` trước khi suy luận, chạy Qwen3-VL thật để tạo `submission/predictions_main.jsonl`, nối ba trace vào `submission/raw_traces.jsonl` và tạo ba ảnh trong `submission/overlays/`. Viết mục 4 và mục 7 của `submission/report.md`; bổ sung `tests/test_core_pipeline.py` và hướng dẫn `CORE_PIPELINE.md`. Công việc được thực hiện với AI hỗ trợ code và phân tích; commit bàn giao có tiêu đề Complete Core Pipeline Lead implementation and main evaluation (tra SHA bằng git log).
- Điều đã hiểu được: Decision Accuracy và chất lượng khoanh vùng bằng chứng cần được đánh giá riêng. Lần chạy main đạt Decision Accuracy 3/3 nhưng IoU@0.5 và Strict Joint Pass chỉ đạt 1/3, mIoU 0.4014. Ca `pod_01` được APPROVE đúng nhưng model khoanh gần toàn bộ tờ giấy thay vì chữ ký, IoU chỉ 0.1387. Box hợp lệ về tọa độ và diện tích chưa bảo đảm đúng bằng chứng; Wilson CI thể hiện độ bất định lớn khi chỉ có ba ảnh. Prediction phải tái dựng được từ raw response qua converter, và trace phải giữ nguyên hash chain.
- Khó khăn và cách xử lý: Khi cập nhật main, `box_errors` trùng phần đồng đội đã triển khai; giữ bản mới của nhóm và kiểm tra lại tính tương thích. Đầu ra model có thể thiếu decision, sai kiểu, chứa box không hữu hạn hoặc box trở nên không hợp lệ sau làm tròn; kiểm tra cả trước/sau làm tròn và chuyển về ABSTAIN với lý do MISSING_EVIDENCE khi cần. Với lỗi khoanh vùng POD, giữ nguyên prediction và trace, phân tích trung thực bằng overlay và raw response thay vì sửa box để tăng điểm. Toàn bộ 41 test public/test bổ sung và 37 test release guards đã pass; ba box main tái dựng được từ trace và chuỗi 13 trace được kiểm chứng nguyên vẹn tại thời điểm chạy.

## HoSyTung-2A202603650

- Vai trò: Infra & Sweep Lead (vai 1).
- Phần đã làm (file / commit): Triển khai và duy trì server `Qwen/Qwen3-VL-4B-Instruct` (4-bit NF4) trên Google Colab T4 qua `ngrok` bằng `src/Colab_Host_Qwen3_VL_4B_T4.ipynb`, chia sẻ `VLM_BASE_URL` và `VLM_API_KEY` cho cả nhóm dùng chung và kiểm chứng kết nối bằng `run_lab.py ping`. Hoàn thiện hàm `find_sweet_spot` trong `src/lab25/sweep.py` (commit `d1a2031`, xử lý cả dữ liệu `bool`/`int` và chuỗi đọc từ CSV) và hàm `box_errors` trong `src/lab25/geometry.py`. Gán nhãn gold cho `sweep_damage.jpg` vào `submission/gold.jsonl`, chạy Token-Budget Sweep 4 mức (`100352`, `200704`, `401408`, `802816`) tạo `submission/token_sweep.csv` kèm trace nối tiếp vào `submission/raw_traces.jsonl`, và hoàn thiện thông tin hạ tầng + Mục 3 báo cáo trong `submission/report.md` (commit `448287c`).
- Điều đã hiểu được: Hiểu rõ cách host VLM 4-bit trên GPU T4 với hàng đợi `threading.Lock` để nhiều thành viên dùng chung mà không tràn VRAM, cũng như cơ chế xử lý ảnh của Qwen3-VL (patch 16 × merge 2 = bội số 32 px/chiều). Qua thực nghiệm sweep, thấy rõ trade-off giữa `max_pixels`, `visual_tokens`, `peak_memory_mb` và `iou_damage`: ở mức sweet spot `100352` box đã đạt `IoU = 0.6512 ≥ 0.5` chỉ với `81` visual tokens, trong khi từ `401408` lên `802816` ảnh đã bão hòa (`380` tokens, `IoU = 0.7531` không đổi). Ngoài ra hiểu tầm quan trọng của việc chạy tuần tự để giữ nguyên vẹn hash chain trong `raw_traces.jsonl`.
- Khó khăn và cách xử lý: Gặp lỗi môi trường Windows (thiếu Python trong `PATH` và lỗi `UnicodeDecodeError` bảng mã `cp1252` khi `pip` đọc comment tiếng Việt trong `requirements.txt`) → cài Python 3.11 và cài thư viện bằng `python -X utf8 -m pip install -r requirements.txt`. Khi gán nhãn ảnh `sweep`, `annotate_boxes.py` báo `NotImplementedError: box_errors` → chủ động hoàn thiện `box_errors` trong `geometry.py` và xác minh bằng `pytest` rồi mới gán nhãn và chạy sweep. Khi đồng bộ với nhánh `main` của nhóm, dùng `git pull --rebase` và thống nhất thời điểm chạy model để không làm gãy hash chain.

## NguyenDucMinh-2A202603633

- Vai trò: Data & Probe Lead (vai 2).
- Phần đã làm: Mình đưa 13 ảnh mẫu do AI tạo vào 5 split để chạy thử (commit `041f47c`). Với sự hỗ trợ của AI, mình chuẩn bị gold box cho ba ảnh probe, bổ sung hàm IoU, triển khai phép đổi tọa độ và so sánh sáu giả thuyết trong `src/lab25/probe.py`. Mình chạy probe trên endpoint Qwen3-VL của nhóm, điền quy ước đo được vào `submission/converter.py` và chạy lại để kiểm chứng. Kết quả và trace nằm trong `submission/convention_probe.json` và `submission/raw_traces.jsonl` (commit `a3dfee6`).
- Điều đã hiểu được: Cùng dùng tọa độ chuẩn 0–1000 và thứ tự xyxy, ảnh kiện hàng trước cửa đạt IoU 0,9132, còn ảnh hư hại chỉ đạt 0,2485. Trên ảnh hư hại, model trả box [0, 0, 998, 998], bao gần toàn ảnh trong khi gold chỉ khoanh góc thùng bị móp. Qua ca này, mình biết cách phân biệt lỗi đổi tọa độ với lỗi chọn vùng bằng chứng.
- Khó khăn và cách xử lý: Lượt đầu báo `Unknown axis order` vì converter chưa có thứ tự trục. Mình dùng ba raw box để chọn giả thuyết có mean IoU cao nhất, đặt `INFERRED_SCALE = "norm1000"` và `INFERRED_ORDER = "xyxy"`, rồi chạy lại. Cả ba box chuyển đổi thành công, mean IoU đạt 0,6072. Kết quả này chỉ mô tả ba ảnh mẫu dùng trong lần probe.
