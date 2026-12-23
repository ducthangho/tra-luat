# Bối cảnh cho review đặc tả r5 (đọc trên master 6ed46e2c2d202abfa005cffe84d6fb4b4d432169)

## scripts/tl_selftest.py dòng 22765-22790
```python
        # đúng vì khoá `docs`); chỉ số tệp GÓI còn ratchet (ok3). Thêm docs KHÔNG kê khai slot ở đây nữa.
        # KÊ KHAI SLOT (packet #831 spec r2): gói 187 → **189** = + `changelog.d/wp-802.md` (#802 land không sinh lại
        # manifest) + `changelog.d/wp-831.md`. Trần Package 200 còn 10 khe.
        # KÊ KHAI SLOT (packet #868): 190 → **191** = + `changelog.d/wp-868.md`. Trần Package 200 còn 8 khe.
        # KÊ KHAI SLOT (packet #886): 191 → **192** = + `changelog.d/wp-886.md`. Trần Package 200 còn 7 khe.
        # KÊ KHAI SLOT (packet #1009): 192 → **193** = + `changelog.d/wp-1009.md`. Trần Package 200 còn 6 khe.
        # KÊ KHAI SLOT (packet #1030): 193 → **194** = + `changelog.d/wp-1030.md`. Trần Package 200 còn 5 khe.
        # KÊ KHAI SLOT (packet #1038): 194 → **195** = + `changelog.d/wp-1038.md`. Trần Package 200 còn 4 khe.
        # KÊ KHAI SLOT (packet #1052): 195 → **197** = + `references/windows-testing.md` + `changelog.d/wp-1052.md`. Trần Package 200 còn 3 khe.
        # KÊ KHAI SLOT (packet #1089): 197 → **198** = + `references/Code.2.21.2q.gs` (webapp agent_creds_put). Trần Package 200 còn 2 khe.
        # KÊ KHAI SLOT (packet #1134): 198 → **184** = − 14 `changelog.d/*.md` (thư mục `changelog.d` vào `_RELEASE_EXCLUDE_DIRS`). Trần Package 200 còn 16 khe.
        # Docs-only rollout: +references/WORKING_METHOD.md, 184 -> 185; Package cap 200 unchanged.
        # KÊ KHAI SLOT (BUNDLED-TACH-MANH): 185 → **186** = + scripts/tl_test_fragments_bundled_2.py. Trần Package 200 (ZIP 187 entry).
        # KÊ KHAI SLOT (r380 — `tl llm-order`/`llm-khai-niem`, PR #1503): 186 → **187** = + `scripts/tl_core/llm_route.py`
        # (lõi RUNTIME, không loại được; bộ test `llm_route_test.py` vào `_RELEASE_EXCLUDE_NAMES_ANYWHERE`). Trần 200 còn 13 khe.
        # KÊ KHAI SLOT (#1808, PR #1849): 187 → **188** = + `scripts/tl_core/agent_creds_id.py` (helper B2 thuần, RUNTIME: `tl_gws`
        # nạp nó khi `agent-creds-exec --gemini`). Fragment `wp1808_*` bị bộ lọc loại. Trần 200 còn 12 khe.
        ok3 = int(j.get("file_count") or 0) == len(paths) and len(paths) == 188
        d = root / "docs"
        # chỉ TỆP thường VẬT LÝ dưới `docs/`: thư mục, symlink (hỏng hay trỏ tới tệp thật) và `docs/` là symlink
        # đều không được tính là còn docs (F1 review wp794 lượt 1–2).
        goc_docs = d.resolve()
        tren_dia = (sorted(q for q in d.rglob("*.md")
                           if q.is_file() and not q.is_symlink() and q.resolve().is_relative_to(goc_docs))
                    if d.is_dir() and not d.is_symlink() else [])
        ok4 = (len(tren_dia) >= 1
```

## scripts/tl_selftest.py dòng 22840-22852
```python
            # KÊ KHAI SLOT (packet #1052): 195 → **197** = + `references/windows-testing.md` + `changelog.d/wp-1052.md`. Trần Package 200 còn 3 khe.
            # KÊ KHAI SLOT (packet #1089): 197 → **198** = + `references/Code.2.21.2q.gs` (webapp agent_creds_put). Trần Package 200 còn 2 khe.
            # KÊ KHAI SLOT (packet #1134): 198 → **184** = − 14 `changelog.d/*.md` (thư mục `changelog.d` vào `_RELEASE_EXCLUDE_DIRS`). Trần Package 200 còn 16 khe.
            # KÊ KHAI SLOT (BUNDLED-TACH-MANH): 185 → **186** = + scripts/tl_test_fragments_bundled_2.py. Trần Package 200 (ZIP 187 entry).
            # KÊ KHAI SLOT (r380 — `tl llm-order`/`llm-khai-niem`, PR #1503): 186 → **187** = + `scripts/tl_core/llm_route.py`
            # (lõi RUNTIME, không loại được; bộ test `llm_route_test.py` vào `_RELEASE_EXCLUDE_NAMES_ANYWHERE`). Trần 200 còn 13 khe.
            # KÊ KHAI SLOT (#1808, PR #1849): 187 → **188** = + `scripts/tl_core/agent_creds_id.py` (helper B2 thuần, RUNTIME: `tl_gws`
            # nạp nó khi `agent-creds-exec --gemini`). Fragment `wp1808_*` bị bộ lọc loại. Trần 200 còn 12 khe.
            ok3 = int(j.get("file_count") or 0) == len(paths) and len(paths) == 188
        # RANG HAI CHIEU tren CAY TAM: khoa VAO => loai; go khoa RA => phai QUAY LAI vao goi.
        # Khong co ve thu hai thi ca chi chung minh "hang co chua chuoi", khong chung minh hang ay
        # CO HIEU LUC — va mot phep kiem khong the do thi khong phai bang chung.
        with _tf357.TemporaryDirectory() as _td:
```

## scripts/tl_core/test_fragments.py dòng 28-40 và 357-360
```python
_TEST_ID_POINTER_RE = re.compile(
    r"(?<![A-Za-z0-9_])(?:" + _LEGACY_TEST_ID_PATTERN + "|" + _PACKET_TEST_ID_PATTERN
    + r")(?![A-Za-z0-9_])")
_BUNDLED_MODULE_NAME = "tl_test_fragments_bundled.py"
_BUNDLED_RELATIVE_PATH = f"scripts/{_BUNDLED_MODULE_NAME}"
# Bundle tách mảnh: mỗi mảnh giữ dưới ngưỡng WARN 280 KiB của `_py_size_findings` (trần mount Cowork).
# Mảnh 1 luôn là `_BUNDLED_MODULE_NAME`; mảnh k>=2 là `tl_test_fragments_bundled_<k>.py`, chỉ được nạp
# khi mảnh 1 KHAI trong `BUNDLED_FRAGMENT_SHARDS` (tệp mảnh lạc không khai thì không được nạp).
_BUNDLED_SHARD_LIMIT = 192 * 1024
_BUNDLED_SHARD_NAME_RE = re.compile(r"tl_test_fragments_bundled_([2-9]|[1-9][0-9]+)[.]py\Z")


class FragmentError(RuntimeError):
def _bundled_shard_name(index: int) -> str:
    return _BUNDLED_MODULE_NAME if index == 1 else f"tl_test_fragments_bundled_{index}.py"


```

## Số đo của phiên soạn (Linux, 23/12/2026 ~18:35Z): sinh bundle với thêm một fragment wp1858_instr_r5.py giả cỡ N byte
```
N=0      : bundled.py 185896 B (khớp tệp), bundled_2.py 142890 B (khớp tệp)
N=15000  : bundled.py 172255 B, bundled_2.py 171647 B (cả hai đổi)
N=25000  : bundled.py 182255 B, bundled_2.py 171647 B (cả hai đổi)
N=40000  : bundled.py 168497 B, bundled_2.py 195237 B, bundled_3.py 5314 B (sinh mảnh 3)
```

## Mẫu sổ tay so-tay-r2: các ô {{...}}
```
5:Tệp này đặt trong tài liệu project, đúng tên ở `{{TAI_LIEU_DI_KEM}}`; ô `{{PHIEN_BAN_DI_KEM}}` của instruction điền đúng dòng đầu ở trên: `Phiên bản: so-tay-r2 (13/12/2026)`. Nó chỉ cho cách làm chi ti
20:- Sửa trực tiếp tài liệu của người khác thì bật chế độ theo dõi sửa đổi. Comment và sửa đổi theo dõi mang tên **{{TEN_TAC_GIA}}**, ngắn, ghi: sửa gì, căn cứ, hệ quả, mức chắc chắn. K
56:**P3. Định vị trên kho (instruction P, Định vị).** Hỏi định vị (nằm ở đâu, không hỏi nội dung) → tự chọn 1–3 nguồn, nêu lý do giữ và loại; nguồn thứ tư phải có lý do; trần 5, cần
```

## Biên nhận Executor lượt 1 (#1858 issuecomment-8004149433)
<!-- WP1858-R4-G1-EXEC-1 -->
## Biên nhận Executor wp1858-instr-r5 r4/g1 · lượt 1 · DỪNG, không có ứng viên

- **Executor:** Claude Code `claude-opus-5-6` (model trong nhật ký phiên), qua **subscription**: `claude auth status` trên ASUS báo `authMethod: claude.ai`, gói `max`; lệnh chạy gỡ `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, `TL_ANTHROPIC_API_KEY`, `CLAUDE_CODE_OAUTH_TOKEN`, `ANTHROPIC_BASE_URL`. Theo lệnh chủ kho "Opus 5.6 sub, agy review" và "Cho chạy trên ASUS".
- **Lượt chạy:** launcher 1.6.2 run `6d1698650b994867bcd6a2be31cee16f` (ASUS), 18:02:08Z–18:22Z, rc 0. Prompt sha256 `63c2ef8d2534fe275fd94d5cfb302f760046ac2979d22cd3e44acdca713001e9` (bản chụp kín). Probe `workspace`, `ghi`, `spawn`, `claude_trust` đều `DAT`.
  - Lượt trước đó `d03b4474` dừng rc 15 ở probe `claude_trust` (thư mục mới chưa được tin cậy); chủ kho chọn "Thêm tin cậy cho wp1858", đã sao lưu cấu hình và thêm đúng một dòng tin cậy; gỡ khi dọn gói.
- **Kết quả:** Executor dừng theo `luat_dung` trước khi sửa tệp nào. `git status` sạch, HEAD `6ed46e2c`, không commit, không push.

**Lý do dừng (Executor báo, phiên điều phối đã kiểm trên `6ed46e2c`):**
1. Hai mẫu mới trong `templates/` nâng số tệp phát hành 188 → 190; `scripts/tl_selftest.py` ghi cứng `len(paths) == 188` ở dòng 22782 và 22848 (đặt bởi #1808, commit `bbe94e33`). Tệp này ngoài write set. Tái sinh manifest theo M8 làm `r291_docs_ngoai_goi`, `r357_agents_ngoai_goi` đỏ (A12 không đạt); giữ manifest cũ thì trái M8. Đặc tả r4 đo 187 tệp trên `57c9873c`; #1849 land nâng lên 188.
2. Thêm test fragment làm `test-fragments-check` thành `stale`; `scripts/tl_test_fragments_bundled.py` (có thể cả `_2`) phải sinh lại và có trong manifest, ngoài write set.
3. M3 không điền `{{TEN_TAC_GIA}}` (dòng 20) và `{{TAI_LIEU_DINH_VI}}` (dòng 56) trong sổ tay, dù instruction nhận giá trị ấy.

**Executor đo (trên hai bản `git archive` ngoài cây, chưa có mã M2–M6):** độ dài instruction r5 NFC: `vbqppl` 7.659 / đủ bảy biến 55 ký tự 7.949; `kx_profile` 7.671 / 7.961. Khối chèn sổ tay qua `REQUIRED_PROJECT` ở cả hai profile. Băm đặc tả và hai văn bản nhúng khớp. Selftest nền 1786/1793 trên bản archive (6 ca đỏ cả hai vế do không có `.git`, chưa truy).

**Xử lý:** lease `wp1858-r4-g1-claude` đã rút hạn (nhánh `ops/wp1858-r4-g1-lease` = `364dcdc0`). Đặc tả ra revision r5 (mở rộng write set, nâng trần, sửa M3), qua review rồi trình chủ kho duyệt băm (E1).

**KHÔNG ĐO ĐƯỢC:** A1–A11, dòng thêm thật, CI Linux/Windows (chưa có ứng viên).


---
_Generated by [Claude Code](https://claude.ai/code)_
