# Số đo của executor trên T 756aa8bb6d602c579e4f67b99da1b671f465fb3c (Linux, lời khai)

- A3: `git diff --raw --no-abbrev --no-renames B T` in đúng dòng của đặc tả; `merge-base --is-ancestor` và `diff --check` rc 0; ruff 0.17.8 rc 1 ở cả B lẫn T, đầu ra giống nhau, năm cảnh báo F841; doctrine-scan rc 0; doc-claims-check --strict rc 0, đầu ra B và T giống nhau; `tl.py --selftest` 1794/1794.
- A1: `do_dot_bien.py <B> <T>` DO_DOT_BIEN 4/4, rc 0. `tung_ca.py`: B 4/4, T 4/4.
- A2, trọn bộ: SO_NHAT_KY 500 ca, qua 498, bo qua ['t62_qua_han_ma_khong_giet_het_cay_phai_tra_125', 'r484_g4_windows_sid_alias_identity'], lech=[], do o T=[], rc 0.
- Windows chưa đo trên T; đo nháp lúc soạn trên cùng blob: xem đặc tả, mục Số đo lúc soạn.
