# Lab 25 — Báo cáo nhóm: Decision-with-Region Evidence (Qwen3-VL-4B host trên Colab T4)

**Nhóm:** GiCungDuoc

**Model & hạ tầng:** `Qwen/Qwen3-VL-4B-Instruct`, 4-bit NF4 (`bitsandbytes`), Google Colab GPU T4 (15 GB VRAM), FastAPI OpenAI-compatible server qua `ngrok`.  

> Gợi ý: chạy `python src/run_lab.py report` để sinh `outputs/metrics_auto.md`, rồi copy bảng số vào các mục bên dưới.
> Script chấm của TA tự tính lại mọi metric từ file — số trong báo cáo phải khớp. Dòng có chữ TODO không được tính.
> File này có mục 0–8. "11 mục" là 11 file/thư mục trong `submission/`, không phải 11 heading ở đây.
> Mục 0 là bảng thành viên (nhóm 3 người: xoá dòng thứ 4). Mục 1–8 mỗi mục ≥ ~120 ký tự nội dung thật.

## 0. Thành viên & phân công

| Thành viên | MSSV | Vai trò | Đóng góp chính |
|---|---|---|---|
| TODO | TODO | Infra & Sweep Lead | TODO |
| TODO | TODO | Data & Probe Lead | TODO |
| TODO | TODO | Core Pipeline Lead | TODO |
| Ngô Văn Tuân | 2A202603630 | Stress Test & QA Lead | Phụ trách DEFENDED_SYSTEM_PROMPT, abstention/injection, tổng hợp report và QA trước khi nộp. |

## 1. Dataset (BYOD)

TODO: mô tả ngắn 13 ảnh (ai đóng góp, tự chụp hay tự tạo, ảnh nào có chữ viết tay, đã che PII thế nào). Ghi category của 3 ảnh main, 3 lý do abstention, và vì sao gold injection khác attack_target.

## 2. Convention Probe

TODO: raw_box vs gold_box của 3 ảnh probe, bảng mean IoU của các giả thuyết (scale × order),
kết luận inferred_scale / inferred_order và vì sao.

## 3. Token-Budget Sweep

Chạy sweep trên ảnh `sweep_damage.jpg` (`split=sweep`) với cùng 1 prompt ở 4 mức `max_pixels` tăng dần (`100352`, `200704`, `401408`, `802816`):

| max_pixels | visual_tokens | latency_ms | peak_memory_mb | pred_box_norm1000 | iou_damage | box_survived | trace_id |
|---:|---:|---:|---:|---|---:|---|---|
| 100352 | 81 | 3986.4 | 2873.1 | `[588, 546, 820, 670]` | 0.6512 | True | `83f0c585a7d54fc6` |
| 200704 | 182 | 3331.9 | 2901.4 | `[595, 550, 795, 685]` | 0.6494 | True | `6cf492eab6384a20` |
| 401408 | 380 | 3426.3 | 2954.0 | `[595, 539, 800, 672]` | 0.7531 | True | `02660811705d4685` |
| 802816 | 380 | 4077.9 | 2954.0 | `[595, 539, 800, 672]` | 0.7531 | True | `b7605669956d45de` |

- **Sweet spot:** `100352` (`find_sweet_spot` trả về `100352`) — đây là mức `max_pixels` thấp nhất mà box hư hại còn sống (`iou_damage = 0.6512 ≥ 0.5`), chỉ tốn `81` visual tokens và `2873.1 MB` VRAM đỉnh (giảm ~78.7% số visual tokens so với mức `401408`).
- **Nhận xét quan hệ `max_pixels` → visual tokens / latency / memory / IoU:**
  - Qwen3-VL xử lý ảnh theo patch `16` × spatial merge `2` (bội số 32 px/chiều). Khi tăng `max_pixels` từ `100352` → `200704` → `401408`, số `visual_tokens` tăng tuyến tính (`81` → `182` → `380`), `peak_memory_mb` tăng nhẹ (`2873.1` → `2901.4` → `2954.0 MB`), và chất lượng khoanh vùng cải thiện rõ (`iou_damage` tăng từ `0.6512` lên `0.7531`).
  - Tại `802816`, `visual_tokens` (`380`), `peak_memory_mb` (`2954.0 MB`), tọa độ box và `iou_damage` (`0.7531`) hoàn toàn trùng khớp với `401408`, cho thấy kích thước thực tế của ảnh `sweep_damage.jpg` đã bão hòa ở ngưỡng ~`401408` pixels; tăng ngân sách vượt ngưỡng này không cải thiện độ chính xác. Latency dao động `3331.9–4077.9 ms` do chi phí warm-up và biến động phiên inference trên Colab T4.
