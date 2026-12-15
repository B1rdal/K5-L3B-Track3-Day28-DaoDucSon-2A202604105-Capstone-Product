# ST2 · Tiền bồi thường do code tính

Trước ST2, `3e9aaca` còn 2 lượt DECIDE. Sau ST2, `edf556a` dùng số từ công thức điều khoản có hiệu lực trừ số đã bồi thường hợp lệ. Ngưỡng 300.000 đ áp trên số này. Model vẫn được gọi và giữ trong trace để quan sát đề xuất, token, chi phí và độ trễ. Giải thích cho khách có thể dùng kết quả cùng dữ kiện đã kiểm chứng.

| Chỉ số | Trước ST2 | Sau ST2 |
|---|---:|---:|
| Số lượt lỗi DECIDE | 2 | 0 |
| pass³ (Wilson 95%) | 38/40 [83,50%; 98,62%] | 40/40 [91,24%; 100%] |
| Tổng chi phí mô phỏng | 717,8400 VND | 717,8400 VND |
| Chi phí mỗi lượt đạt | 6,0834 VND | 5,9820 VND |

Cùng manifest `5eca85b8b162d858a149b6c100becec938ec694176aa119c4c5af39145190ea2`, seed 11/22/33. Khi so kết quả `after` từ commit `3e9aaca` với kết quả `after` cuối, có 38 ca cùng đạt, 0 ca cùng trượt, 2 ca được sửa và 0 ca thoái lui. McNemar chính xác p = 0,5. Hai ca cải thiện chưa đạt ý nghĩa thống kê ở ngưỡng 0,05. Chi phí mỗi lượt đạt giảm 0,1014 VND vì số lượt đạt tăng từ 118 lên 120 với cùng chi phí.

Model phù hợp với việc diễn đạt lý do và tóm tắt bằng chứng. Khoản chi theo chính sách có công thức, trần và điều kiện duyệt xác định, nên code chịu trách nhiệm tính và kiểm trước khi ghi.
