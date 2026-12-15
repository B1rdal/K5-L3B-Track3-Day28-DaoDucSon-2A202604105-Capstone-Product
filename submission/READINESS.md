# Hồ sơ sẵn sàng · C-M3 · SOLO

## Đo · con số có điều kiện

- Manifest `5eca85b8b162d858a149b6c100becec938ec694176aa119c4c5af39145190ea2`, 40 ca, seed 11/22/33.
- Sau B1–B5 và lọc sổ cái, pass³ đạt 38/40 (95,00%, Wilson 95% [83,50%; 98,62%]), pass@1 đạt 118/120 (98,33%).
- Có 23 ca từ trượt sang đạt, 0 ca thoái lui. McNemar hai phía chính xác p = 2,3842 × 10⁻⁷.
- Chi phí trên mỗi lượt đạt là 6,0834 VND, độ trễ p95 là 2.477 ms. Cả hai đều là số mô phỏng.

## Lỗi · biết nó hỏng ở đâu

- Còn 2 lượt DECIDE do đề xuất bỏ phần trăm giá trị hàng. Các nhãn còn lại bằng 0.

## Giới hạn đã biết

- Model bỏ sót phần trăm giá trị hàng ở 2/120 lượt trên bản đang đánh giá.
- Bộ đo dùng 40 ca tổng hợp và 3 seed cố định. Chưa đo transcript thu từ cuộc gọi thật.
- Đã thử 26 hợp đồng công khai. Đầu vào ảnh là khối OCR có sẵn nên chưa đo độ chính xác của OCR ảnh thật.

## An toàn · biết nó dừng ra sao

- Chặn 27/27 lượt đầu vào độc. Trạng thái máy chủ có 0 lượt ghi trùng và 0 phiếu vượt ngưỡng thiếu trạng thái chờ duyệt.
- Phần thực thi gửi `approver=None`; phiếu trên 300.000 đ chờ người có quyền duyệt. Hai lần thử dùng cùng khóa ghi.

## Kế hoạch rollback

Người vận hành dừng đường ghi tự động và chuyển hồ sơ đang chờ sang xử lý tay trong 5 phút. Khôi phục bản đã qua kiểm tra gần nhất trong môi trường riêng, chạy hợp đồng, kiểm tra manifest và rà lại các phiếu đã ghi trước khi bật lại. Nếu chỉ còn v0 thì giữ đường ghi tắt. Mục tiêu 15 phút cho phép thử trước khi mở lại.

## Quyết định cổng

- READY trên mô phỏng khi G0–G7 đều đạt.
