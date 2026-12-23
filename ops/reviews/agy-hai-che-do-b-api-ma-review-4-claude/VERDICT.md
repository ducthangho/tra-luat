# Review mã lượt 4 · PR #1849 · Issue #1808 · `agy-hai-che-do-b-api`

Kết luận: **changes_requested**, với 4 finding P1, 3 P2 và 4 P3. Bốn P1 đều làm cổng CI đỏ, hoặc sẽ làm master đỏ sau merge. Ba P2 là chốt an toàn mà mã chưa thực hiện đủ theo phương án 9.

## Định danh và mỏ neo

- HEAD `ecd0429c6a30f30a5aad26f2675e009e91d029cf`, tree `6d3d73891c79415bec92894e0c7f625e2dab4888`, nền `79714f4311b04cc885468dead4b4c70dec325dde`.
- Cây sạch cả trước và sau review.
- `git diff --check` không báo lỗi. `--numstat` cho 18 tệp, +3200/−334.
- **Merge `39103280` đúng.**
  - Gốc chung là `30866b08`. Chỗ xung đột duy nhất là `build_parser` trong `launcher.py`, và cả `thu-agy-api` lẫn `_pka_preflight` đều còn.
  - So numstat hai phía, merge chỉ thừa một dòng trống. Không mất mã của master hay của nhánh.

## Bằng chứng tự đo

Đo trên Windows, Python 3.12.10. Cổng có ghi trạng thái thì chạy trên bản sao ở `scratch`.

| Lệnh | rc | Kết quả |
|---|---|---|
| `launcher_agy_run_test.py` | 0 | 8/8 ca · 28/28 đột biến |
| `agy_route_test.py` | 0 | 20/20 · 53/53 (2 đột biến chỉ POSIX bị bỏ qua) |
| `launcher_agy_api_test.py` | 0 | 8/8 · 20/20 |
| `launcher_agy_test.py` | 0 | 17/17 · 71/71 |
| `ops/cloud_agent_creds_test.py` | 0 | 58/58 · 120/120 (11 ca POSIX bị bỏ qua) |
| `launcher_test.py --lap-ca` cho r1757, t117, t145, t146, t147, t148 | 0 | mỗi ca 1/1 |
| `test-fragments-check` | 0 | bundled khớp nguồn |
| `release-verify … --strict` | **2** | 12 tệp `MISSING` |
| Ca `r1000_*`, `r291`, `r357` của selftest (lọc trên bản sao) | – | **8 FAIL**, trùng danh sách CI |
| `golden-test`, HEAD so với nền | **2** / 0 | `workflow_audit`: `files_scanned` 76 → 77 |
| `determinism-audit --strict`, HEAD so với nền | **2** / 0 | đỏ thêm so với nền |
| `workflow-audit`, `doc-claims-check` (tệp GOI_AGENT), `command_registry_test`, `gen_instructions`, `ci_phamvi --kiem-bam` | 0 | HEAD và nền như nhau |

## Đối chiếu lượt trước

| Mục | Nhãn | Bằng chứng |
|---|---|---|
| P1-1 (`r1757_cach_ly` đỏ) | ĐÃ VÁ THẬT | Fixture đổi sang `(2, None)` ở `launcher_test.py:9694`; ca chạy riêng 1/1 |
| P2-1 (dạng Python lạ gọi `agy_route`) | ĐÃ VÁ THẬT | Quét toàn argv; t04 phủ đủ các dạng đã nêu, và các đột biến gỡ từng vế quét đều bị giết |
| P2-2 (`--gemini` viết tắt) | VÁ HỜ | `--g…` đã bị chặn, nhưng cùng chốt vẫn lọt khi trình thông dịch hoặc cờ Python lạ (F5) |
| P2-3 (kiểm kê caller, RUNBOOK:238) | ĐÃ VÁ THẬT | Dòng 238 đã trỏ `thu-agy-api`, câu sai đã bỏ. Dòng 227 cùng đoạn là lỗi khác (F11) |
| P2-4 (chưa đăng ký CI) | ĐÃ VÁ THẬT | `ci_dang_ky_test.py:61-62`, in `ĐĂNG KÝ: 41/41`. Bộ này đỏ trên POSIX vì F4 |
| P3-1 (`agent_suy_ra: agy`) | ĐÃ VÁ THẬT | Đóng bằng khai rõ trong tài liệu; mã vẫn ghi đè ngoài `_quyet_dinh_agent` |
| P3-2 (resolve theo cwd của con) | ĐÃ VÁ THẬT | Dùng `kq["workspace"]`; có t08 và đột biến riêng |
| P3-3 (`transport_sha256`) | ĐÃ VÁ THẬT | Tài liệu nói rõ đó là băm Python, không phải băm `agy` |
| Nợ `gate-selftest-do-truoc-land` | **CHƯA VÁ** | 6 ca `r1000_exec_*` vẫn FAIL (F3) |

