<!-- WP1756-LAND-M3B-SO-NEN-WINDOWS -->
**ADR-0060 M3(b): tập đỏ Windows của C2 ⊆ tập đỏ của nền H · land tiếp**

Ứng viên C2 `2479f536…` run [50233152225](https://github.com/ducthangho/tra-luat/actions/runs/50233152225) · nền H `0f784131…` (master) run [50243084498](https://github.com/ducthangho/tra-luat/actions/runs/50243084498), cùng `windows-only`, `day_du`.

| Phần | C2 | H | Kết luận |
|---|---|---|---|
| `gate-packet-loop(-manh)` | 15 ca đỏ (`wp1174_admission_*` ×2, `wp1315_*` ×11, `wp1350_nang_tran_attempts_*` ×2) | cùng 15 ca | trùng (`comm` rỗng hai chiều) |
| `gate-ops` | `lease-publish selftest` đỏ: `t39`, `t136`, `t139`, `t222`, `t231`, `t235` | cùng bước, cùng 6 ca | trùng |
| `gate` | xanh | xanh | trùng |
| `gate-registry` | `cancelled` 08:13:45Z (150 phút) ở `ci_dang_ky_test.py --chay`; 15 bộ đầu ĐẠT, chờ `ops/ci_provenance_test.py` | `cancelled` 09:24:54Z, cùng bước, cùng 15 bộ ĐẠT, cùng chờ ở `ci_dang_ky_test.py:1417` | trùng |

Chẩn đoán `gate-registry` (đo tại chỗ trên Linux, clone C2): dispatch ép `ci_provenance_test.py` chạy `day_du` ("sự kiện không phải push/pull_request"); chạy trọn **934 s**, `CA 120/120`, `DOT BIEN 644/644`, `TONG: DAT`, thoát rc=0 — chậm, không treo. Trên Windows vượt trần job 150 phút. Không liên quan tệp ADR-0060 của diff.
Không chạy lại CI.