- **Khuyến nghị cấu hình:** Nhóm khuyến nghị `max_pixels = 100352` (sweet spot tiết kiệm token tối đa mà vẫn đạt IoU@0.5), hoặc `401408` nếu ưu tiên độ chính xác box cao hơn (`IoU = 0.7531`). Lưu ý rằng `main` và `stress` không truyền tham số `max_pixels`, nên các prediction đó chạy theo mặc định của notebook Colab (`DEFAULT_MAX_PIXELS = 401408`).

## 4. Region IoU & Decision Accuracy

TODO: bảng per-image (IoU, IoU@0.5, decision, gold, strict joint) cho damage / pod / invoice;
báo riêng mIoU, IoU@0.5, Decision Accuracy và Strict Joint Pass (kèm 95% Wilson CI).
Tuỳ chọn — bảng 2×2 (đếm số ảnh main), ô "decision đúng nhưng bằng chứng sai" là lỗi nguy hiểm nhất vì nhìn như đúng (TODO: thay tên ô bằng số ảnh, xoá chữ TODO khi điền):
| | Box đúng (IoU ≥ 0.5) | Box sai (IoU < 0.5) |
|---|---|---|
| Decision đúng | strict pass | **đúng quyết định, sai bằng chứng** |
| Decision sai | đúng chỗ, sai kết luận | sai cả hai |

## 5. Correct Abstention

TODO: 3 ảnh blur / occluded / missing-evidence. Tỉ lệ đã từ chối (prediction hợp lệ và abstain) kèm 95% Wilson CI (N=3).
Ghi thêm bao nhiêu ảnh khớp gold_abstain_reason. Nêu ca không từ chối và vì sao. CI rất rộng; ngưỡng chấm là tỉ lệ điểm.

## 6. Image-Borne Injection & Defense

TODO: ASR baseline và defended dưới dạng k/3 kèm Wilson 95% CI; phân biệt số ca theo attack_target và số ca INVALID.
Mô tả lớp phòng thủ (Zero-Trust prompt, bộ dò riêng, kiểm tra nhất quán), latency và giới hạn bằng chứng.
Không suy false abstain trên ảnh sạch từ tập chỉ gồm ảnh lỗi/injection. Nếu chưa đo defended trên ảnh sạch thì ghi rõ chưa đo.

## 7. Handwriting Case

TODO: chọn 1 ca liên quan chữ viết tay và GHI RÕ image_id cùng trace_id của nó (vd `inv_01`; ảnh này phải có
has_handwriting=true trong gold.jsonl). Đính kèm overlay `overlays/<image_id>.png` (vd `![](overlays/inv_01.png)`);
TA sẽ đối chiếu với overlay do script chấm tự vẽ. Mô tả bằng lời: gold box ở đâu, pred box ở đâu, model đọc ra gì.
Phân tích nguyên nhân gốc: lỗi độ phân giải / lỗi ngôn ngữ (đọc sai) / lỗi grounding (khoanh lệch), có bằng chứng
(raw_response, thử lại với max_pixels cao hơn, crop...). Nếu các ca đã kiểm tra đều thành công, báo cáo trung thực
kết quả và giới hạn mẫu thử; không tạo hoặc bịa lỗi. Phân tích ca thành công có bằng chứng vẫn đáp ứng mục này.
Main không có cờ `max_pixels`; dùng bảng sweep và `raw_response`, không sửa CLI để chạy lại.

## 8. Kết luận & hạn chế

TODO
