Reviewed head: 3ee9d912453325414d43f2b22bfd40fa429f2b2d

Tree: `673323d2ae421a366d94861505c4be405b80d86d` · Nền: `3e6a64ec458e16ef0849b1b3d8ec7df44deb247e` · Worktree sạch · Spec SHA-256 `0e7d0fa6…1123af` khớp · `ban-ma-r3.patch` == `git diff 3e6a64ec HEAD` (`2a5053a4…501e`, 3 tệp). Provider: Google Antigravity (họ gemini), chỉ đọc cục bộ (Python 3.13.18).

### Phân loại Windows (ADR-0060 M3)
1. Làn lưu trữ (M8): không (sửa mã và workflow).
2. `required`: khớp — diff chạm [ci.yml](file:///C:/Users/admin/tl-work/session_015GtxraWVAbbBJwmTnutzNg/w/.github/workflows/ci.yml) và thêm dòng chứa `subprocess`, `encoding=` trong [ci_duong_nhanh_test.py](file:///C:/Users/admin/tl-work/session_015GtxraWVAbbBJwmTnutzNg/w/ops/ci_duong_nhanh_test.py). Dừng ở bước 2 ⇒ **`required`**.

### Finding

- **M-01** (`cap-mot-la-khop-tien-to`, **P2**)
  - Trích nguyên văn: `not x.startswith(CAP_MOT_DA_BIET)` ([ci_duong_nhanh.py](file:///C:/Users/admin/tl-work/session_015GtxraWVAbbBJwmTnutzNg/w/ops/ci_duong_nhanh.py#L479)); `CAP_MOT_DA_BIET = _GOI + (..., ".mcp.json", "CLAUDE.md")` ([ci_duong_nhanh.py](file:///C:/Users/admin/tl-work/session_015GtxraWVAbbBJwmTnutzNg/w/ops/ci_duong_nhanh.py#L150-L153)).
  - Phản chứng: đo trên thư mục tạm với `_release_should_include` ([release.py](file:///C:/Users/admin/tl-work/session_015GtxraWVAbbBJwmTnutzNg/w/scripts/tl_core/release.py#L583-L616)) và `phan_loai_nghi`:
    - `.mcp.json.txt`, `.mcp.json_extra/a.py`: `should_include=True`, nhưng `nghi=',phan_loai,bien_nhan,lease,vong_doi_gate,eol,phat_hanh,tl,'` (nghỉ 7/7, kể cả `phat_hanh`, `eol`, `tl`).
    - `CLAUDE.md_x/a.py`: `should_include=True`, nghỉ 6/7 (`phat_hanh`, `eol` nghỉ).
    - `VERSION_extra/a.py`, `AGENTS.md_x/a.py`: `should_include=True`, nghỉ 4/7 và 2/7 thay vì chạy hết như M2.
    - [tng1](file:///C:/Users/admin/tl-work/session_015GtxraWVAbbBJwmTnutzNg/w/ops/ci_duong_nhanh_test.py#L5919) chỉ thử `LICENSE`, `tools/x.py`, `x/ops/lease_publish.py`, bỏ sót va chạm tiền tố của mục không có `/` cuối. Quét cả lớp: `NGHI_CHUNG`/`NHOM_NGHI` dùng `startswith` theo hướng kéo chạy (an toàn); riêng `CAP_MOT_DA_BIET` (phủ định) và mục không `/` cuối trong `_GOI` (`VERSION`, `requirements`, `tl-setup`, `tra_luat_config`…) tạo khe lọt M2.
  - Hướng sửa cả lớp (ra revision mới vì bản vá đóng băng): tách danh sách mục cấp một thành **tên chính xác** (như `.mcp.json`, `CLAUDE.md`, `VERSION`, `requirements.txt`, `tl-setup.cmd`, `tl-setup.ps1`, `tra_luat_config.example.json`…) và **tiền tố thư mục** kết thúc bằng `/`; thêm ca va chạm tiền tố vào `tng1` và đột biến riêng.

- **M-02** (`y17-chi-thay-ten-tep-duoi`, **P3**)
  - Trích nguyên văn: `re.findall(r"[\w./-]+\.(?:py|sh|ps1)", str(b.get("run", "")))` ([ci_duong_nhanh_test.py](file:///C:/Users/admin/tl-work/session_015GtxraWVAbbBJwmTnutzNg/w/ops/ci_duong_nhanh_test.py#L5901)).
  - Phản chứng: `y17` không thấy lệnh `python -m <mod>` hay `import` nội tuyến (hiện bước cgroup gọi `import gate_lifecycle` vẫn qua nhờ dòng `gate_lifecycle_test.py` bên dưới).
  - Hướng sửa: phân tích cả `import`/`-m` hoặc ràng buộc lệnh gọi của 10 bước, kèm ca âm.

### Đã kiểm đạt (tóm tắt mục 1–5)
- M1–M8 & `ci.yml`: `push`, `workflow_dispatch`, PR nhánh khác, diff rỗng/`None`, lỗi `chuan-bi`, symlink treo đều ra `nghi=''`. `contains('', ',nhom,')` là `false`. `doc_diff` trên git thật giữ đúng tệp xoá, đổi tên và Unicode.
- `nguon-hai`: thử git thật xác nhận đổi tên, xoá, `-diff`, `chmod +x` trên `ops/ci_duong_nhanh.py` đều cho `rc=1` (chặn nghỉ); nhánh `if` trong bash coi lỗi git `rc=128` là `else` (fail-closed).
- `NHOM_NGHI`: quét tĩnh import và đường dẫn ở `lease`, `bien_nhan`, `tl`, `phan_loai` (cùng 3 nhóm còn lại) không thấy tệp thật nào bị thiếu ngoài các mục cố ý không khai ở §3; `ops/KE_HOACH_THI_CONG_DA_PROVIDER.md` chỉ bị `bien_nhan_v2_test.py` đọc, không bị `bien_nhan_v2.py` đọc.
- Ca/đột biến: `y17`, `tng1`, `tng2`, `y09`, `t94d`, `t110`, `t16`, `t17`, `y04`, `y06`, `y12`, `y13`, `y14`, `y16` đều `rc=0`. `NGHI_TEP == NHOM_NGHI`, `NGHI_TEP_CHUNG == NGHI_CHUNG`, đủ 25 đột biến `ng_*`. `y09`/`t94d` chuyển sang so `IF_BUOC_CHUAN` (đúng §8.6, vẫn bị `y13` khoá `KHUNG_BUOC`); `t110` kiểm đủ 7 khoá.
- Consumer CI & A5: `K2`/`K2b` ([packet_loop.py](file:///C:/Users/admin/tl-work/session_015GtxraWVAbbBJwmTnutzNg/w/.claude/dev/packet_loop.py#L4253-L4300)) chỉ đọc `conclusion` cấp job và mảnh `gate-cong-cu`; [danh_gia_gate.py](file:///C:/Users/admin/tl-work/session_015GtxraWVAbbBJwmTnutzNg/w/ops/danh_gia_gate.py) và [gate_output_doi_chieu.py](file:///C:/Users/admin/tl-work/session_015GtxraWVAbbBJwmTnutzNg/w/ops/gate_output_doi_chieu.py#L198) dùng `event=="push"` nên không đổi (gọi tay trên PR đã khai §6). Sau PR #2226, 7 phép kiểm A5 trong [ci_dang_ky_test.py](file:///C:/Users/admin/tl-work/session_015GtxraWVAbbBJwmTnutzNg/w/.claude/dev/ci_dang_ky_test.py) đều rỗng/đạt (`kiem`: 44/44).

### BẢNG LỚP

| `class_slug` | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---|---|
| `cap-mot-la-khop-tien-to` | M-01 | `mo` | P2 |
| `y17-chi-thay-ten-tep-duoi` | M-02 | `mo` | P3 |

### Bảng săn (2 hướng bổ sung)

| Hướng | Kết quả |
|---|---|
| Windows: `tng3` gọi trần `["bash", "-c", than]` ([ci_duong_nhanh_test.py](file:///C:/Users/admin/tl-work/session_015GtxraWVAbbBJwmTnutzNg/w/ops/ci_duong_nhanh_test.py#L5967)) và bước `NGHI - in nhom` dùng `shell: bash` | An toàn trên CI Linux (`runner.os == 'Linux'`); chạy cục bộ Windows sandbox lỗi MSYS `0xC0000022` (có thể vướng WSL `bash.exe`); chưa đo `NGHI - in nhom` trên `windows-latest` (suy luận: dựa Git Bash như các bước sẵn có). |
| Đối chiếu `CAP_MOT_DA_BIET` với `_release_should_include` + quét import bắc cầu 7 nhóm | Phát hiện M-01; không phát hiện thiếu phụ thuộc bắc cầu trong `NHOM_NGHI`. |

### Phần không kiểm được
- `bash` bị sandbox chặn (`0xC0000022`), nên không chạy được `tng3` và `update-linux.sh --selftest`.
- Không chạy trọn `ops/ci_duong_nhanh_test.py` (790 đột biến), `kiem-cay-co-lap.py`, `t56`/`k01`, Windows M3 thật, hoặc các công cụ `actionlint`/`shellcheck`/`pwsh`.
- Các tiêu chí sau push/land (A6–A9) và hành vi thực của runner GitHub Actions.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "ci-nghi-buoc",
  "loai": "ma",
  "luot": 1,
  "doi_tuong": "3ee9d912453325414d43f2b22bfd40fa429f2b2d",
  "luc": "2026-12-31T17:33:00Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout của lượt ma/1",
  "ket_luan": "changes_requested",
  "findings": [
    {
      "id": "M-01",
      "class_slug": "cap-mot-la-khop-tien-to",
      "muc": "P2"
    },
    {
      "id": "M-02",
      "class_slug": "y17-chi-thay-ten-tep-duoi",
      "muc": "P3"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "cap-mot-la-khop-tien-to",
      "finding_ids": ["M-01"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "y17-chi-thay-ten-tep-duoi",
      "finding_ids": ["M-02"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    }
  ],
  "doi_chieu": []
}
```
KET_LUAN: changes_requested