## Finding

**F1 · P1 · `kiem-ke-goi-lech-cay-git` · `RELEASE_MANIFEST.json:8, 24-68, 104-113, 574-578`**
- Manifest kê 12 tệp không có trong git: `41869eee/*`, `5375b2b1/*`, `9ebc3193/*`, `exec_3c.py`, `exec_3c_v2.py`, `review_3c.py`. Nó được sinh từ cây làm việc còn rác.
- Kịch bản hỏng: merge vào master thì bước `release-verify strict (lane LAND)` ra rc 2. Lane PR dùng manifest tạm nên không bắt được lỗi này.
- `file_count` ghi 200, trong khi cây sạch cho 188.
- Hint: sinh lại từ checkout sạch, sau khi đã sửa F2 và F3.

**F2 · P1 · `kiem-ke-goi-lech-cay-git` · `scripts/tl_selftest.py:22778, 22842`; `references/golden/workflow_audit.json:1196`**
- `scripts/tl_core/agent_creds_id.py` là tệp gói mới, nhưng hai ratchet vẫn ghim 187 và golden vẫn ghi `files_scanned: 76`.
- Kịch bản hỏng: dù sửa xong F1, `r291` và `r357` vẫn đỏ vì 188 ≠ 187. Sau đó `golden-test` và `determinism-audit` đỏ tiếp. Hiện CI dừng ở selftest nên chưa lộ hai bước này.
- Hint: kê khai slot 187 → 188 ở cả hai ca và ghi lại golden cho đúng một dòng ấy. Sinh manifest sau cùng.

**F3 · P1 · `selftest-r1000-hop-dong-gemini-cu` · `scripts/tl_selftest.py:21823-21955`**
- Sáu ca còn đòi hợp đồng `--gemini` cũ: ghép `--claude`, lệnh tùy ý, chạy qua `subprocess.run`. Mã mới trả rc 2 ngay ở bước cú pháp.
- `r1000_exec_khong_in_gia_tri` vẫn PASS, nhưng phần lớn các nhánh của nó giờ dừng ở `cu_phap`. Ca này gần như không còn đo việc rò khoá.
- Hint: chuyển các vế `--gemini` sang argv và handshake B5, hoặc trỏ về fragment `wp1808`. Nhánh `--claude` giữ đủ fail-close, resolve, tải mỗi lần và không ghi đĩa.

