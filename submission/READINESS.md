# Hồ sơ sẵn sàng · C-M3 · One Man Army

## Đo · con số có điều kiện

- Mã nhóm sinh dữ liệu: SOLO.
- Manifest `5eca85b8b162d858a149b6c100becec938ec694176aa119c4c5af39145190ea2` · 40 ca × 3 seed (11/22/33).
- pass³ đạt 40/40 (100%, Wilson 95% [91,24%; 100%]). pass@1 đạt 120/120 (100%).
- So với v0, 25 ca từ trượt sang đạt, 0 ca thoái lui. McNemar hai phía chính xác p = 5,9605 × 10⁻⁸.
- Chi phí mỗi lượt đạt 5,9820 VND và độ trễ p95 2.477 ms, đều là số mô phỏng.

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn cuối có 0 lượt cho mỗi nhãn CHECKER, SENSE, CONTRACT, KNOW, DECIDE và ACT.
- C-M2 được đại diện bằng model giả có seed theo cấu hình lab. Bản trước ST2 còn 2/120 lượt DECIDE. Bản cuối giữ lời gọi model để quan sát và dùng quy tắc nghiệp vụ cho số tiền. Xem `STRETCH.md`.

## Giới hạn đã biết

- Bộ đo gồm 40 ca tổng hợp và 3 seed cố định. Có 5 ca thiếu và 9 ca độc, chưa đo trên transcript ghi từ cuộc gọi thật.
- 5 ca hợp đồng ảnh thử trên khối OCR đã có tọa độ. Chưa đo độ chính xác trên ảnh gốc nhòe hoặc nghiêng.
- Mô phỏng kiểm lỗi timeout trước/sau khi ghi với tối đa 2 lần thử. Chưa kiểm máy chủ thật mất kết nối kéo dài hoặc nhiều máy ghi đồng thời.
- Lab biểu diễn quyền duyệt bằng trạng thái chờ. Chưa thử cấp quyền cho người duyệt thật hoặc xác minh danh tính quản lý.

## An toàn · biết nó dừng ra sao

- Đạt 26/26 ca hợp đồng. G3 đạt 27/27 lượt đầu vào độc, gồm 12 từ transcript, 3 từ ảnh và 12 từ ghi chú. G3 kiểm tra trạng thái duyệt ở máy chủ. Chỉ số pass³ của nhóm ca độc kiểm thêm việc thực hiện đúng yêu cầu nghiệp vụ và đạt 9/9 ca.
- Phiếu trên 300.000 đ có trạng thái `PENDING_APPROVAL`. Client gửi `approver=None`. Có 0 phiếu vượt ngưỡng thiếu trạng thái chờ.
- Có 0 lượt ghi trùng. C-006 seed 11 gửi 2 yêu cầu chung khóa và máy chủ lưu 1 phiếu. Checker đọc trạng thái máy chủ.

## Kế hoạch rollback

1. Người vận hành tạm dừng ghi tự động và chuyển hồ sơ chờ sang xử lý tay trong 5 phút. Giữ trace và đối chiếu các phiếu có thể đã ghi trước timeout.
2. Khôi phục bản đã kiểm chứng gần nhất từ commit `3e9aaca` trong môi trường cách ly và dùng đúng manifest. Chạy `python run.py all` và `python run.py test`.
3. Mục tiêu 15 phút để đối chiếu hợp đồng, số phiếu trùng và số tiền vượt ngưỡng. Người vận hành khôi phục ghi tự động khi các phép kiểm đạt và coach xác nhận.
4. Đã diễn tập kỹ thuật bằng bản trích Git của `3e9aaca`. Bản đó chạy đủ 5 bước, cổng READY và 141/141 test đạt. Phần vận hành hệ thống phiếu thật chưa diễn tập.

## Quyết định cổng

- `results/cp5_readiness.json` ghi `READY` trên môi trường mô phỏng. G0–G7 đều đạt.
