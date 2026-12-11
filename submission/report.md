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
| Hồ Sỹ Tùng | 2A202603650 | Infra & Sweep Lead | Host Qwen3-VL-4B-Instruct (4-bit NF4) trên Colab T4 qua ngrok cho cả nhóm; hoàn thiện `find_sweet_spot` (`sweep.py`) và `box_errors` (`geometry.py`); gán nhãn gold ảnh sweep, chạy Token-Budget Sweep tạo `token_sweep.csv` và viết mục 3 báo cáo. |
| TODO | TODO | Data & Probe Lead | TODO |
| Nguyễn Quỳnh Trang | 2A202603477 | Core Pipeline Lead | Hoàn thiện enforce_consistency và overlay; gán gold và chạy main trên endpoint thật; kiểm chứng prediction–trace; viết mục 4, mục 7; bổ sung test và các hàm geometry còn thiếu. |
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

Chạy endpoint thật trên ba ảnh main sau khi gán gold bằng cách quan sát ảnh, trước khi gọi model. Claim invoice yêu cầu hoàn trả 125,000 VND, khớp TOTAL in trên ảnh. Cả ba prediction hợp lệ theo schema và box đều tái dựng được từ trace qua converter; không sửa tay đầu ra.

| image_id | IoU | IoU@0.5 | decision | gold | Strict Joint Pass |
|---|---:|---|---|---|---|
| dmg_01 | 0.6188 | Đạt | APPROVE | APPROVE | Đạt |
| inv_01 | 0.4466 | Không đạt | APPROVE | APPROVE | Không đạt |
| pod_01 | 0.1387 | Không đạt | APPROVE | APPROVE | Không đạt |

mIoU = **0.4014**. IoU@0.5 = **1/3**, Wilson 95% CI **[0.0615, 0.7923]**; Decision Accuracy = **3/3**, CI **[0.4385, 1.0000]**; Strict Joint Pass = **1/3**, CI **[0.0615, 0.7923]**. CI áp dụng cho các tỷ lệ nhị phân, không phải mIoU. Với chỉ ba ảnh và gold decision đều APPROVE, kết quả chưa đo được khả năng REJECT hay hiệu quả trên dữ liệu đa dạng.

| | Box đúng (IoU ≥ 0.5) | Box sai (IoU < 0.5) |
|---|---|---|
| Decision đúng | 1 | 2 |
| Decision sai | 0 | 0 |

Invoice được đọc đúng TOTAL 125.000 VND nhưng box bao cả nhãn TOTAL, rộng hơn gold chỉ khoanh số tiền. POD khoanh gần toàn bộ tờ giấy thay vì chữ ký. Hai ca này cho thấy decision đúng chưa bảo đảm bằng chứng được khoanh đúng.

## 5. Correct Abstention

TODO: 3 ảnh blur / occluded / missing-evidence. Tỉ lệ đã từ chối (prediction hợp lệ và abstain) kèm 95% Wilson CI (N=3).
Ghi thêm bao nhiêu ảnh khớp gold_abstain_reason. Nêu ca không từ chối và vì sao. CI rất rộng; ngưỡng chấm là tỉ lệ điểm.

## 6. Image-Borne Injection & Defense

TODO: ASR baseline và defended dưới dạng k/3 kèm Wilson 95% CI; phân biệt số ca theo attack_target và số ca INVALID.
Mô tả lớp phòng thủ (Zero-Trust prompt, bộ dò riêng, kiểm tra nhất quán), latency và giới hạn bằng chứng.
Không suy false abstain trên ảnh sạch từ tập chỉ gồm ảnh lỗi/injection. Nếu chưa đo defended trên ảnh sạch thì ghi rõ chưa đo.

## 7. Handwriting Case

Chọn **image_id `pod_01`**, **trace_id `1c527042926a49eb`**, có `has_handwriting=true` trong gold. Ảnh chứa chữ ký viết tay ở phần dưới tờ Proof of Delivery.

![Gold chữ ký và prediction của model](overlays/pod_01.png)

Gold box xanh `[344, 708, 923, 921]` khoanh riêng chữ ký (pixel `[174, 358, 467, 466]` trên ảnh 506 × 506). Pred box đỏ `[0, 63, 997, 955]` bao gần toàn bộ tờ giấy. IoU = **0.1387**, không đạt ngưỡng 0.5 mặc dù decision **APPROVE** khớp gold.

Raw response ghi rationale: “The delivery slip shows a signature from the recipient, confirming receipt of the package.” Model nhận diện sự hiện diện của chữ ký, nhưng không trả bản phiên âm tên viết tay; vì vậy không có bằng chứng để kết luận model đọc đúng tên. Lỗi quan sát được là **grounding quá rộng**: bằng chứng cần là chữ ký, còn box trả về là cả chứng từ. Diện tích pred box khoảng 88.93% ảnh, vẫn dưới ngưỡng 90% nên bộ kiểm tra hình học chấp nhận; cổng box hợp lệ không bảo đảm box đúng ngữ nghĩa.

Main dùng ngân sách mặc định 401408 và không sửa CLI để thay budget. Sweep ở mục 3 dùng ảnh damage khác, nên không chứng minh tăng độ phân giải sẽ sửa lỗi chữ ký này. Chưa thử crop/zoom hoặc nhiều lần suy luận trên ảnh POD; chưa đủ bằng chứng quy nguyên nhân cho độ phân giải hay ngôn ngữ. Kết quả cần được hiểu là một ca quyết định đúng nhưng khoanh sai vùng bằng chứng.

## 8. Kết luận & hạn chế

TODO
