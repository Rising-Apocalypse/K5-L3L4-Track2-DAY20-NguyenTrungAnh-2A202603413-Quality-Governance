# Phản tư kỹ thuật

Ghi nhận quá trình triển khai có hỗ trợ AI; người nộp cần tự rà soát và giải thích được mã trước khi nộp.

| Nội dung | Ghi nhận |
|---|---|
| Một quyết định kỹ thuật đã đổi sau phép kiểm. Ghi tên phép kiểm và thay đổi. | Kiểm tra ban đầu bằng check_setup.py phát hiện thiếu .venv và Python hệ thống 3.15.2 ngoài phạm vi hỗ trợ. Đã chuyển sang .venv Python 3.12.16 và uv 0.13.10 với dependency từ lock, giữ nguyên pyproject.toml và các tệp frozen. Lượt test chức năng đầu tiên sau triển khai đạt 88 passed, không có thay đổi thuật toán sau một test thất bại để báo cáo. |
| Một giới hạn còn lại và tình huống ảnh hưởng đến kết quả. | Detector chỉ bao phủ email, số di động và CCCD theo mẫu lab; tên người hoặc định dạng ngoài mẫu có thể bị bỏ sót. Vì vậy nhãn theo ý nghĩa cột và projection vẫn cần thiết. Stretch S1–S14 chưa triển khai; chưa kiểm chứng tích hợp GX, OPA hay Marquez thật. Thời gian migration và retention cần owner/Legal xác nhận. |
| Mức dùng AI theo RULES, công cụ và phần đã dùng nếu có, cùng cách tự kiểm. | Codex được dùng để đọc đặc tả, sinh mã CP1–CP5, SQL, bước CI và văn bản CP6, thiết lập môi trường và chạy kiểm tra. Bằng chứng được sinh bởi run.py all và evaluate.py. Bộ test công khai đạt 88 passed, 26 skipped, 2 deselected; điểm D tham khảo 85/85. Đã kiểm tra manifest frozen và các điều kiện nộp bằng labkit và submit-check; chưa có đánh giá độc lập của người học hay điểm J của giảng viên. |