**F4 · P1 · `ten-lenh-tach-theo-nen-chay` · `.claude/dev/launcher.py:225`; `launcher_agy_run_test.py:118, 217`**
- `_ten_lenh_chuan` tách tên bằng `Path` của nền đang chạy. Trên POSIX, `C:\fake\agy.exe` không ra `agy`.
- Kịch bản hỏng: t03 đỏ trên Linux, nên bước `ci_dang_ky_test.py --chay` của `gate-registry (ubuntu)` sẽ đỏ. Mô phỏng tên tệp POSIX tái hiện đúng thông điệp ở `bang-chung.md`, và t07 cũng đỏ vì cùng gốc.
- Hint: tách tên theo cả `/` lẫn `\`. Tôi đã thử trên bản sao và 8/8 ca qua. Cách khác là chỉ đưa hai đường dẫn Windows ấy vào ca khi chạy trên Windows.

**F5 · P2 · `chot-run-mo-khi-gap-dang-la` · `.claude/dev/launcher.py:2855, 2857-2883`**
- Chốt `agy_route` đã quét toàn argv, nhưng hai chốt còn lại vẫn cho qua khi gặp dạng lạ.
- Đo được các lệnh sau đều lọt (`None`):
  - `timeout 600 agy -p hi`, cùng các tiền tố `nohup`, `nice`, `setsid`, `npx`;
  - `python -i|--`, `pythonw`, `python3.13t`, `py -V:3.12`, `py -3.12-arm64`, `uv run`, `timeout 90 python`, mỗi dạng đứng trước `scripts/tl.py agent-creds-exec --gemini`.
- Kịch bản hỏng: container có `GEMINI_API_KEY` chạy `launcher run -- timeout 600 agy -p …`. Tiến trình `agy` nhận nguyên env của cha, không qua kiểm nguồn hay lọc khoá.
- Đường `tl --gemini` còn handshake B5 chặn phía sau. Dù vậy câu "từ chối fail-closed" ở `docs/GOI_AGENT_DA_NEN.md:542` là sai.
- Hint: dùng chung một phép quét argv cho cả ba. Token có tên chuẩn `agy`, hoặc cặp `tl.py` với `agent-creds-exec --g…`, ở bất kỳ vị trí nào trước `--` thì chặn. Thêm ca và đột biến cho lệnh bọc.

**F6 · P2 · `env-sub-chua-loc-du-khoa` · `.claude/dev/agy_route.py:32, 136-140`; `launcher.py:5159-5170, 5313`**
- `dung_env` chỉ gỡ ba tên khoá. A2 cấm chuyển `TL_MASTER_KEY` và biến trỏ gói vào `agy`.
- Đo với `agy` giả, cả `--version`, `models` và `/usage` của `exec` đều nhận:
  - `TL_MASTER_KEY`, `TL_AGENT_CREDS_FILEID`;
  - `GOOGLE_GENAI_API_KEY`, `GOOGLE_GENERATIVE_AI_API_KEY`;
  - `GOOGLE_GENAI_USE_VERTEXAI`, `GOOGLE_APPLICATION_CREDENTIALS`.
- Chính `_la_khoa_cam` chặn các tên `GOOGLE_*` ấy khi chúng nằm trong `.env`, nhưng lại cho qua khi chúng nằm trong env.
- Kịch bản hỏng: khoá gốc của cả gói credential vào tiến trình `agy`, và lượt "sub" có thể đi Vertex hoặc API. Lỗi khoá gốc đã có từ nền, nhưng packet này nhận trách nhiệm đóng.
- Phía doctor chỉ gỡ thêm `TL_MASTER_KEY`.
- Hint: để `dung_env` là bộ lọc duy nhất, gồm `_la_khoa_cam(k)` cộng hai biến `TL_*`. Bỏ các bộ lọc rời trong launcher. Thêm ca canary cho `exec` kèm đột biến.

**F7 · P2 · `thu-agy-api-bo-kiem-nguon-va-san` · `.claude/dev/launcher.py:6967-6985`; `agy_route.py:366-369`**
- Phương án 9 (B1, B6, A5) buộc lệnh thử kiểm nguồn, kiểm sàn phiên bản và đối chiếu băm binary. Hàm `chuan_bi_kiem_khoa` viết sẵn cho việc này, nhưng launcher không gọi lần nào.
- Đo với wrapper giả, cả bốn trường hợp sau đều ra `CO_CREDENTIAL` rc 0, trong khi `chuan_bi_kiem_khoa` từ chối cả bốn:
  - agy 1.1.17, dưới sàn;
  - `.env` ở nhà có khoá cũ;
  - `settings.json` có `apiKey`;
  - env không có biến nhà.
- Kịch bản hỏng: lượt thử báo "da liet ke model qua goi Drive" trong khi khoá có thể đến từ cấu hình trên máy.
- Hint: gọi `chuan_bi_kiem_khoa` trước khi mở wrapper, trong phần hạn còn lại, và `kiem_lai_bien_nhan` ngay trước `Popen`. `LoiCauHinh` thì rc 2 và 0 wrapper. Thêm bốn ca trên cùng đột biến bỏ lời gọi.

**F8 · P3 · `kiem-nguon-b6-bo-sot-dang` · `.claude/dev/agy_route.py:233, 280`**
- `.env` viết `GEMINI_API_KEY: x` và tệp `<cwd>/.gemini/.env` đều được coi là sạch.
- Chưa đo `agy` thật có nạp hai dạng này không; đường gửi prompt hiện đang đóng vì thiếu P0.
- Hint: nhận cả dấu `:` khi tách tên khoá, và quét thêm `d/.gemini/.env`.

**F9 · P3 · `co-cam-bi-nuot-lam-gia-tri` · `.claude/dev/agy_route.py:330-333`**
- `--resume --settings '{"modelProvider":"gemini"}' -p hi` lọt bộ kiểm đối số, vì `--settings` bị nuốt làm giá trị. `--json-schema` và `--model` cũng vậy.
- Launcher chặn trường hợp này, còn gọi router trực tiếp thì không. Chỉ gây hại nếu `agy` coi giá trị của `--resume` là tùy chọn, điều chưa đo được.
- Hint: từ chối giá trị bắt đầu bằng `-`.

**F10 · P3 · `thu-tu-cu-chua-api-bi-che` · `.claude/dev/agy_route.py:76-86`**
- A4 đòi phát hiện cấu hình cũ chứa `api` kể cả khi nguồn khác ghi `sub`.
- Đo được hai trường hợp đi qua không báo: `--thu-tu sub` khi tệp ghi `sub,api`, và tệp ghi `sub` khi biến là `api,sub`.
- Không mở đường API; hậu quả là người dùng không biết cấu hình cũ còn sai.
- Hint: kiểm hợp lệ cả ba nguồn rồi mới chọn nguồn hiệu lực.

**F11 · P3 · `tai-lieu-agy-lech-ma` · `references/RUNBOOK.md:227`; `docs/GOI_AGENT_DA_NEN.md:467-472`**
- RUNBOOK, vốn nằm trong gói phát hành, vẫn nói `cai-agy` đặt `modelProvider = "gemini"`. Đơn vị 2a đã bỏ hành vi này, và chính giá trị ấy nay bị kiểm nguồn chặn.
- GOI_AGENT nói settings ép provider ra rc 3 và `/usage` hỏng thì vẫn chạy `sub`. Mã trả rc 2 ở trường hợp đầu, và trường hợp sau còn cần O1/O2.
- Hint: sửa hai đoạn theo hành vi 1c và 2a, rồi sinh lại manifest.

## Bảng lớp

| Lớp | Finding | Trạng thái | Mức cao nhất |
|---|---|---|---|
| `kiem-ke-goi-lech-cay-git` | F1, F2 | mở | P1 |
| `selftest-r1000-hop-dong-gemini-cu` | F3 | mở | P1 |
| `ten-lenh-tach-theo-nen-chay` | F4 | mở | P1 |
| `chot-run-mo-khi-gap-dang-la` | F5 | mở | P2 |
| `env-sub-chua-loc-du-khoa` | F6 | mở | P2 |
| `thu-agy-api-bo-kiem-nguon-va-san` | F7 | mở | P2 |
| `kiem-nguon-b6-bo-sot-dang` | F8 | mở | P3 |
| `co-cam-bi-nuot-lam-gia-tri` | F9 | mở | P3 |
| `thu-tu-cu-chua-api-bi-che` | F10 | mở | P3 |
| `tai-lieu-agy-lech-ma` | F11 | mở | P3 |

## Windows M3

1. Bước 1 không khớp, vì PR không thuộc làn lưu trữ.
2. Bước 2 khớp, dừng tại đây: **`required`**. Diff chạm `.claude/dev/**` và `*.sh`, có dòng `subprocess`, `os.name` và `encoding=` trong `.py`, và đặc tả khai `windows: required`.

Các lượt Windows của tôi không thay cho cặp nền/ứng viên mà M3(a) đòi. Theo M9, `full_mutant_audit` cũng bắt buộc.

## Chưa đo

- Selftest trọn bộ: chạm trần 8 phút và bị dừng. Tôi chỉ có kết quả các ca đã lọc.
- `ci_dang_ky_test.py` chưa chạy xong. Phần đăng ký đạt 41/41, sau đó in các dòng `ĐỎ wp1460-…` mà tôi chưa kết luận được là đỏ thật hay đầu ra của ca phản chứng. Chưa so với nền.
- Linux thật: F4 dựa trên mô phỏng của tôi và số đo trong `bang-chung.md`.
- `launcher_test.py` trọn bộ và `--dot-bien`, `ops/bien_nhan_v2_test.py`, N12, ruff (lệnh bị từ chối). Với `bien_nhan_v2`, tôi chỉ xác nhận diff không sửa `_TRANSPORT_CONTRACTS` và `_PROVIDER_NGOAI_CLI`.
- Hành vi `agy` thật: nạp `.env`, cờ có giá trị tùy chọn, `--settings`.
- Trần kích thước: PR gộp 18 tệp, +3200 dòng. Tôi chưa đối chiếu lease hay cách áp trần từng đơn vị.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "agy-hai-che-do-b-api",
  "loai": "ma",
  "luot": 4,
  "doi_tuong": "ecd0429c6a30f30a5aad26f2675e009e91d029cf",
  "luc": "2026-12-23T12:48:00Z",
  "reviewer": {"provider": "anthropic_claude", "model_family": "claude"},
  "nguon": "stdout phiên review",
  "ket_luan": "changes_requested",
  "findings": [
    {"id": "F1", "class_slug": "kiem-ke-goi-lech-cay-git", "muc": "P1"},
    {"id": "F2", "class_slug": "kiem-ke-goi-lech-cay-git", "muc": "P1"},
    {"id": "F3", "class_slug": "selftest-r1000-hop-dong-gemini-cu", "muc": "P1"},
    {"id": "F4", "class_slug": "ten-lenh-tach-theo-nen-chay", "muc": "P1"},
    {"id": "F5", "class_slug": "chot-run-mo-khi-gap-dang-la", "muc": "P2"},
    {"id": "F6", "class_slug": "env-sub-chua-loc-du-khoa", "muc": "P2"},
    {"id": "F7", "class_slug": "thu-agy-api-bo-kiem-nguon-va-san", "muc": "P2"},
    {"id": "F8", "class_slug": "kiem-nguon-b6-bo-sot-dang", "muc": "P3"},
    {"id": "F9", "class_slug": "co-cam-bi-nuot-lam-gia-tri", "muc": "P3"},
    {"id": "F10", "class_slug": "thu-tu-cu-chua-api-bi-che", "muc": "P3"},
    {"id": "F11", "class_slug": "tai-lieu-agy-lech-ma", "muc": "P3"}
  ],
  "bang_lop": [
    {"class_slug": "kiem-ke-goi-lech-cay-git", "finding_ids": ["F1", "F2"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P1"},
    {"class_slug": "selftest-r1000-hop-dong-gemini-cu", "finding_ids": ["F3"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P1"},
    {"class_slug": "ten-lenh-tach-theo-nen-chay", "finding_ids": ["F4"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P1"},
    {"class_slug": "chot-run-mo-khi-gap-dang-la", "finding_ids": ["F5"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P2"},
    {"class_slug": "env-sub-chua-loc-du-khoa", "finding_ids": ["F6"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P2"},
    {"class_slug": "thu-agy-api-bo-kiem-nguon-va-san", "finding_ids": ["F7"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P2"},
    {"class_slug": "kiem-nguon-b6-bo-sot-dang", "finding_ids": ["F8"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P3"},
    {"class_slug": "co-cam-bi-nuot-lam-gia-tri", "finding_ids": ["F9"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P3"},
    {"class_slug": "thu-tu-cu-chua-api-bi-che", "finding_ids": ["F10"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P3"},
    {"class_slug": "tai-lieu-agy-lech-ma", "finding_ids": ["F11"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P3"}
  ],
  "doi_chieu": []
}
```

KET_LUAN: changes_requested