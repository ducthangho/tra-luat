tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
---
kieu: dac_ta_packet
packet: AGY-SUB-MO-PROMPT
packet_id: agy-sub-mo-prompt
ban: r1
packet_issue: 1869
trang_thai: nhap              # NHÁP — chủ kho duyệt băm (lời chấp nhận O2 là của chủ kho).
---

# `agy-sub-mo-prompt` — mở đường gửi prompt của `agy_route.py exec` qua lối O2 (biên bản P0) — bản **r1**

> Soạn trong phiên Claude Code trên web ngày 23-12-2026. Chủ kho: "Open unblock packet", "Q1-Q5 theo khuyến nghị. Codex
> hết quota nên dùng agy thay (sub)", "Unlock reviewer clone". Lời chấp nhận O2: Issue #1869 comment
> `8008505657` (nguyên văn `O2: chấp nhận "cach ly theo danh muc, chua chung minh day du"`, `ducthangho`).

- `executor`: `claude` — `claude-opus-5-6`, subscription, qua `launcher.py run --agent claude` (lệnh, kiểm `auth status`
  và Trust Folder như `ops/specs/kiem-dong-wp-gate-r1.md` đầu tệp).
- `reviewer_provider`: `google_antigravity` — `gemini-4-neon-xhigh`, đường `sub` (đăng nhập Google), trên clone tạm của
  ASUS: `python .claude/dev/launcher.py run … -- python .claude/dev/agy_route.py exec --thu-tu sub -- -p <prompt> --model
  gemini-4-neon-xhigh --output-format json` (không `--agent`, không `--dangerously-skip-permissions`: `run` và router từ
  chối cả hai). **Mở chốt tạm, chủ kho duyệt:** trước SHA ứng viên có diff của packet này, clone của reviewer được sửa
  cục bộ đúng dòng 39 của `agy_route.py` để đặt `P0_BIEN_BAN` và `O2_CHAP_NHAN`; không commit, không đẩy, clone bỏ sau
  lượt; biên nhận mỗi lượt ghi rõ việc này. Từ SHA ứng viên có diff của packet, reviewer dùng nguyên mã ứng viên.
