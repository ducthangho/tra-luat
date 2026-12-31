tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
---
kieu: dac_ta_packet
packet: KIEM-DONG-WP-GATE
packet_id: kiem-dong-wp-gate
revision: 3
thay_the_revision: 2   # sha256 be20c04d8979181a34d2baac60d0e7763050e7859481a8e57d1bc094a2ac9603 (agy spec lượt 2 REQUEST_CHANGES, 7 lớp mở)
packet_issue: 1864
review_class: sensitive
continuation_base: bbe8290e45bbda187cff5f11f1baa3606d5d8068
windows: required
trang_thai: nhap              # NHÁP — E2: chủ kho duyệt băm, kèm khối `nang_tran` ở mục 7 (ADR-0067 QĐ2: không thuộc Mission có plan_hash duyệt hướng).
---

# `kiem-dong-wp-gate` — lát A: bộ thu thập đầu vào và quyết định cho `kiem-dong-wp` (chạy tay, chưa có workflow) — **r3**

> **Lát A** (packet này): đọc readback của một Issue, tìm lease, đặc tả, M8 và biên nhận dọn, gọi `kiem-dong-wp` của
> `master`, in một quyết định JSON. CLI chạy tay, không gọi API ghi. **Lát B** (packet kế nhiệm, Issue mở khi lát A land):
> workflow `issues: closed`, quyền ghi Issue, sửa `ADR-0060` M11 và PROTOCOL §20 — chạm **E5**.

**`nguon_cap_viec`:** https://github.com/ducthangho/tra-luat/issues/1864. Bốn quyết định của chủ kho làm căn cứ:

| # | quyết định của chủ kho | nơi nói | URL comment ghi hộ trên #1864 (`INV-23`, `ADR-0067` *Comment ghi hộ*) |
|---|---|---|---|
| G1 | "Thực hiện đầy đủ quy trình đến đóng việc đi" | phiên `session_015Gtxrcf3umP9p6Gtbm8ooN`, 23-12-2026 | https://github.com/ducthangho/tra-luat/issues/1864#issuecomment-8020087439 |
| G2 | "Q1-Q8 theo khuyến nghị" (bảng ở r1 mục 2) | cùng phiên, 23-12-2026 | https://github.com/ducthangho/tra-luat/issues/1864#issuecomment-8020087743 |
| G3 | "Split into A and B" | cùng phiên, 24-12-2026 | https://github.com/ducthangho/tra-luat/issues/1864#issuecomment-8020088035 |
| G4 | "Cố vá, sử dụng opus 5.6 mức cao trở lên. Review theo phân lớp sử dụng agy helium" (chọn vá hết thay vì thu hẹp) | cùng phiên, 24-12-2026 | https://github.com/ducthangho/tra-luat/issues/1864#issuecomment-8020088319 |

Phiên soạn r3 không có URL nào và không bịa. **Phiên điều phối đăng comment ghi hộ rồi điền bốn ô này TRƯỚC khi lấy băm gửi
review lượt 3.** Còn ô `CHUA_CO` thì không gửi review, không cấp lease.

## 0. Cách chạy

- **Executor** `claude`, `claude-opus-5-6`, subscription. Trước lượt, trong đúng env:
  `claude --setting-sources "" auth status --json` ⇒ `loggedIn: true`, `authMethod` ∈ {`claude.ai`, `oauth_token`},
  `apiProvider: "firstParty"`. Lệnh: `python3 .claude/dev/launcher.py run --workspace <clone> --expected-repo
  ducthangho/tra-luat --expected-root-commit 394e93468fc8d84ec20938e6df8fb7ab72b2cc37 --expected-head <continuation_base>
  --prompt-file <p> --expected-prompt-sha256 <h> --run-root <r> --name <n> --agent claude --json -- env -u ANTHROPIC_API_KEY
  -u ANTHROPIC_AUTH_TOKEN -u TL_ANTHROPIC_API_KEY -u TL_MASTER_KEY -u GEMINI_API_KEY -u GOOGLE_API_KEY -u TL_GEMINI_API_KEY
  claude -p <prompt> --model claude-opus-5-6 --permission-mode acceptEdits --output-format json`. Trust Folder (Q6): ghi
  tạm `hasTrustDialogAccepted` cho đúng thư mục clone, gỡ ngay sau lượt. `acceptEdits` chặn ghi `.claude/**` ⇒ dòng `MOI`
  trong `.claude/dev/ci_dang_ky_test.py` do executor ghi ra tệp vá ngoài cây, phiên điều phối áp tay.
- **Reviewer** `google_antigravity`, **`gemini-helium-xhigh`**, đường `sub` (đăng nhập Google) trên ASUS (`dkmt-router`, giữ
  `D:\tl-win\KHOA.txt`): `python .claude/dev/launcher.py run … --json -- python .claude/dev/agy_route.py exec --thu-tu sub --
  -p <prompt> --model gemini-helium-xhigh --output-format json`. Trước lượt, chạy thẳng `agy models` trên ASUS (router
  không chuyển tiếp lệnh con `models`) phải thấy `gemini-helium-xhigh`; không có ⇒ dừng (E2), không tự đổi model. Lý do: `ops/specs/agy-hai-che-do-c-r3.md` mục 1 đo
  ngày 23-12-2026 trên đường `api` rằng agy không có model Helium; đường `sub` chưa đo. Biên nhận khai `provider:
  google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local` kèm `run.json`;
  `verdict_lop.v1` chỉ `reviewer: {provider, model_family}`. Sandbox của agy không gọi được GitHub ⇒ phiên điều phối đưa sẵn
  readback JSON thô (mục 1) vào prompt.
