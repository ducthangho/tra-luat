# Số đo của executor trên T 9f4bc029b938f9af412dcadb9dd81f173198e1cb (Linux, lời khai)

- B hợp lệ: `do_nen.py` rc 0 (15 phần); `tung_ca.py … nen` 9/9; bản vá áp được, SHA-256 tệp kết quả 90d8801a80859fd882c07f117878d79e6e09eae32cd5f76360aa3995819c4d48.
- A1: `do_t56.py <B> <T>` DO_T56 13/13. A2: DOT_BIEN_T56 1 (0, 0). `tung_ca.py` trên T: 9/9.
- A4: SO_NHAT_KY 500 ca, qua o T 498, lech=[], do o ca hai=[], rc 0.
  Lượt đo A4 đầu tiên trượt ở đúng một ca, `t72_bi_ngat_KHONG_duoc_ghi_thanh_xong`, đỏ ở T và xanh ở B. Nguyên nhân là cách phóng, không phải diff: T được phóng bằng `python3 … &` trong script bash nên thừa hưởng SIGINT = SIG_IGN, còn B phóng bằng `( … ) &` thì không; `t72` đo chính SIGINT. Phép tách một biến: phóng trần thì B và T cùng đỏ, phóng trong ngoặc thì B và T cùng xanh. Kết quả trên là lượt đo lại T theo đúng cách phóng của B.
- A5: `pham_vi.py` rc 0; ruff F: B và T cùng tập cảnh báo; doctrine-scan rc 0; doc-claims-check --strict rc 0, đầu ra B và T giống nhau; `tl.py --selftest` 1794/1794.
- Windows (A3) chưa đo trên T; đo nháp lúc soạn trên cùng nội dung bản vá: xem đặc tả, mục Số đo lúc soạn.
