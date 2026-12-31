# wp2065: ĐÃ DỪNG CỨNG, đặc tả KHÔNG được approve

Hồ sơ lưu trữ của packet `wp2065` (Issue #2065). **Không revision nào ở đây được duyệt.** Đừng cấp lease, đừng thi công theo các tệp này.

- Đặc tả r1, r2, r3 đều nhận `changes_requested` ở ba lượt review (agy, họ Gemini).
- Lớp `acceptance-observation` tới lần tính thứ 5 nên packet dừng cứng theo `ADR-0069` Q4 mục 3. Sổ tách: issuecomment-8239101230 trên #2065.
- Packet kế nhiệm: Issue #2195. Đặc tả còn hiệu lực, nếu có, nằm ở đó.
- Phép nghiệm thu `ops/specs/wp2065/r3/nghiem_thu.py gian` báo đạt cả khi thứ nó canh bị gỡ (finding F02 lượt 3): không dùng số của nó làm bằng chứng.

| revision | sha256 đặc tả | verdict |
|---|---|---|
| r1 | `9685658f0d8596caa06b4f989afbbdcfb0d6755c03e2489af4899da33eaebfd1` | `ops/reviews/wp2065-r1-spec-review-1-antigravity/` |
| r2 | `fbac063933b004624e7b4878f8ffcb857a82d919d9f7838afa71ec570ca6ed11` | `ops/reviews/wp2065-r2-spec-review-2-antigravity/` |
| r3 | `cb0b4bfeefdd77c8c1e8ac742186ab4ea0a6d350ffd2a49800a75705dfaa643e` | `ops/reviews/wp2065-r3-spec-review-3-antigravity/` |

**Chỗ đã che.** Verdict lượt 3: tên người dùng Windows ở 3 dòng (43, 74, 75) đổi thành `<nguoi-dung>`. Không sửa gì khác.
Băm bản gốc `5902e4cbf3dd88f7b71631c8b3118f96d23198ed8539ef65ca6baa88b1cbce3c`; băm bản đã che `db18fdc0121990cee04ac3134ddce95fe107dfffda924bac574948d71f5a4bcf`.
Các tệp còn lại không sửa nội dung. Git đổi xuống dòng CRLF của các tệp `run.json` thành LF; băm bản gốc trên máy đo của lượt 2 là
`21d7f2349a20230ec57e7c393a2c6a97e18d3aa38b29f30f8d9b31539a1fa80b`, của lượt 3 là `19c9b13d3493613a69e09f78004925213f96b5e07518addd924af10ca2896161`.
