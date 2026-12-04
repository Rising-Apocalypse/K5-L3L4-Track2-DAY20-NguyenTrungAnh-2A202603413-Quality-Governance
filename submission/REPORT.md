# Báo cáo công bố orders

Báo cáo dựa trên bằng chứng sinh bằng `run.py all` và `evaluate.py`. Dữ liệu hoàn toàn tổng hợp; mã và văn bản có hỗ trợ từ Codex.

## R1 · Chất lượng và đối soát

Nguồn số liệu: `results/quality.json` (khóa `integration`), `results/integration.json`, `results/gate.json` (`hold.order_diffs`).

Số đơn vị lỗi/mẫu số lần lượt là Q01 accuracy 32/4054 (HOLD), Q02 consistency 8/2000 (HOLD), Q03 completeness 9/4252 (QUARANTINE), Q04 validity 27/4252 (QUARANTINE), Q05 uniqueness 162/4090 (WARN), Q06 timeliness 60/4252 (PASS vì tỷ lệ đạt 98,59% vượt ngưỡng 95%). Q05 và Q06 được cấu hình WARN khi không đạt; nâng thành HOLD sẽ chặn thêm lô có replay hoặc độ trễ vượt ngân sách, dù dedup và đối soát vẫn có thể khôi phục dữ liệu đúng. Gold so theo cutoff, ngày UTC, vùng và tiền tệ để phát hiện sai lệch giữa các nhóm mà tổng toàn lô có thể che khuất, đồng thời kiểm chênh lệch từng đơn. Ca hold cho O-1042 có Silver 240.000 VND nhưng candidate 480.000 VND, nên giữ nguyên con trỏ `gold-prev`. Trong tích hợp, harness cách ly 107 bản ghi, loại 150 replay, khôi phục Silver rồi công bố 1.630 đơn paid với 358.429.000 VND trên 42 nhóm; quyết định này không đồng nghĩa đầu vào ban đầu đạt mọi rule.

## R2 · Nguồn đối chứng

Nguồn số liệu: `results/quarantine.jsonl`, `data/integration/order_events.jsonl`, `data/integration/payments_ledger.csv`.

Dòng Q01 có ingest_id `orders:0:816`, raw_ref `order_events.jsonl#L817`, chỉ đến O-00141/source_seq 2. Giá trị nhận là 261.500 VND với status `paid`, nên đúng kiểu số nguyên không âm và đúng miền của Q04, nhưng ledger cùng khóa ghi 261.000 VND: sai 500 VND nên Q01 bắt được. Validity chỉ xác nhận dạng và miền giá trị, không chứng minh nghiệp vụ đã ghi đúng. Hệ thật cần ledger thanh toán có thẩm quyền, cùng khóa và phiên bản sự kiện, có kiểm soát cutoff và xử lý trường hợp thiếu đối chứng; không được coi thiếu hàng ledger là đạt.

## R3 · Hợp đồng và RACI

Nguồn số liệu: `results/ci/results.xml`, `results/ci/summary.json`, `contracts/ownership.yaml`.

Ba ca lần lượt BLOCK/BREAKING_REQUIRES_MAJOR, BLOCK/MISSING_CONSUMER_APPROVAL và PASS/MIGRATION_VERIFIED; hai ca bị chặn có fixture_check SKIPPED, ca cuối chạy fixture và PASS. Đổi `status` sang `order_status` vừa mất cột cũ vừa thêm cột bắt buộc, nên candidate cần major 2.0.0 cùng migration và phê duyệt khớp phiên bản, SHA-256 candidate. Theo ownership đã cấp, dòng RACI là orders_owner=A; orders_steward và platform_custodian=R; privacy_officer và ba consumer=C, chỉ có một A. Ba consumer phải duyệt là revenue_dashboard, cancel_training_set và orders_agent; không lấy registry phê duyệt từ head PR. Đề xuất giữ hai cột trong một giai đoạn chuyển đổi có kiểm chứng việc di chuyển của cả ba consumer; số ngày cụ thể cần owner thống nhất với consumer trước khi gỡ cột cũ, hiện chưa được quyết định. S2 chưa triển khai nên không có bằng chứng datacontract-cli độc lập.

## R4 · Lineage và độ phủ

Nguồn số liệu: `results/lineage/deck/events.jsonl`, `results/lineage/deck/impact.json`, `results/lineage/full/impact.json`.

Run ID của `normalize_orders` là `7924f02e-8cad-5692-bb04-7b3993fccb16`, xuất hiện trong cặp START/COMPLETE và `_ol_run_id` của hàng Silver trong `results/gate.json`. Đường phụ thuộc là `source.orders/status → bronze.order_events/after.status → silver.orders/status → serving.orders_agent/order_status`. Deck quan sát 2/3 cạnh: tác động từ Bronze tới view được xác nhận, còn từ source tới view chỉ là POSSIBLE_IMPACT vì thiếu cạnh source→Bronze. Cần cặp sự kiện START rồi COMPLETE của job ingest thuộc đúng batch, trong đó output Bronze có columnLineage trỏ tới source.status, để xác nhận cạnh thiếu. Full có độ phủ 3/3 và xác nhận toàn đường; START đơn lẻ, FAIL hay run ngoài batch không được dùng để khẳng định thành công.

## R5 · Quyền đọc và lưu giữ

Nguồn số liệu: `results/audit.jsonl`, `results/access.json`, `results/pii.json`, `docs/POLICY.md`, `docs/LEGAL_NOTES.md`.

Request `req-01` được ALLOW_REGION ở NORTH, trả một hàng qua một truy vấn; `req-03` từ agent NORTH yêu cầu SOUTH bị REGION_DENIED, trả 0 hàng và không chạy SQL, mỗi request đều có audit riêng. Detector trên fixture công khai có TP=78, FP=0, FN=0, precision=recall=1; kết quả này không chứng minh nhận dạng được mọi tên người hay định dạng ngoài mẫu. Nhãn hợp đồng đã cấp trong POLICY bảo vệ full_name, email, phone, national_id ngay cả khi detector bỏ sót; customer_id vẫn liên kết với người, còn email che và mã đơn không tự động trở thành dữ liệu khử nhận dạng theo Điều 2 khoản 1, 11 của [Luật 91/2025/QH15](https://congbao.cdnchinhphu.vn/CongBaoCP/VanBan/2025/6/45578/57730-1-2025971-97291-2025-qh15.pdf). View giới hạn projection, vùng và che dữ liệu, nhưng chưa thay thế kiểm soát quyền trên tệp nguồn; Điều 3 khoản 2–4 của Luật và Điều 3, Điều 9 khoản 2 điểm b–c của [Nghị định 356/2025/NĐ-CP](https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/01/356-nd.signed.pdf) là các mục cần đối chiếu cùng Legal về mục đích, phạm vi và bảo vệ dữ liệu. Tài liệu lab đề xuất quarantine tối đa 30 ngày để đối soát/phát lại, xóa sớm khi hoàn thành mục đích; đây là đề xuất vận hành cần owner và Legal xác nhận, không phải thời hạn pháp luật mặc định hay chính sách đã được triển khai trong core. Cần hỏi Legal về căn cứ xử lý, ngoại lệ lưu giữ, legal hold và phân biệt quarantine nghiệp vụ với hồ sơ vi phạm trước khi áp dụng trên dữ liệu thật.
