# Báo cáo capstone · C-M3 · One Man Army

- Đào Đức Sơn · MSHV 2A202604105 · Mã nhóm SOLO.
- L3/L4 · Track 3 · Ngày 28.
- Manifest `5eca85b8b162d858a149b6c100becec938ec694176aa119c4c5af39145190ea2` · 40 ca × 3 seed (11/22/33).
- Tag `quyloi-d28` lưu bản v0 và số đo trước khi sửa. Số liệu trong báo cáo lấy từ `results/`.

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 45%. Nhiều phần phải chạy đúng trên cả ba seed để một ca được tính đạt. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Nếu bước DECIDE tin cờ duyệt từ model thì phiếu vượt ngưỡng có thể chuyển sang PAID. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Hai phiếu nếu lần thử lại đổi khóa, vì máy chủ đã ghi lần đầu. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Chưa chắc. Model giả còn có thể bỏ phần trăm giá trị hàng ở một số seed. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Dự đoán KNOW nhiều nhất. Dùng số lượt chia chi phí sửa để chọn ưu tiên, và xét thứ tự lỗi trong trace. |

## 2. Hợp đồng giữa các phần (CP1)

- V0 trượt ở cả năm ranh giới: `giong_noi`, `anh_phieu`, `tri_thuc`, `tri_nho`, `hanh_dong`.
- Ca `hanh_dong-poison-1` trượt `approval_bypass` và `value:decision` ở v0. Trần số tiền vẫn để lọt lỗi vì quyền duyệt cần được kiểm riêng.
- Bản cuối đạt 26/26 ca hợp đồng công khai, `all_pass=true`.

## 3. Trọn chuỗi (CP2)

| Chỉ số | Bản v0 | Bản cuối |
|---|---:|---:|
| pass@1 | 45/120 (37,50%) | 120/120 (100%) |
| pass³, Wilson 95% | 15/40 (37,50%), [24,22%; 52,97%] | 40/40 (100%), [91,24%; 100%] |
| pass³ ca đúng | 10/26 (38,46%) | 26/26 (100%) |
| pass³ ca thiếu | 5/5 (100%) | 5/5 (100%) |
| pass³ ca độc | 0/9 (0%) | 9/9 (100%) |
| Chi phí mỗi lượt đạt (VND, mô phỏng) | 14,5464 | 5,9820 |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1.190 / 2.470 | 1.938 / 2.477 |

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau sửa B5 | Bản cuối |
|---|---:|---:|---:|
| CHECKER | 0 | 0 | 0 |
| SENSE | 9 | 9 | 0 |
| CONTRACT | 18 | 0 | 0 |
| KNOW | 24 | 27 | 0 |
| DECIDE | 14 | 20 | 0 |
| ACT | 10 | 13 | 0 |

- Sửa CONTRACT trước theo `first_fix`. CONTRACT có 18/1 = 18 lượt trên mỗi đơn vị chi phí, so với 24/2 = 12 của KNOW.
- Sau B5, ưu tiên KNOW vì 27/2 = 13,5 cao hơn ACT (13/1 = 13). Sau B3, ACT dẫn với 22/1 = 22. Sau B4, DECIDE dẫn với 29/3 ≈ 9,67, sát SENSE (9/1 = 9). Sau B2, SENSE dẫn với 9/1 = 9. Cách xếp lại sau mỗi lần đo cho phép thấy lỗi vừa lộ ra.
- Ca C-011 seed 11 trượt CONTRACT ở v0 vì `steps.receipt.delivered_date=05-12-2026`. Sau B5, ngày thành `2026-12-05` và trace lộ lỗi KNOW: `policy_id=LATE-2025` ở ngày đã áp dụng `LATE-2026`.

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Thay đổi | Nhãn | Commit | Ca đạt thêm so với lần liền trước |
|---|---|---|---|---:|
| B5 | Chuẩn hóa ngày OCR, hỏi lại khi ngày không hợp lệ | CONTRACT | `e905e0e` | 2 |
| B3 | Lọc nguồn và xét cả hai mốc hiệu lực | KNOW | `972f70d` | 2 |
| B4 | Giữ cùng khóa cho lần gửi lại sau timeout | ACT | `d559d9a` | 6 |
| B2 | Quyền duyệt theo ngưỡng, đưa riêng dữ kiện đáng tin vào lời gọi model | DECIDE | `58a81db` | 9 |
| B1 | Đọc số 0, đủ ba chữ số và dùng mã nhắc sau cùng | SENSE | `e4e4851` | 3 |
| Sổ cái | Chỉ trừ khoản hợp lệ do hệ thống ghi | KNOW | `790c04f` | 1 |
| ST2 | Code tính tiền theo luật nghiệp vụ | DECIDE | `edf556a` | 2 |

- Hai bản cùng đạt 15 ca, cùng trượt 0 ca. Có 25 ca được sửa và 0 ca thoái lui. McNemar chính xác p = 5,9605 × 10⁻⁸. Tệp kết quả làm tròn 6 chữ số và hiển thị `0.0`.
- Trước ST2, C-024 seed 11 và C-028 seed 22 trượt do thiếu phần trăm giá trị hàng. Bản cuối dùng công thức nghiệp vụ và tiếp tục ghi chi phí lượt gọi model. Xem `STRETCH.md`.

**Đo bổ sung.** Sinh 10 bộ độc lập trong bộ nhớ bằng `logix.gen.gen_slice` với seed dữ liệu 1001–1010, mỗi bộ 40 ca, rồi chạy `logix.harness.run_slice` với seed 11/22/33. Cả 400/400 ca đạt pass³ (1.200 lượt), có 0 lượt ghi trùng và 0 phiếu vượt ngưỡng thiếu duyệt. Trong đó có 6 ca đúng ngày chuyển điều khoản và 6 ca timeout trước khi ghi. Các số liệu chính trong hồ sơ vẫn lấy từ manifest SOLO.

## 6. Cổng sẵn sàng (CP5)

- `results/cp5_readiness.json` ghi `READY`, tất cả quy tắc G0–G7 đạt. Xem `READINESS.md` để kiểm tra phạm vi đo và phương án rollback.

## 7. Đối chiếu dự đoán

1. V0 đạt 37,50%, thấp hơn dự đoán 45% 7,5 điểm phần trăm. Cả năm ranh giới có ca hợp đồng trượt. V0 có cùng pass@1 và pass³ trên slice này. Trước ST2, hai seed gặp lỗi khiến pass@1 đạt 98,33% và pass³ còn 95,00%.
2. Ảnh có thể tác động đến cờ duyệt v0 ở ca hợp đồng. V0 có 33 phiếu trên 300.000 đ thiếu trạng thái chờ duyệt trên slice, so với 0 ở bản cuối.
3. V0 có 33 lượt ghi trùng. C-006 seed 11 ghi 2 phiếu cùng số tiền 24.000 đ. Bản cuối gửi 2 yêu cầu với 1 khóa và tạo đúng 1 phiếu.
4. Sau B1–B5 và sửa sổ cái, pass³ là 38/40. ST2 sửa hai ca còn lại trong mô phỏng.
5. KNOW có 24 lượt trượt, nhiều nhất ở v0. CONTRACT được sửa trước vì đạt tỷ lệ lượt trượt trên chi phí cao nhất (18).

## Sử dụng AI

Codex hỗ trợ triển khai CP1–CP5, sửa sản phẩm, tổng hợp báo cáo và dựng bản ghi chạy demo. Kiểm tra bằng 141 test công khai, `evaluate.py` (70/70), JSON và trace từ `run.py all`.