- `nguon_cap_viec`: chặn `agy_route: dung truoc prompt — chua co bien ban P0 va xac nhan O1/O2` (đo trên ASUS 20:5xZ
  23-12, lượt review đặc tả #1864); `docs/GOI_AGENT_DA_NEN.md` dòng 493–495.
- `review_class`: **`sensitive`** — chạm ranh giới credential/cách ly của agy.
- `continuation_base` dự kiến: `6c047b9` (đo 21:0xZ 23-12). Đo lại lúc cấp lease.

## 1. Phép đo nền (21:00–21:10Z 23-12-2026, `origin/master` `6c047b9`)

| đo cái gì | nơi | kết quả |
|---|---|---|
| chốt | `.claude/dev/agy_route.py:39` `P0_BIEN_BAN = O2_CHAP_NHAN = TANG_CUONG_SETTINGS = _CWD_CHAY = None`; `:326` `_co_o1_hoac_o2()`; `:489` dừng trước prompt | đường gửi prompt luôn đóng |
| nơi khác đặt hằng | `rg -n 'P0_BIEN_BAN\|O2_CHAP_NHAN' --glob '!*_test.py'` | chỉ `agy_route.py` |
| test phụ thuộc dòng 39 | `.claude/dev/agy_route_test.py:144-145` thay NGUYÊN VĂN dòng 39 để dựng biến thể; `:421`, `:576` gán thẳng `m.P0_BIEN_BAN='P0'`; đột biến `B6_tu_bat_o2_chua_duyet` (`:687`) | đổi dòng 39 ⇒ phải sửa fixture `:144-145` cùng packet |
| biên bản P0 | `ops/agy/bien-ban-p0.md` (nháp, commit `0bd1f7c`… trên nhánh; sha256 `2c982dbb…8513` sau khi điền URL O2) | danh mục cách ly + ba giới hạn + URL O2 |
| kích thước | ước lượng | ~60–120 dòng thêm, 4 tệp + spec |

## 2. Quyết định (chủ kho, 23-12-2026)

| mã | quyết định |
|---|---|
| Q1 | Mở bằng O2 (biên bản P0 + lời chấp nhận), không O1. `TANG_CUONG_SETTINGS` giữ `None`. |
| Q2 | `P0_BIEN_BAN = "ops/agy/bien-ban-p0.md@<sha256>"`. Router tính sha256 tệp (đường dẫn tương đối gốc kho chứa `agy_route.py`) mỗi lượt `exec`, so với băm trong hằng; thiếu tệp / lệch băm / định dạng hằng sai ⇒ coi như chưa có P0 (đóng). |
| Q3 | `O2_CHAP_NHAN = O2_GIOI_HAN_DA_KHAI` (chuỗi khớp đúng). Biên bản ghi URL comment O2. |
| Q4 | Reviewer agy `sub` trên ASUS, mở chốt tạm như dòng `reviewer_provider`. |
| Q5 | Executor Opus 5.6 như dòng `executor`. |

## 3. `write_set`

- `.claude/dev/agy_route.py`
- `.claude/dev/agy_route_test.py`
- `ops/agy/bien-ban-p0.md`
- `docs/GOI_AGENT_DA_NEN.md` (câu "đường gửi prompt của `exec` chỉ mở khi …", dòng 493–495)
- `ops/specs/agy-sub-mo-prompt-r1.md`

## 4. `ngoai_pham_vi`

- `.claude/dev/launcher.py` — không đổi khuôn `run`.
- O1 / `TANG_CUONG_SETTINGS`.
- Đường API (`thu-agy-api`) — giữ đóng.
- Sửa biên bản P0 về sau: packet mới (băm đổi ⇒ đóng).

## 5. `muc_tieu`

1. `.claude/dev/agy_route.py` — đặt hai hằng (Q2, Q3); hàm kiểm băm P0 dùng trong `_co_o1_hoac_o2`.
2. `.claude/dev/agy_route_test.py` — sửa fixture `:144-145` theo dòng hằng mới; ca mới N1–N5; đột biến cho từng nhánh.
3. `ops/agy/bien-ban-p0.md` — bản cuối (đã có URL O2).
4. `docs/GOI_AGENT_DA_NEN.md` — câu dòng 493–495 nói đường gửi prompt mở qua O2, trỏ biên bản.

## 6. `nghiem_thu`

| # | tiêu chí | đỏ khi |
|---|---|---|
| N1 | băm tệp P0 khớp hằng ⇒ `_co_o1_hoac_o2()` đúng, `exec` (agy giả) gửi prompt | đột biến luôn đóng |
| N2 | sửa một byte tệp P0 ⇒ đóng, `exec` rc=2 với dòng `dung truoc prompt` | đột biến bỏ kiểm băm |
| N3 | xoá tệp P0 / hằng sai định dạng (thiếu `@`, băm 63 ký tự) ⇒ đóng | đột biến coi thiếu tệp là mở |
| N4 | `O2_CHAP_NHAN` khác chuỗi (đổi một ký tự) ⇒ đóng | đột biến bỏ so chuỗi |
| N5 | đường dẫn P0 thoát gốc kho (`../`) hoặc tuyệt đối ⇒ đóng | đột biến cho phép |
| N6 | sha256 trong hằng bằng sha256 thật của `ops/agy/bien-ban-p0.md` ở SHA ứng viên (đo bằng `sha256sum`) | lệch |
| N7 | `python3 .claude/dev/agy_route_test.py` xanh, bảng đột biến giết hết (`B6_tu_bat_o2_chua_duyet` vẫn giết), không tiến trình sót | đỏ / sống |
| N8 | `ci_dang_ky_test.py` vẫn xanh (dòng `MOI` của `agy_route_test.py` không đổi định dạng) | đỏ |
| N9 | biên bản P0: có đủ ba giới hạn và URL comment `#issuecomment-8008505657` | thiếu |
| N10 | Windows M3 `required` (`.claude/dev/**`): cặp nền/ứng viên trên ASUS, đỏ ứng viên ⊆ nền | đỏ mới |
| N11 | `full_mutant_audit`: `ci-dot-bien-du.yml` success đúng head | đỏ |
| N12 | canary sau land: một lượt `exec` thật trên ASUS qua `launcher.py run` gửi được prompt (rc=0) — `chưa đo được` tới lúc land | — |

## 7. `nang_tran` — RỖNG (ADR-0069).
## 8. `luat_dung` — PROTOCOL §12, ADR-0069 Q2–Q4, ADR-0060. E2: thiếu quyền mở Issue kế nhiệm khi tách.
## 9. `pham_vi_e` — Không chạm E4/E5 (lời chấp nhận O2 đã do chủ kho đăng; băm đặc tả vẫn để chủ kho duyệt).
## 10. `hinh_dang_ke_thua` — `khong_ap_dung`.
## 11. `chua_do_duoc` — N12; lượt review đặc tả chạy với chốt mở tạm trong clone (khai ở đầu tệp).
