Đang chờ kết quả chạy các ca kiểm thử lẻ (`y17`, `tng1`, `tng2`, `tng3`), các đột biến `ng_*` và danh sách tệp trong `.githooks/`, `.github/checks/`. Sẽ phân tích và báo cáo ngay khi hoàn tất.
Đang chờ kết quả thử trực tiếp các tình huống biên của `git diff --quiet` cho `nguon-hai` (`-diff`, `chmod`, nhị phân, đổi tên, hoa thường) trước khi tổng hợp báo cáo cuối.
Reviewed head: 38bec88828faca1d33a1f1f4af22c998486c929e

- **Phạm vi**: tree `f01df9e14b95dcc28646fa48ba20dbdd12e023ed`, nền `d1e2a19f36d401211daef9b47b0bb0aa3f7c7157`. Ba tệp khớp đặc tả: [ci.yml](file:///C:/Users/admin/tl-work/session_015GtxraWVAbbBJwmTnutzNg/w/.github/workflows/ci.yml) (+39/−11), [ci_duong_nhanh.py](file:///C:/Users/admin/tl-work/session_015GtxraWVAbbBJwmTnutzNg/w/ops/ci_duong_nhanh.py) (+49/−1), [ci_duong_nhanh_test.py](file:///C:/Users/admin/tl-work/session_015GtxraWVAbbBJwmTnutzNg/w/ops/ci_duong_nhanh_test.py) (+212/−55). So với `3ee9d912`: `ci.yml` không đổi.
- **Phân loại Windows (ADR-0060 M3)**: (1) Làn lưu trữ M8: không khớp. (2) **`required`** — dừng tại bước 2: diff chạm `.github/workflows/ci.yml`, thêm `subprocess` ([ci_duong_nhanh_test.py](file:///C:/Users/admin/tl-work/session_015GtxraWVAbbBJwmTnutzNg/w/ops/ci_duong_nhanh_test.py#L5962), L5969) và `encoding=` (L5966), đặc tả mục 7 khai `required`.

## ĐỐI CHIẾU LƯỢT TRƯỚC

- **M-01 (`cap-mot-la-khop-tien-to`, P2): ĐÃ VÁ THẬT** — `CAP_MOT_DA_BIET` là `frozenset` 29 mục khớp đúng tên ([ci_duong_nhanh.py](file:///C:/Users/admin/tl-work/session_015GtxraWVAbbBJwmTnutzNg/w/ops/ci_duong_nhanh.py#L154-L156)); L482 tách đúng mục cấp một (`x[:x.find("/") + 1] + x * ("/" not in x)`). Tự đo: 28/28 mục từ `git ls-tree -z HEAD` đều có trong bảng (thừa `README.md`, đã có trong `_GOI`, không cho nghỉ sai); toàn bộ >60 tên đối kháng (`.mcp.json.txt`, `.mcp.json_extra/a.py`, `.mcp.json/a.py`, `CLAUDE.md_x/a.py`, `VERSION_extra/a.py`, `VERSION/a.py`, `requirements-dev.txt`, `tl-setup.sh`, `tra_luat_config.json`, `docs`, `ops`, `DOCS/a.md`, `claude.md`, `version`, `VERSION `, `docs/../LICENSE`, `docs//a.md`, `docs\a.md`, `/docs/a.md`) đều trả `''`. `CAP_MOT_DA_BIET` chỉ được đọc tại L482; `NGHI_CHUNG` (L149) và `NHOM_NGHI` (L157–L166) dùng `startswith` theo chiều chạy thêm. `ng_cap_mot_so_tien_to` và `ng_bo_cap_mot_la` đều `GIET` trên `tng1`.
- **M-02 (`y17-chi-thay-ten-tep-duoi`, P3): VÁ HỜ** — [ci_duong_nhanh_test.py](file:///C:/Users/admin/tl-work/session_015GtxraWVAbbBJwmTnutzNg/w/ops/ci_duong_nhanh_test.py#L5902) chỉ bắt `(?:\bimport|\s-m)\s+(\w+)` trong 3 thư mục phẳng `("ops", ".claude/dev", "scripts")` và chỉ kiểm `ROOT_THAT` (bỏ qua `CAY`). Tự đo: bắt đúng `import gate_lifecycle as gl`, `import packet_loop as gl`, `python -m gate_lifecycle`, tab/xuống dòng; nhưng ngoài F19 đã biết, còn bỏ sót `.githooks/` (`import eol_policy`, `python -m eol_policy` → `hits=[]`), `.github/checks/` (`import`/`-m bundle_fragment_check` → `hits=[]`), gói con (`python -m tl_core.command_registry` → `matches=['tl_core']`, `hits=[]`), và gọi động (`importlib.import_module`, `__import__`, `runpy.run_module`, `-m "packet_loop"` → `matches=[]`). Giữ P3 mở; không mở finding mới trùng lớp.

## Kiểm đột biến, ca mới, fail-closed và nền mới

- `ng_cap_mot_so_tien_to` (`L6936`) và `ng_yml_import_ngoai_nhom` (`L6937`) đều đo đúng tên và bị `GIET` trên ca đích (`tng1`, `y17`).
- Ca đơn: `y17`, `tng1`, `t03`, `t05`, `t06`, `t07`, `t16`, `t17`, `y12`, `y13` thoát `0`; `tng2` chạy trực tiếp `PASS` trong 34,6 s (quét `kiem_symlink_treo_ca_cay(ROOT)` 8 lần, đo riêng 10,29 s/lần trên 20.750 tệp; chạy song song trong `chay_con` bị chạm hạn 120 s). `tng1` (L5920) chưa có biến thể hoa thường cấp một.
- Fail-closed `phan_loai_nghi`: 14/14 ca (diff rỗng, `None`, `..`, `\`, `/`, `\n`, `//`, `.`, PR nhánh khác/rỗng, mặc định rỗng, `push`, `workflow_dispatch`, `schedule`) đều trả `''`. Đo trực tiếp `git diff --quiet HEAD^1 HEAD -- .github/workflows/ci.yml 'ops/ci_duong_nhanh*'` (không qua `bash`): `.gitattributes` `* -diff`, `chmod +x`, byte NUL, đổi tên, khoảng trắng cuối dòng đều `rc=1`.
- Nền `d1e2a19` so với `3e6a64ec`: không sửa ba tệp thuộc write set hay `ci_dang_ky_test.py`, không đổi mục cấp một; `git grep` 7 bộ selftest cho `dieu-khien-may-tinh|dkmt-hostd|fileguard` ra 0 dòng.

## Finding mới

Không có. (Lưu ý ADR-0060 M1: trước merge, `M-02` P3 còn mở cần đóng có bằng chứng hoặc chủ kho miễn.)

## BẢNG LỚP

| `class_slug` | `finding_ids` | `trang_thai` | `muc_cao_nhat_con_mo` |
|---|---|---|---|
| `cap-mot-la-khop-tien-to` | `M-01` | `dong` | `null` |
| `y17-chi-thay-ten-tep-duoi` | `M-02` | `mo` | `P3` |

## Bảng săn

| Hướng | Quan sát tự đo |
|---|---|
| Windows — va chạm hoa thường | `phan_loai_nghi` phân biệt hoa thường nên `ops/CI_DUONG_NHANH.py` cho nghỉ cả 7 nhóm và `.github/workflows/CI.YML` cho nghỉ `bien_nhan,vong_doi_gate,eol,phat_hanh` (suy luận: cây 2 blob dựng từ Linux có thể va chạm khi checkout NTFS; chưa dựng được 2 blob trên NTFS). |
| `y17` — lệch `CAY` và ngoài 3 thư mục phẳng | `L5902` chỉ quét `ROOT_THAT` và 3 thư mục phẳng, bỏ sót `.githooks/`, `.github/checks/`, gói con và gọi động (đã thuộc lớp `M-02`). |

## Phần không kiểm được

- `Get-FileHash` trên `dac-ta-r4.md` bị sandbox chặn truy cập ngoài workspace (đã đọc nội dung, chưa tự xác minh SHA-256).
- `tng3_nguon_hai_khong_tin_ma_cua_pr`: `System32\bash.EXE` (`E_ACCESSDENIED`) và Git Bash (`0xC0000022`) đều bị sandbox chặn; ngoài ra `cai_chinh_sach_han` (L5555, mã có sẵn từ `wp1599`) gây `RecursionError` ở `subprocess.py:554` trên Python 3.13 Windows.
- Toàn bộ 792 đột biến, Linux CI, `full_mutant_audit`, A8–A10 và chạy Windows local ngoài sandbox.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "ci-nghi-buoc",
  "loai": "ma",
  "luot": 2,
  "doi_tuong": "38bec88828faca1d33a1f1f4af22c998486c929e",
  "luc": "2026-12-31T18:51:41Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout của lượt ma/2",
  "ket_luan": "approve",
  "findings": [],
  "bang_lop": [
    {
      "class_slug": "cap-mot-la-khop-tien-to",
      "finding_ids": ["M-01"],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "y17-chi-thay-ten-tep-duoi",
      "finding_ids": ["M-02"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "M-01",
      "class_slug": "cap-mot-la-khop-tien-to",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "ops/ci_duong_nhanh.py:154-156 va 482 so bang dung ten cap mot; 28/28 muc git ls-tree HEAD co trong bang (thua README.md thuoc _GOI); >60 ten doi khang deu tra rong; ng_cap_mot_so_tien_to va ng_bo_cap_mot_la deu GIET tren tng1; NGHI_CHUNG/NHOM_NGHI khop tien to theo chieu chay them."
    },
    {
      "finding_id_truoc": "M-02",
      "class_slug": "y17-chi-thay-ten-tep-duoi",
      "nhan": "VÁ HỜ",
      "bang_chung": "ops/ci_duong_nhanh_test.py:5902 bat duoc import/-m phang trong ops, .claude/dev, scripts (ng_yml_import_ngoai_nhom GIET tren y17), nhung ngoai F19 con bo sot .githooks/ (eol_policy), .github/checks/ (bundle_fragment_check), goi con (tl_core.command_registry), goi dong (importlib/__import__/runpy.run_module, -m co ngoac kep) va chi kiem ROOT_THAT bo qua CAY."
    }
  ]
}
```

KET_LUAN: approve