- **Nhánh.** Mã rẽ từ `continuation_base`. Đặc tả này ở nhánh `ops/` riêng, lease ghim nó bằng `spec_ref` (`ADR-0063`); lease
  cũng ở nhánh `ops/` riêng (#1852 `LEASE_VAO_MAC_DINH`, `.claude/skills/land-packets/SKILL.md:68`).

## 1. Phép đo nền

Ba nguồn, ghi ở cột *nguồn*:

- **M** = phiên soạn r3 đo 2026-12-24T03:40–03:46Z tại đúng OID `bbe8290e45bbda187cff5f11f1baa3606d5d8068`. Clone này không có
  ref `origin/master`; phiên điều phối đo `origin/master` = `bbe8290` lúc 02:45–02:55Z.
- **H** = cùng phiên, 03:40–04:08Z, trên HEAD `abb4991be22f5a0a13cf77756d910226c2d7cde6` (nhánh soạn, chưa có tệp r3).
- **ĐP** = phiên điều phối đo qua mạng GitHub lúc 2026-12-24T02:45–02:55Z, giữ nguyên từ r2, không đo lại ở r3.

| đo cái gì | lệnh | kết quả | nguồn |
|---|---|---|---|
| đặc tả khai dòng `dieu_kien_merge: ADR-0060@` trên tổng tệp `.md` **mức đỉnh** `ops/specs/` | `git grep -l '^dieu_kien_merge: ADR-0060@' <oid> -- 'ops/specs/*.md'` · `git ls-tree --name-only <oid>:ops/specs` lọc `\.md$` | **44 / 555** | M |
| như trên | như trên | **48 / 559** | H |
| dòng hàm trong `.claude/dev/packet_loop.py` | `git grep -n -E '^def (…)\(' <oid> -- …` | `_dong_chu_kho` 3454 · `_doc_mien_cong` 3473 · `_spec_merge` 3538 · `_d5_ap` 4200 · `_d5_don_rac` 4275 · `cmd_kiem_dong_wp` 4320 | M |
| dòng hàm trong `ops/lease_publish.py` | như trên | `_for_each_ref_cuc_bo` 577 · `_cac_ref_cuc_bo` 582 · `_quet_lease_toan_kho` 764 · `lenh_ai_dang_giu` 2781 | M |
| phạm vi quét ref của `_quet_lease_toan_kho` | đọc `_for_each_ref_cuc_bo` | chỉ `refs/heads`, `refs/remotes`; không đọc `refs/tags/luu-tru/*`; một YAML hỏng dừng cả lượt quét ⇒ lát A **không dùng** | M |
| import cục bộ của cổng | `ast` trên `packet_loop.py`, `launcher.py` | `packet_loop.py` cần `launcher.py`; `launcher.py` không cần tệp nào | M |
| workflow nghe sự kiện `issues` | phân tích YAML khoá `on` của 14 tệp `.github/workflows/*.yml` | **0** tệp; **5** tệp có chữ `issues` (chỉ liên quan lát B) | M |
| ba OID ở đầu tệp (`ADR-0055`, `ADR-0053`, `ADR-0060`) | `cat-file -e <L>:<tệp>` · `cat-file -e <L>^1:<tệp>` · `rev-list --first-parent <M>` · `--is-shallow-repository` | cả ba: rc 0 · rc 128 (cha đọc được) · có mặt · `false` | M |
| cổng D5 áp từ | `git log --first-parent --reverse -S KIEM_DONG_WP_D5_ADR0070 <M> -- .claude/dev/packet_loop.py` | `92e97dcb`, 2026-12-19T04:19:15Z | M |
| tổ tiên | `git merge-base --is-ancestor <continuation_base> HEAD` | rc 0. So với `origin/master` sống: đo lại lúc cấp lease | H |
| lớp review | `ops/lease_publish.py::_tinh_lop_tu_write_set` trên bốn đường dẫn mục 3 | **`sensitive`** (cả bốn, và từng tệp) | H |
| người giữ write set | `python3 ops/lease_publish.py ai-dang-giu --root . ops/kiem_dong_wp_gate.py` | **`KHONG_DO_DUOC`**: rc 12, clone soạn thiếu các nhánh `ops/**` của máy chủ. Reviewer lượt 2 đo trên mirror 590 ref + 932 tag: 2 lease còn hạn, **0** giao write set của r2. Đo lại lúc cấp lease | H |
| lease trên clone soạn | quét 934 ref (`refs/remotes/origin/*` trừ `HEAD`, `refs/tags/luu-tru/*`) bằng một `git cat-file --batch` | 1.018 blob lease, 0 YAML hỏng; `role`: 888 `executor`, 91 `reviewer`, 2 vắng, 37 khác (`operator`, `executor_dispatcher`, `operator_dispatcher`) | H |
| cùng khoá `(revision, generation)` lớn nhất mà ≥2 blob | như trên, theo Issue | 19 Issue; ≥1500: `#1507 #1509 #1788 #1802`. Sau luật Q3 còn mơ hồ: `#313`, `#1196`. Reviewer lượt 2 trên mirror đủ hơn: 30 Issue, ≥1500 thêm `#1547 #1578 #1695` — clone soạn không có các ref ấy nên ba Issue này chưa thử luật Q3 | H |
| nguồn đọc đặc tả theo Q2, 40 Issue ≥1500 có lease `executor` trên clone soạn | so sha256 với `spec_hash` | 32 có `spec_ref` và khớp cả 32, trong đó 3 **chỉ** đọc được qua `spec_ref` (có `#1837`); 8 không có `spec_ref`, khớp cả 8 ở commit chứa lease; 0 Issue không đọc được | H |
| thời gian quét (Linux) | đọc hết 1.018 blob · lọc và phân tích cho một Issue | 0,42 s · 0,15 s. Windows: `KHONG_DO_DUOC`, đo ở N21 | H |
| mẫu `MOI` | `ci_dang_ky_test.bang_chung_xanh` trên 15 chuỗi | mẫu r2 nhận `FAIL…` xen trước (`True`); mẫu r3 nhận đúng 2 chuỗi xanh, bác 13 chuỗi còn lại (N19) | H |
| `ci_dang_ky_test.py` trên nền | `python3 -B .claude/dev/ci_dang_ky_test.py` (không `--chay`) | **`KHONG_DO_DUOC`** kết luận cuối: chạy một luồng từ 03:57Z, tới 04:09Z chưa in dòng `TỔNG` nên chốt tệp trước. Phần đã in: `ĐĂNG KÝ: 41/41`, `cach_ly=0`, `LAUNCHER WINDOWS: 4/4`, `RUFF CI: 3/3`. Phiên điều phối chạy trọn trước khi cấp lease; T1 của N21 phải dự trù thời gian này | H |
| cổng đọc dòng `mien_cong:` | gọi `_doc_mien_cong` với comment giả của `ducthangho` | dòng mẫu nằm **trong** rào mã ⇒ `({}, True)`, tức cổng đỏ oan nếu bị truyền comment ấy; miễn `K7` neo SHA khác ⇒ `({}, False)`; miễn `D5` đúng ⇒ nhận | H |
| cổng tự merge và audit uỷ quyền | `git grep -c -E 'tu_merge\|delegated_audited\|uy_quyen_thuong_truc' <M> -- .claude/dev/packet_loop.py ops/lease_publish.py` | 0 dòng ⇒ cấp lease và duyệt merge vẫn của chủ kho | M |
| M8 thật | readback comment `#1852` | `8006555849`, `8008351875` (`ducthangho`): khối rào `yaml` có khoá `packet`, `merge_commit`, `lease_cuoi` và các khoá M8 khác | ĐP |
| `don_rac.v1` thật | cùng readback | `8007006216` (`ducthangho`): hai khối rào `json`, mỗi khối `"schema": "don_rac.v1"` | ĐP |
| Issue không theo văn phạm | readback `#1840`, `#1837` | biên nhận dạng văn xuôi, không khối rào ⇒ lát A báo `KHONG_DO_DUOC`, không đoán | ĐP |

**Kích thước.** Đo `git diff --numstat <L>^1 <L>` tại merge land của các packet cổng + test tương đương (M):

| packet | tệp | dòng thêm | mã + test |
|---|---:|---:|---|
| PR #1455 `kiem_lease_pr` | 7 | 634 | 72 + 308 (kèm một workflow, spec, lease, verdict) |
| PR #930 `kiem_ho_so_land` và `kiem_nhan_hint` | 5 | 727 | 141 + 284 và 78 + 222 |
| PR #1589 `danh_gia_gate` | 3 | 939 | 237 + 701 |
| PR #1670 `canh_do_lien_tiep` | 4 | 989 | 230 + 732 |
| PR #1783 `don_rac` | 6 | 2.401 | 783 + 1.175 |

Lát A rộng hơn #1670: thêm đọc object git, giải đặc tả và chạy cổng trong tiến trình con. Ước lượng: mã 380–430 dòng, test
820–900 dòng, một dòng `MOI`. Con số này **vượt** 450 dòng của `ADR-0053`; ước lượng `~300–420` của r2 sai. Xem mục 7.

## 2. Quyết định

| mã | quyết định |
|---|---|
| Q1 | **CLI, đóng băng.** (a) `python ops/kiem_dong_wp_gate.py --lay --issue N --readback <dir> [--repo ducthangho/tra-luat]` chỉ gửi GET. (b) `python ops/kiem_dong_wp_gate.py --issue N --readback <dir> [--root .]` ra quyết định. `N` khớp `[1-9][0-9]*`; `--lay` đi với `--root`, `--repo` đi thiếu `--lay`, cờ lạ, thiếu cờ ⇒ mã 2. Không có cờ ghi. **Bố cục `<dir>`:** `issue.json` (đối tượng Issue) và `comments_p001.json`, `comments_p002.json`…: byte thô của từng trang `per_page=100&page=k`, liên tục từ 1, trang **cuối là `[]`**, mọi trang trước khác rỗng. **`--lay`:** `urllib`, token lấy từ `GITHUB_PAT`, `GH_TOKEN`, `GITHUB_TOKEN` theo thứ tự ấy và không bao giờ in ra; không theo chuyển hướng; hết giờ 30 s mỗi lời gọi; 5xx hay hết giờ thử tối đa 3 lần; trần 100 trang. Ghi vào thư mục tạm cạnh `<dir>` rồi đổi tên khi đủ; `<dir>` đã có tệp ⇒ mã 2; lỗi ⇒ `<dir>` không xuất hiện. **Đọc readback:** thiếu trang, thiếu trang `[]`, JSON hỏng, sai kiểu, `number` ≠ N, trùng `id`, hay comment thiếu `id` (int), `created_at` (`YYYY-MM-DDTHH:MM:SSZ`), `html_url`, `body` (chuỗi) ⇒ `KHONG_DO_DUOC`; `user: null` ⇒ comment không có tác giả tin được, bỏ qua; có khoá `pull_request` ⇒ `KHONG_DO_DUOC` (`la_pr`). |
| Q2 | **Áp ADR-0060** theo `ADR-0062` N1, nguồn đặc tả theo `ADR-0063`. **Kiểm trường:** `spec_path` là chuỗi tương đối, không `..`, không `\`; `spec_hash` 64 hex; thiếu hay sai ⇒ `KHONG_DO_DUOC`. **Đọc:** lease **có** khoá `spec_ref` ⇒ phải khớp trọn `refs/heads/[^\s@:\\]+@([0-9a-f]{40})`, sai dạng ⇒ `DO`; chỉ đọc `<OID40>:<spec_path>`, không rơi về nguồn khác, vắng object hay đường dẫn ⇒ `KHONG_DO_DUOC`. Lease **không** có `spec_ref` (legacy) ⇒ thử `head_da_review` của M8, các commit ref mang blob lease đã chọn, rồi `master_oid`: có nguồn khớp `spec_hash` ⇒ dùng; có blob mà không nguồn nào khớp ⇒ `DO`; không nguồn nào có blob ⇒ `KHONG_DO_DUOC`. Mọi nguồn đều qua băm nên thứ tự không đổi kết quả. sha256 ≠ `spec_hash` ⇒ `DO`. **Dòng khai:** đếm dòng bắt đầu `dieu_kien_merge:`. 0 dòng ⇒ ÁP. Đúng 1 dòng khớp trọn `dieu_kien_merge: ADR-0060@([0-9a-f]{40})` ⇒ `<L>` phải qua đủ ba phép đo với `T` = `docs/adr/0060-dieu-kien-merge-va-moc-ready.md`: (1) `git cat-file -e <L>:T` rc 0; (2) `<L>^1` đọc được và `git cat-file -e <L>^1:T` rc ≠ 0; (3) `<L>` ∈ `git rev-list --first-parent <master_oid>`. Đủ ⇒ ÁP, thiếu một ⇒ `DO`. ≥2 dòng hay dòng sai mẫu ⇒ `DO`. Lệnh git hỏng khác các ca trên ⇒ `KHONG_DO_DUOC`. Không có nhánh `KHONG_AP`. |
| Q3 | **Tìm lease**, bằng mã riêng của `ops/kiem_dong_wp_gate.py`; không import `ops/lease_publish.py`. **(a) Ref:** `R` = `git ls-remote origin 'refs/heads/*' 'refs/tags/luu-tru/*'` bỏ dòng `^{}`; `C` = `git for-each-ref --format='%(objectname) %(refname)' refs/remotes/origin refs/tags/luu-tru` bỏ `refs/remotes/origin/HEAD`, đổi `refs/remotes/origin/X` thành `refs/heads/X`. Kho nông, `ls-remote` lỗi hay rỗng, hay một cặp `(ref, oid)` của `R` không có trong `C` ⇒ `KHONG_DO_DUOC`. Cặp chỉ có ở `C` (chưa prune) **không được quét**. `master_oid` = oid của `refs/heads/master` trong `R`. **(b) Quét:** đúng các ref của `R`, một tiến trình `git cat-file --batch`, đọc cây `<oid>^{tree}:ops/leases` (lột cả tag chú thích), đệ quy, đuôi `.yaml`/`.yml`, mỗi cây và mỗi blob một lần. **(c) Lọc:** chỉ phân tích blob mà byte có số N đứng riêng (`(?<!\d)N(?!\d)`). Blob ấy hỏng YAML, không phải UTF-8 hay không phải mapping ⇒ `KHONG_DO_DUOC`; blob không chứa N thì không đọc YAML, nên lease hỏng của Issue khác không ảnh hưởng. Của N: `type(packet_issue) is int` và bằng N; `packet_issue` kiểu khác mà chữ bằng N ⇒ `KHONG_DO_DUOC`. **(d) Vai:** `role` vắng hoặc `executor` là ứng viên; `reviewer` bỏ; vai khác có khoá sai kiểu hay ≥ khoá được chọn ⇒ `KHONG_DO_DUOC`, nhỏ hơn thì ghi `canh_bao`. **(e) Khoá:** `revision`, `generation` của mọi ứng viên phải `type is int` và ≥ 1, sai ⇒ `KHONG_DO_DUOC`; lấy khoá lớn nhất, gọi tập blob ấy là `S`. **(f) Đồng hạng:** bỏ mọi blob của lease có `da_bi_thay_the` trỏ `lease_id` khác trong `S`; bỏ hết (vòng bia mộ) ⇒ `KHONG_DO_DUOC`. Còn lại khác nhau ở `(lease_id, packet_id, spec_hash, spec_path, spec_ref)` ⇒ `KHONG_DO_DUOC`. Cùng danh tính mà nhiều blob: nếu biên nhận đợt 2 đã chọn (Q4) có `nha_lease` là commit nằm trong lịch sử một ref của `R` và blob lease tại đó ∈ `S` ⇒ lấy blob ấy; không thì lấy blob có hạn (`lease_until`, vắng thì `lease_expires_at_utc`) **muộn nhất**, vì D4 đòi hạn đã qua nên chọn muộn chỉ làm cổng chặt hơn; hạn không đọc được ⇒ `KHONG_DO_DUOC`; vẫn đồng hạng thì lấy oid nhỏ nhất. Không ứng viên nào ⇒ `KHONG_DO_DUOC`. |
| Q4 | **Văn phạm comment.** Đổi `\r\n` thành `\n`. Rào mở là dòng thụt tối đa 3 dấu cách, bắt đầu bằng ≥3 dấu huyền hoặc ≥3 dấu ngã (cùng luật với `_RAO_MO`, `_RAO_DONG` của cổng); đóng bằng cùng ký tự, không ngắn hơn, không chữ theo sau; rào không đóng thì kéo tới hết comment. Khối = nội dung rào cấp ngoài cùng, `chi_so_khoi` đếm từ 0 trong comment. Thứ tự mới–cũ của mọi thứ dưới đây là bộ `(created_at, id, chi_so_khoi)`, lớn hơn là mới hơn. **M8:** khối `yaml` của `ducthangho` hay `github-actions[bot]`, là mapping có khoá `packet`, `merge_commit`, `lease_cuoi`, `packet == lease.packet_id`; lấy khối mới nhất, kể cả khi hai khối cùng một comment. **`don_rac.v1`:** khối `json` của hai tác giả ấy có `schema == "don_rac.v1"`, `type(packet) is int` và bằng N, `type(dot) is int` và ∈ {1, 2}, `che_do == "ap_dung"`; lấy khối mới nhất cho **mỗi** `dot`, ghi **nguyên byte** của khối ra tệp (cổng so cả thứ tự khoá). Không ưu tiên theo `ban_ghi_m8`: cổng chỉ đòi URL thuộc đúng Issue, và M8 sửa lại sau khi dọn là hợp lệ. **Khối hỏng:** khối `yaml` có đủ ba dòng `packet:`, `merge_commit:`, `lease_cuoi:`, hay khối `json` có chữ `"don_rac.v1"`, của hai tác giả ấy mà không phân tích được và mới hơn khối được chọn cùng loại (hay không có khối nào được chọn) ⇒ `KHONG_DO_DUOC`. Không có M8 ⇒ `KHONG_DO_DUOC`. **Miễn:** chỉ tác giả `ducthangho`. Lấy comment mới nhất có ít nhất một dòng **ngoài rào**, sau `strip()`, bắt đầu `mien_cong:` và chứa `merge_commit` của M8; dòng ấy sai cú pháp thì vẫn chọn, để cổng bác theo `ADR-0060`. Truyền nguyên đối tượng comment vào `--chu-kho-comment`. Không comment nào như thế ⇒ không truyền cờ. Vì cổng nhận một comment, mọi mã D phải nằm trong cùng một comment. |
| Q5 | **Gọi cổng:** trích đúng hai tệp `.claude/dev/packet_loop.py` và `.claude/dev/launcher.py` bằng `git show <master_oid>:<tệp>` vào thư mục tạm, cùng cấu trúc thư mục; `ops/gate_output_doi_chieu.py` thì cổng tự trích. Chạy `sys.executable -B <tạm>/.claude/dev/packet_loop.py kiem-dong-wp --root <kho tuyệt đối> --bien-ban <tệp M8> --lease <tệp lease> [--bien-nhan-don <tệp>]* [--chu-kho-comment <tệp>]`, `cwd` = kho, `stdin` rỗng, `PYTHONUTF8=1`, nhóm tiến trình riêng, trần **300 s**. Quá trần ⇒ diệt cả cây (POSIX `killpg`; Windows `taskkill /T /F`), chờ thoát tối đa 10 s. Thư mục tạm xoá trong `finally` ở mọi nhánh thoát. **Quyết định:** rc 0 **và** stdout có đúng một dòng khớp trọn `ĐÓNG ĐƯỢC WP <packet>( \(CÓ MIỄN: …\))? — merge <merge_commit>` với `packet`, `merge_commit` của M8 ⇒ `DAT`. rc 12 **và** stderr có dòng bắt đầu `CHƯA ĐÓNG ĐƯỢC WP` **và** ≥1 dòng `  THIẾU  ` ⇒ `DO`, chép nguyên mọi dòng `THIẾU`. Mọi trường hợp khác ⇒ `KHONG_DO_DUOC`. **Đầu ra:** stdout đúng một dòng JSON, schema ở mục 2.1; chẩn đoán ra stderr. **Mã thoát:** `DAT` 0 · `DO` 12 · `KHONG_DO_DUOC` 10 · sai đối số 2 (không JSON). `--lay` xong ⇒ 0. Ngoại lệ bất ngờ ⇒ `KHONG_DO_DUOC`, mã 10, không traceback thay JSON. |
| Q6 | Trust Folder như mục 0. |

**Thứ tự chạy:** readback → ref (Q3a) → `don_rac.v1` (chỉ cần N) → lease (cần `nha_lease`) → M8 (cần `packet_id`) → đặc tả và dòng khai
(Q2) → miễn (cần `merge_commit`) → cổng (Q5). Bước nào ra `DO` hay `KHONG_DO_DUOC` thì dừng ở đó, không gọi cổng.

### 2.1 Schema đầu ra `kiem_dong_wp_gate.v1` (đóng: đủ mọi khoá, không thêm khoá; chưa biết thì `null`)

| khoá | kiểu | nghĩa |
|---|---|---|
| `schema` · `issue` | chuỗi · số | `kiem_dong_wp_gate.v1` · N |
| `quyet_dinh` | chuỗi | `DAT` · `DO` · `KHONG_DO_DUOC` |
| `ma_ly_do` | chuỗi / `null` | `null` khi `DAT`. `DO`: `cong_do` `dieu_kien_merge_sai` `spec_hash_lech` `spec_ref_sai`. `KHONG_DO_DUOC`: `readback_hong` `la_pr` `http` `ref_lech` `kho_nong` `git_loi` `khong_thay_lease` `lease_hong` `lease_mo_ho` `khong_co_m8` `khoi_hong` `khong_doc_duoc_dac_ta` `cong_khong_ro` `cong_qua_gio` `loi_bat_ngo` |
| `ly_do` | chuỗi / `null` | một câu, không chứa token |
| `thieu` | danh sách chuỗi | các dòng `THIẾU` nguyên văn; `[]` khi không có |
| `packet` · `lease_id` · `lease_blob` · `merge_commit` | chuỗi / `null` | của lease và M8 đã chọn |
| `m8_url` · `mien_url` | chuỗi / `null` | `html_url` của comment đã chọn |
| `don_rac_url` | danh sách | `html_url` theo thứ tự đợt 1, đợt 2; `[]` khi không có |
| `master_oid` · `gate_rc` · `dong_cong` | chuỗi / số / chuỗi, hay `null` | `dong_cong` là dòng kết luận của cổng, gồm cả `CÓ MIỄN` |
| `canh_bao` | danh sách chuỗi | việc bị bỏ qua mà người đọc nên biết |

## 3. `write_set`

1. `ops/kiem_dong_wp_gate.py` (mới)
2. `ops/kiem_dong_wp_gate_test.py` (mới)
3. `.claude/dev/ci_dang_ky_test.py` (một mục `MOI`)
4. `ops/specs/kiem-dong-wp-gate-r3.md` (tệp này; chỉ lượt soạn đặc tả ghi, ở nhánh `ops/`; executor không sửa)

## 4. `ngoai_pham_vi`

- Lát B: `.github/workflows/ops-kiem-dong-wp.yml`, quyền `issues: write`, mở lại Issue, comment bot, khử `@mention`,
  `concurrency`/`timeout`/`persist-credentials`, sửa `ADR-0060` M11 và `docs/PROTOCOL_DA_PHIEN.md` §20.
  Lớp `an-ninh-workflow-va-vong-lap-dong-mo` của review lượt 1 chuyển nguyên sang đặc tả lát B (ghi ở `hinh_dang_ke_thua` của nó).
- `.claude/dev/packet_loop.py`: chỉ chạy bản của `master`, không sửa. `ops/lease_publish.py`: không sửa, không import.
- Phép so blob đặc tả tại H với `spec_ref` và kiểm định danh đặc tả: việc của `kiem-merge` K1 trước merge, không lặp lại ở đây.
- Chữa các Issue cũ viết biên nhận dạng văn xuôi (`#1840`, `#1837`): lát A báo `KHONG_DO_DUOC`.

## 5. `muc_tieu` (mục k chiếu vào tệp k của mục 3)

1. `ops/kiem_dong_wp_gate.py`: `lay()`, `doc_readback()`, `so_ref()`, `quet_lease()`, `chon_lease()`, `doc_dac_ta()`, `ap_adr0060()`,
   `khoi_rao()`, `thu_m8()`, `thu_don_rac()`, `thu_mien()`, `goi_cong()`, `quyet_dinh()`, `main()` theo Q1–Q5 và mục 2.1.
2. `ops/kiem_dong_wp_gate_test.py`: mọi ca `rkdw_*` và đột biến ở mục 6; kho git tạm thật có remote bare, máy chủ HTTP giả và cổng
   giả GIỮ TRẠNG THÁI. Không cờ ⇒ stdout đúng bốn dòng của N18; `--chi-tiet` ⇒ mỗi ID một dòng `CA <tên>: DAT|DO`,
   `DOT BIEN <tên>: GIET|SONG|HONG`.
3. `.claude/dev/ci_dang_ky_test.py`: dòng `MOI` cho tệp 2, mẫu đúng chữ
   `\ACA: ([1-9]\d*)/(\1) dat\nDOT BIEN: ([1-9]\d*)/(\3) bi giet dung ly do\nTU KIEM PHAN HANG: DAT \([1-9]\d* dot bien\)\nTONG: DAT\n?\Z`
   (cùng mẫu với `ops/canh_do_lien_tiep_test.py`).
4. `ops/specs/kiem-dong-wp-gate-r3.md`: hợp đồng đóng băng; `spec_hash` của lease là sha256 của tệp này.

## 6. `nghiem_thu`

N1–N17 là ca trong `ops/kiem_dong_wp_gate_test.py`. Mỗi đột biến phải làm **đúng ca cùng hàng** đỏ bằng `TinHieuChotCa`.

| # | tiêu chí | đỏ khi (đột biến) |
|---|---|---|
| N1 | `rkdw_ap_0_1_dong`: 0 dòng `dieu_kien_merge` ⇒ gọi cổng; 1 dòng với OID land đúng ⇒ gọi cổng | `Q2_0_dong_la_khong_ap` · `Q2_tu_choi_1_dong_hop_le` |
| N2 | `rkdw_ap_2_dong_va_sai_mau`: 2 dòng; 1 dòng sai mẫu ⇒ `DO`, 0 lần gọi cổng | `Q2_lay_dong_dau` · `Q2_bo_kiem_mau` |
| N3 | `rkdw_ap_ba_phep_do`: (a) OID không có tệp `0060`; (b) OID trên first-parent mà cha đã có tệp; (c) OID đưa tệp vào nhưng ở nhánh phụ ⇒ mỗi vế `DO` | `Q2_bo_kiem_tai_oid` · `Q2_bo_kiem_cha_oid` · `Q2_bo_kiem_first_parent` |
| N4 | `rkdw_dac_ta_nguon`: (a) chỉ có ở `spec_ref` (hình `#1837`) ⇒ đọc được; (b) legacy, lần lượt chỉ có ở H của M8, ở commit lease, ở master ⇒ đọc được; (c) băm lệch ⇒ `DO`; (d) `spec_ref` sai dạng mà master có bản đúng ⇒ `DO`; (e) object vắng, `..`, thiếu `spec_hash` ⇒ `KHONG_DO_DUOC` | `Q2_bo_spec_ref` · `Q2_bo_nguon_h` · `Q2_bo_nguon_lease` · `Q2_bo_nguon_master` · `Q2_bo_kiem_spec_hash` · `Q2_ref_sai_roi_ve_master` · `Q2_thieu_object_la_do` · `Q2_bo_kiem_duong_dan` · `Q2_thieu_hash_la_dat` |
| N5 | `rkdw_ref`: thiếu nhánh; thiếu tag; cùng tên khác oid; kho nông; `ls-remote` lỗi; `ls-remote` rỗng ⇒ `KHONG_DO_DUOC`; có `origin/HEAD` và dòng `^{}` ⇒ vẫn đi tiếp | `Q3_bo_so_nhanh` · `Q3_bo_so_tag` · `Q3_so_ten_khong_so_oid` · `Q3_bo_kiem_nong` · `Q3_nuot_ls_loi` · `Q3_ls_rong_la_du` · `Q3_tinh_ca_head` |
| N6 | `rkdw_lease_pham_vi`: lease chỉ có ở tag nhẹ; chỉ có ở tag chú thích; tệp `.yml` trong thư mục con ⇒ tìm thấy; ref `origin/ops/cu` chưa prune mang generation cao hơn ⇒ không được quét | `Q3_bo_quet_tag` · `Q3_khong_lot_tag` · `Q3_chi_yaml` · `Q3_quet_ref_chua_prune` |
| N7 | `rkdw_lease_hong`: YAML hỏng không chứa N ⇒ vẫn tìm thấy lease; YAML hỏng chứa N ⇒ `KHONG_DO_DUOC`; blob của Issue `10N` không bị nhận nhầm | `Q3_hong_la_dung_het` · `Q3_nuot_hong_cua_n` · `Q3_khop_chuoi_con` |
| N8 | `rkdw_lease_khoa`: chọn khoá lớn nhất; `revision` là `true`, `null`, `"3"` ⇒ `KHONG_DO_DUOC`; `role: reviewer` khoá cao hơn ⇒ bỏ; `role: operator` khoá cao hơn ⇒ `KHONG_DO_DUOC`; `packet_issue: "N"` ⇒ `KHONG_DO_DUOC` | `Q3_lay_ban_dau` · `Q3_nhan_bool_rev` · `Q3_ep_so_rev` · `Q3_bo_loc_role` · `Q3_nuot_role_la` · `Q3_nuot_issue_chuoi` |
| N9 | `rkdw_lease_dong_hang`: (a) `nha_lease` trỏ blob đã rút, hạn gốc còn ở tương lai ⇒ lấy blob đã rút; (b) không có `nha_lease` ⇒ hạn muộn nhất; (c) bia mộ ⇒ lấy lease thay; (d) khác `spec_hash`, không bia mộ ⇒ `KHONG_DO_DUOC`; (e) `nha_lease` ngoài mọi ref của `R` ⇒ như (b); (f) hai lease trỏ bia mộ vào nhau ⇒ `KHONG_DO_DUOC`; (g) cùng danh tính mà một hạn không đọc được ⇒ `KHONG_DO_DUOC` | `Q3_bo_ban_nha` · `Q3_lay_han_som` · `Q3_bo_bia_mo` · `Q3_bo_kiem_danh_tinh` · `Q3_tin_nha_lease_la` · `Q3_vong_bia_mo_chon_bua` · `Q3_nuot_han_hong` |
| N10 | `rkdw_m8`: tác giả lạ bị bỏ; hai comment ⇒ mới hơn; trùng `created_at` ⇒ `id` lớn hơn; hai khối một comment ⇒ khối sau; `\r\n` đọc được; `packet` lệch và YAML lease bị bỏ; khối M8 hỏng mới hơn ⇒ `KHONG_DO_DUOC`; không có M8 ⇒ `KHONG_DO_DUOC` | `Q4_bo_loc_tac_gia` · `Q4_lay_cu` · `Q4_bo_id` · `Q4_lay_khoi_dau` · `Q4_bo_crlf` · `Q4_bo_kiem_packet` · `Q4_nhan_yaml_la` · `Q4_nuot_khoi_hong` · `Q4_khong_m8_la_do` |
| N11 | `rkdw_don_rac`: chọn mới nhất của đợt 1 **và** đợt 2; bỏ `chay_kho`, `dot` ∈ {`null`, `true`, 3}, `packet` ≠ N, `packet: "N"`; tệp truyền trùng byte với khối | `Q4_chi_lay_mot_dot` · `Q4_nhan_chay_kho` · `Q4_nhan_bool_dot` · `Q4_nhan_dot_la` · `Q4_bo_loc_packet_don` · `Q4_ep_kieu_packet` · `Q4_ghi_lai_json` |
| N12 | `rkdw_mien`: (a) `mien_cong:` chỉ trong rào ⇒ không truyền cờ, cổng giả đạt ⇒ `DAT`; (b) miễn `D5` neo `merge_commit`, sau đó miễn `K7` neo head khác ⇒ chọn comment `D5`; (c) comment của bot bị bỏ; (d) dòng ngoài rào sai cú pháp mà có `merge_commit` ⇒ vẫn truyền; (e) đối tượng truyền bằng đối tượng gốc, có `user.login` | `Q4_mien_doc_trong_rao` · `Q4_mien_lay_moi_nhat` · `Q4_mien_bo_loc_tac_gia` · `Q4_mien_bo_dong_sai` · `Q4_truyen_body_tho` |
| N13 | `rkdw_readback`: M8 ở trang 2 ⇒ tìm thấy; thiếu trang giữa; thiếu trang `[]`; JSON hỏng; trang không phải mảng; `number` ≠ N; trùng `id`; có `pull_request` ⇒ `KHONG_DO_DUOC`; `user: null` ⇒ bỏ qua | `Q1_chi_trang_1` · `Q1_bo_kiem_lien_tuc` · `Q1_bo_doi_trang_rong` · `Q1_nuot_json_hong` · `Q1_nhan_trang_la` · `Q1_bo_kiem_so` · `Q1_bo_kiem_trung_id` · `Q1_nhan_pr` · `Q1_tin_user_null` |
| N14 | `rkdw_lay`: lấy tới đúng trang `[]`; 500 rồi 200 ⇒ đạt; 403, 500 ba lần, 302, JSON hỏng, quá 100 trang ⇒ mã 10, `<dir>` không xuất hiện; `<dir>` đã có tệp ⇒ mã 2, tệp cũ nguyên byte; máy chủ giả ghi 0 phương thức khác GET ở mọi chế độ; token không có trong stdout, stderr | `Q1_dung_trang_dau` · `Q1_bo_thu_lai` · `Q1_nuot_http` · `Q1_theo_chuyen_huong` · `Q1_lay_json_hong` · `Q1_bo_tran_trang` · `Q1_ghi_thang_dich` · `Q1_ghi_de_dich` · `Q1_goi_ghi` · `Q1_in_token` |
| N15 | `rkdw_quyet_dinh`: rc 0 có dòng dương đúng ⇒ `DAT` (cả dạng `CÓ MIỄN`); rc 0 sai `packet`, rc 0 sai `merge_commit`, rc 0 không dòng dương, rc 12 không chữ `CHƯA ĐÓNG ĐƯỢC WP`, rc 12 không dòng `THIẾU`, rc 1, 2, 8 ⇒ `KHONG_DO_DUOC`; rc 12 đủ ⇒ `DO` với `thieu` nguyên văn | `Q5_tin_rc0` · `Q5_tu_choi_co_mien` · `Q5_bo_neo_packet` · `Q5_bo_neo_merge` · `Q5_rc12_khong_chu` · `Q5_rc12_khong_thieu` · `Q5_rc_khac_la_do` · `Q5_mat_dong_thieu` |
| N16 | `rkdw_goi_cong`: cây làm việc có `packet_loop.py` khác ⇒ vẫn chạy bản của `master_oid`; thư mục tạm biến mất sau đạt, sau ngoại lệ và sau quá giờ (trần tiêm 2 s); tiến trình cháu của cổng giả không còn sống | `Q5_dung_ban_cay` · `Q5_bo_don_tam` · `Q5_don_ngoai_finally` · `Q5_bo_diet_cay` · `Q5_bo_tran_gio` |
| N17 | `rkdw_dau_ra`: tập khoá, kiểu và `ma_ly_do` đúng mục 2.1 cho cả ba quyết định; mã thoát 0, 12, 10; đối số sai ⇒ 2; ngoại lệ tiêm ⇒ JSON `loi_bat_ngo`, mã 10 | `Q5_thieu_khoa_ra` · `Q5_ma_ly_do_la` · `Q5_sai_ma_thoat` · `Q5_doi_so_sai_la_10` · `Q5_loi_bat_ngo_lot` |
| N18 | `python ops/kiem_dong_wp_gate_test.py` rc 0, stdout đúng bốn dòng `CA: n/n dat`, `DOT BIEN: m/m bi giet dung ly do`, `TU KIEM PHAN HANG: DAT (k dot bien)`, `TONG: DAT`, stderr rỗng. Tự kiểm phân hạng bơm ≥6 bản sao: `SyntaxError`, `ImportError`, lỗi sai ca, thoát mã khác ⇒ `HONG`; sửa vô hại ⇒ `SONG`; đột biến giết thật ⇒ `GIET` | ca đỏ · đột biến sống · tính `ImportError` là `GIET` ⇒ dòng `TU KIEM` thành `DO` |
| N19 | `rkdw_dang_ky` nạp mẫu của tệp 2 từ `MOI`, gọi `bang_chung_xanh`: 2 chuỗi xanh ⇒ `True`; 13 chuỗi ⇒ `False`: `FAIL` xen trước, `DO` xen trước, rác nối sau, `23/24`, `0/0` ca, `59/60`, `0/0` đột biến, thiếu dòng tự kiểm, tự kiểm `0`, tự kiểm `DO`, `TONG: DO`, `\r\n`, rỗng. Và `python .claude/dev/ci_dang_ky_test.py` rc 0 | `MOI_mot_dong` (thay `\A…\Z` bằng `^…$`) |
| N20 | Đo thật, **ai đo: phiên điều phối**, sau khi có mã và trước review mã, trên kho đủ ref có mạng. `#1852`: `--lay` rồi `--issue 1852`; đồng thời tự tay trích M8 có `created_at` mới hơn trong hai comment ở mục 1, hai khối của `8007006216`, lease cuối, rồi chạy `kiem-dong-wp` của `master`. `#1840`, `#1837`: `KHONG_DO_DUOC`, `ma_ly_do: khong_co_m8`. `#1547`, `#1578`, `#1695`: `--lay` rồi `--issue`, `ma_ly_do` khác `lease_mo_ho`. Bằng chứng: hai JSON, hai rc, log chạy tay, đăng Issue #1864 | `quyet_dinh`, tập `thieu` hay `m8_url` khác lần chạy tay; ba Issue sau ra `lease_mo_ho` |
| N21 | Windows M3 `required`, **ai đo: phiên điều phối** trên ASUS, một lệnh dựng cả hai lượt (mục 6.1) | thiếu một vế (a), (b), (c) của M3 |
| N22 | `full_mutant_audit` (`ADR-0060` M9, K7): `ci-dot-bien-du.yml` `success` đúng head, **mọi** job của đúng `run_id`/`run_attempt` `success` | run hay job đỏ, thiếu, bị bỏ |
| N23 | sha256 của tệp 4 tại `spec_ref` bằng `spec_hash` của lease; `packet_loop._spec_merge` nhận nó với `packet_id: kiem-dong-wp-gate`, `revision: 3`; mục 3 và mục 5 cùng bốn mục, mục k cùng đường dẫn; nhánh mã không đụng tệp 4 | sửa một byte đặc tả · đổi `revision` · thiếu một mục |

### 6.1 Cặp lượt Windows của N21

Kịch bản ở ngoài cây, một lần gọi, `git worktree add --detach` cho nền `continuation_base` rồi ứng viên H, và ở mỗi cây chạy:

- T1: `python .claude/dev/ci_dang_ky_test.py` (cả hai lượt);
- T2: `python ops/kiem_dong_wp_gate_test.py --chi-tiet` (chỉ ứng viên).

`python` không có thì `py -3`, cùng một tên cho cả hai lượt. ID của T1 là tên trong dòng `ĐỘT BIẾN <tên>: ĐỎ đúng|LỌT`, đỏ là `LỌT`
hay một dòng `ĐỎ: …`; dòng `ĐỎ <tên>: …` chỉ là chẩn đoán của đột biến tự tiêm. ID của T2 là tên trong dòng `CA`/`DOT BIEN`. **Xanh** khi: (a) mỗi lượt có log, rc và danh sách ID kèm kết quả; ứng viên có > 0 ID ở cả T1 lẫn T2; **0
`skipped`, 0 `not_run`**, và lát A không có ca nào chỉ chạy trên POSIX; (b) tập ID đỏ của ứng viên nằm trong tập ID đỏ của nền;
(c) ca đỏ thuộc write set ⇒ E2. T2 không tồn tại ở nền nên tập ID T2 của nền **rỗng**: ghi `tep_khong_co_o_nen`, và mọi ca T2 đỏ trên
ứng viên đều vi phạm (b). T1 in dòng `BỎ QUA` thì (a) không đạt; không tự coi là xanh.

**Chạy thử trên nền `bbe8290`:** N1–N18 "chưa làm" vì tệp 1 và tệp 2 chưa có; N19 đỏ vì `MOI` chưa có mục; N20–N22 đo sau khi có mã;
N23 đo được ngay trên tệp này trừ vế `spec_ref`.

## 7. `nang_tran`

`ADR-0069` Q3 bỏ `nang_tran` trên **bốn trục của Q2**: vòng review mã, lời gọi Codex review mã, lời gọi Codex review đặc tả, revision đặc
tả. Kích thước không thuộc bốn trục ấy, nên trần của `ADR-0053` vẫn nâng bằng khối này. Dòng "RỖNG" của r2 đọc sai điểm đó.

```yaml
nang_tran:
  ai_nang: ducthangho   # CHƯA DUYỆT; có hiệu lực khi chủ kho duyệt băm r3 kèm đúng khối này (E2)
  can_cu: >-
    Chủ kho giữ lát A nguyên phạm vi, bốn tệp (G4). Numstat ở mục 1: cặp cổng + test gần nhất là 938 và 962 dòng, chưa tính
    git, giải đặc tả và tiến trình con. Tách A1/A2 giữ được trần nhưng trái G4.
  tran_cu: 6 tệp / 450 dòng thêm (ADR-0053)
  tran_moi: 4 tệp / 1.650 dòng thêm, trong đó tệp 1–3 ≤ 1.350 dòng và tệp 4 ≤ 300 dòng
```

- Đo `git diff --numstat <continuation_base>...H` trước review mã. Tệp 1–3 quá 1.350 dòng ⇒ dừng trước review, không cắt ca hay đột biến
  để lọt trần.
- Chủ kho không duyệt khối này ⇒ không cấp lease. Đường còn lại là tách A1 (ref, lease, đặc tả) và A2 (M8, biên nhận, miễn, cổng, CLI).

## 8. `luat_dung`

- PROTOCOL §12, `ADR-0069` Q2–Q4, `ADR-0060`, `ADR-0053`.
- r3 là revision đặc tả thứ ba qua review, tức revision cuối của trục ấy (`ADR-0069` Q2). Không approve ⇒ đi `ADR-0069` Q3: thu hẹp
  (revision 4 bỏ ít nhất một `muc_tieu`) hoặc tách. Tỷ lệ hội tụ lượt 1 → 2 là 0/7; lượt 2 → 3 lại dưới 50% ⇒ dừng cứng, tách (Q4 mục 4).
- **E2** duyệt băm đặc tả này kèm khối `nang_tran` mục 7 (mang theo: băm, verdict approve, bảng numstat).
- **E2** cấp lease: `NGUOI_CO_THAM_QUYEN` còn đòi chủ kho (`ADR-0067` bảng chuyển tiếp; mang theo: `ai-dang-giu` cho bốn đường dẫn, băm).
- **E2** `kiem-merge` K4, khi đường biên nhận model không đạt và cần human audit (mang theo: H, tree, băm, verdict).
- **E2** duyệt merge M7 neo đúng SHA H; `tu_merge` chưa có cổng (mang theo: kết quả `kiem-merge`, verdict, N20–N22).
- **E2** Windows ASUS offline > 15 phút theo `ADR-0060` M3, hoặc ca đỏ trong write set (mang theo: log hai lượt, tập ID đỏ).
- **E2** không chạy được `full_mutant_audit` (mang theo: run id, lỗi).
- **E2** đường `sub` không có model `gemini-helium-xhigh` (mang theo: đầu ra `agy models`).
- **E2** thiếu quyền mở Issue lát B hay kế nhiệm khi tách (mang theo: trục, mức đã dùng, phần còn lại).
- **E1** bế tắc sau `xet_lai_cach_lam` (mang theo: gốc rễ, phương án đã thử, đề xuất).

## 9. `pham_vi_e`

Không chạm E4, E5: lát A không sửa ADR, PROTOCOL, cổng merge hay cổng lease, không gọi API ghi, và không gì tự chạy nó. Danh sách tác giả
ở Q4 chỉ chọn đầu vào; người có quyền miễn vẫn do cổng của `master` quyết.

## 10. `hinh_dang_ke_thua`

`khong_ap_dung`: cùng `packet_id`. Số lần xuất hiện (`ADR-0069` Q4), theo bảng lớp của verdict lượt 2, trước lượt 3:

- **2 lần:** `sai-luat-hieu-luc-adr0062`, `tim-lease-va-ref-mu-sau-don-rac-d4`, `trich-m8-don-rac-va-mien-cong-khong-kha-thi`,
  `write-set-tran-adr0053-va-tham-quyen-e5`, `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6`, `so-do-nen-troi-va-sai-so-l1-l5`.
- **1 lần:** `hop-dong-cli-readback-va-goi-cong-chua-khep`; `an-ninh-workflow-va-vong-lap-dong-mo` (đã sang lát B).

Lớp nào trong sáu lớp đầu xuất hiện ở lượt 3 không approve là lần thứ ba: cần một mục sổ `xet_lai_cach_lam` neo đúng lượt (Q4 mục 2).

## 11. `chua_do_duoc`

- **`--readback` không làm lệnh chạy offline.** `--lay` cần GitHub REST. `--issue --readback` vẫn gọi `git ls-remote origin` ở hai nơi:
  `so_ref()` và `_d5_ref_giu_tren_may_chu()` của cổng. Test dùng remote bare cục bộ.
- Ref sống, lease sống và `ai-dang-giu` cho bốn đường dẫn: đo lúc cấp lease (`KHONG_DO_DUOC` ở phiên soạn, lý do ở mục 1).
- `#1547`, `#1578`, `#1695`: chưa thử luật đồng hạng Q3(f) trên dữ liệu thật; N20 đo.
- Kết quả thật của `kiem-dong-wp` cho `#1852`: chưa biết; N20 so với chạy tay, không đoán trước là `DAT`.
- Comment bị xoá giữa hai lần lấy trang làm trang sau dịch một chỗ và có thể sót một comment; `--lay` không phát hiện được.
- T1 trên Windows có in `BỎ QUA` hay không, và thời gian quét trên Windows: chưa đo.
- Model `gemini-helium-xhigh` trên đường `sub`: chưa đo.
- Kết quả trọn của `ci_dang_ky_test.py` trên nền: chưa có (mục 1).

## 12. Review đặc tả lượt 1 (agy `gemini-4-neon-xhigh`, sub, ASUS, r1 `3de162b`) — REQUEST_CHANGES

| class_slug | mức | xử lý ở r2 | kết luận lượt 2 |
|---|---|---|---|
| `sai-luat-hieu-luc-adr0062` | P1 | Q2 theo `ADR-0062` N1 | VÁ HỜ |
| `tim-lease-va-ref-mu-sau-don-rac-d4` | P1 | quét `luu-tru/*`, so cặp `(ref, oid)`, kho nông, `role` | VÁ HỜ |
| `trich-m8-don-rac-va-mien-cong-khong-kha-thi` | P1 | văn phạm đo từ `#1852`; hai đợt; miễn truyền readback | VÁ HỜ |
| `an-ninh-workflow-va-vong-lap-dong-mo` | P1 | chuyển sang lát B (mục 4) | đóng ở lát A |
| `write-set-tran-adr0053-va-tham-quyen-e5` | P1 | tách lát, bốn tệp, `revision: 2` | VÁ HỜ, VÁ SINH LỖI MỚI |
| `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` | P2 | đột biến có tên; N13–N19 của r2 | VÁ HỜ |
| `so-do-nen-troi-va-sai-so-l1-l5` | P2 | đo lại trên `bbe8290` | VÁ HỜ |

## 13. Review đặc tả lượt 2 — xử lý ở r3 (agy `gemini-4-neon-xhigh`, sub, r2 `073e6a34`, REQUEST_CHANGES)

| finding · class_slug | mức | cách vá, theo lớp | phép kiểm đóng lớp |
|---|---|---|---|
| F01 · `sai-luat-hieu-luc-adr0062` | P1 | Q2: nguồn đặc tả theo `ADR-0063` (`spec_ref` không rơi về nguồn khác; legacy thử ba nguồn); tách `DO` với `KHONG_DO_DUOC`; ba phép đo OID viết trọn, đúng tệp `0060`. Quét lớp: mọi vế của `k1()` và `_spec_merge` đều có luật ở Q2 hoặc loại trừ có lý do ở mục 4 | N1–N4, 16 đột biến; `#1837` đọc được qua `spec_ref` (mục 1) |
| F02 · `tim-lease-va-ref-mu-sau-don-rac-d4` | P1 | Q3: bỏ `_quet_lease_toan_kho`, tự quét đúng tập ref của `ls-remote`; cô lập YAML hỏng theo số N; kiểu và vai chặt; đồng hạng theo bia mộ, `nha_lease`, hạn muộn nhất. Quét lớp: không chỗ nào trong r3 còn gọi hay import `ops/lease_publish.py` để tìm lease | N5–N9, 27 đột biến; `#1507 #1509 #1788 #1802` hết mơ hồ (mục 1); `#1547 #1578 #1695` ở N20 |
| F03 · `trich-m8-don-rac-va-mien-cong-khong-kha-thi` | P2 | Q4: một luật rào và một bộ thứ tự chung cho M8, `don_rac.v1`, miễn; kiểu chặt (`type is int`); khối hỏng mới hơn thì không lùi về bản cũ; miễn neo `merge_commit`, bỏ qua chữ trong rào | N10–N12, 21 đột biến |
| F05 · `write-set-tran-adr0053-va-tham-quyen-e5` | P1 | Mục 1 có bảng numstat; mục 7 khai `nang_tran` đủ bốn trường, nói rõ chưa duyệt; mục 3 và mục 5 khớp 1–1; trả lại `nguon_cap_viec`, `review_class`, `continuation_base`; mục 8 thêm E2 cấp lease, K4, M7. Khác khuyến nghị tách A1/A2 của reviewer vì G4 | N23; bốn ô URL khác `CHUA_CO`; chủ kho duyệt băm kèm mục 7. **Hai vế sau chưa đóng được trong phiên soạn** |
| F06 · `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` | P2 | Mẫu `\A…\Z`; `TU KIEM PHAN HANG`; ca âm `bang_chung_xanh`; mỗi vế ở mục 6 có đột biến riêng; N21 nêu lệnh, tập ID, 0 ca POSIX-only; N20, N21 ghi ai đo. Quét lớp: N1–N23 đều có cột đỏ, không hàng nào chỉ ghi "lệch" | N18, N19; đo 15 chuỗi ở mục 1 |
| F07 · `so-do-nen-troi-va-sai-so-l1-l5` | P2 | Mục 1 neo từng số vào OID và nguồn M, H, ĐP; ghi `mức đỉnh`; chạy đủ bốn phép đo của `soan-spec` §3; phép không đo được ghi `KHONG_DO_DUOC` kèm lý do | Chạy lại lệnh hàng M tại `bbe8290` và hàng H tại `abb4991` ra đúng số đã ghi |
| F08 · `hop-dong-cli-readback-va-goi-cong-chua-khep` | P2 | Q1 khoá cờ, bố cục `<dir>`, lỗi HTTP/JSON/PR, trần trang; Q5 khoá hai tệp trích, trần giờ, diệt cây, dọn tạm, mã thoát; mục 2.1 khoá schema; bỏ tên trí nhớ cục bộ; mục 11 khai phạm vi mạng | N13–N17, 37 đột biến; `git grep feedback_chay_cong` trên tệp này ra 0 dòng ngoài hàng này |
