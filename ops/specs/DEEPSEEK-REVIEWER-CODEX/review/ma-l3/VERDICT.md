VERDICT: changes_requested

Đã review SHA `437146fec4a133c7de62b369dee7fa55bb476255`, tree `0f9ea9dd4c4787f54d31e60d9a437682d02be498`, trên nền `cc8e7827c958a4e3ab8d06010f4fad39caaca9ff`.

Đặc tả r1/g1 khớp băm `cdddda25ab5e6b233445bcc35631fdec694f4337e1f9288c8233a64f5095c55f`. Diff đúng 7 tệp, 397 dòng thêm; Review Class `sensitive`.

Reviewer: `codex/openai`, `codex_cli`, transport `machine`, xác nhận từ metadata run. Linux, Python 3.13.18, sandbox `workspace-write`; checkout được sử dụng chỉ đọc. HEAD/tree, diff/index, trạng thái worktree và băm tệp bytecode có sẵn không đổi. Model/effort phục vụ: `KHONG_DO_DUOC`.

**Windows: `required`.** Theo ADR-0060 M3: bước 1 không khớp vì không thuộc làn lưu trữ; bước 2 khớp vì chạm `.claude/dev/**` và đặc tả khai `required`. Dừng tại bước 2. Chưa đo Windows.

| class_slug | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Mức còn mở |
|---|---|---:|---|---|---|
| `lo-vai-va-danh-tinh-hai-cong` | Cấu hình reviewer nhất quán xuyên vòng | 10 cửa¹ | — | Sạch trong phạm vi đo | — |
| `ca-khong-do-dau-ra-hop-dong` | Ca kiểm đầu ra, state và biên nhận | 3 nhóm: t312, t314, ds1899 | — | Khẳng định hành vi đạt; lỗi phân loại gộp M01 | — |
| `loi-phep-do-thanh-dat` | Lỗi thực thi không được tính thành giết đúng chốt | 17 điểm² | M01 | Mở | P2 |
| `thieu-dong-bo-protocol-va-luat-quan-tri` | Tài liệu khớp phạm vi mã | 4 điểm sửa và quét tài liệu liên quan | — | Sạch | — |
| `so-dem-dot-bien-khong-khop-pham-vi` | Đếm đúng tập thực sự chạy | 3 tập | — | Sạch; C01 vẫn đóng | — |

¹ Hai vai lease, `init`, `_load`, `record-lease`, `begin-attempt`, `record-review`, `mo-lai`, `accept`, `_thieu`.

² `run`, `_ds_kiem_ket_qua`, `_ds_doi`, `_ds_kiem`, `_ds_init`, `_ds_vong`, `_ds_den`, `_ds_hai_reviewer`, `_ds_tu_choi`, ba ca `danh_tinh`/`nc_ho`/`tu_kiem_sap`, `_r834`, `_ml813`, `chay_suite`, `_co_sap_do`, `_phan_loai_giet`.

**ĐỐI CHIẾU LƯỢT TRƯỚC — M01: VÁ HỜ.**

Hai phản chứng cụ thể của lượt 2 đã được sửa: lỗi `record-review` qua các ca `accept` và `AssertionError` trực tiếp trong `_ds_hop_le` đều thành `TIN_DUNG_GIA`. Lỗi Git dựng fixture cũng được phân loại đúng; đối chứng sai ngữ nghĩa vẫn nhận `GIET`. [Phép đo đã chạy, rc 0](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-7e7be8db/m01-probe.log).

Tuy nhiên, đường bắt `TypeError` trong `ds1899_nc_ho` vẫn cấp tín dụng giả. Giữ ID **M01** theo ADR-0069 Q5 vì đây là finding cùng cơ chế chưa đóng.

**M01 — P2 — `loi-phep-do-thanh-dat`: ngoại lệ `unhashable` trên đầu vào hợp lệ vẫn thành `GIET`.**

Tại [packet_loop_test.py:21612](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/.claude/dev/packet_loop_test.py:21612), ca chỉ xét chữ `unhashable` trong thông báo, rồi chuyển ngoại lệ thành `ChotDs`. Nhánh này áp cả cho các hàng họ model hợp lệ, không riêng hàng cố ý thử `["gemini"]`.

Phản chứng trên bản sao: đổi phép tra trong `_nc_hop_le` từ `nc[v]["model_family"] in (*HO_CANON,)` thành `nc[v] in HO_CANON`. Với fixture hợp lệ, họ `"claude"`, sản phẩm ném `TypeError: unhashable type: 'dict'`; bộ chấm vẫn ghi:

```text
GIET
ChotDs: _nc_hop_le với họ 'claude' phải ra True,
được TypeError("unhashable type: 'dict'")
```

[Script phản chứng](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-7e7be8db/nc_probe.py) chạy **rc 0**; [log](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-7e7be8db/nc-probe.log) xác nhận mã nguyên bản trả `True`, ca nền và ba đối chứng khác họ đạt.

| Phép thử | Bộ chấm ứng viên | Bản sao test giới hạn ngoại lệ đúng hàng |
|---|---|---|
| Sản phẩm nguyên bản | Đạt | Đạt |
| Tra nhầm bằng dict trên họ hợp lệ | **GIET sai** | `TIN_DUNG_GIA` |
| `TypeError` mang thông báo `unhashable … list` trên họ hợp lệ | **GIET sai** | `TIN_DUNG_GIA` |
| Đột biến `ds_nc_bam_ho`, lỗi trên đầu vào list có chủ đích | `GIET` | `GIET` |

Đối chứng **8/8**, rc **0**: [nc-regression-v2.log](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-7e7be8db/nc-regression-v2.log).

Đề xuất vá cả lớp tại `case_ds1899_nc_ho` và `case_ds1899_tu_kiem_sap`:

- Tách các hàng họ dạng chuỗi khỏi nhánh ngoại lệ có chủ đích. Ngoại lệ trên hàng bình thường phải giữ phân loại lỗi thực thi; chỉ hàng thử đầu vào không băm được mới được chuyển lỗi tương ứng thành khẳng định hợp đồng.
- Bổ sung hai phản chứng trên vào ca tự kiểm. Fault hiện tại tại [dòng 21629](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/.claude/dev/packet_loop_test.py:21629) dùng thông báo `"ds sap"`, nên chưa kiểm nhánh ngoại lệ này.
- Thêm đột biến bỏ điều kiện giới hạn hàng thử; giữ đối chứng `ds_nc_bam_ho`. Rủi ro cần tránh là siết quá rộng, khiến lỗi xử lý đầu vào list thực sự bị mất tín dụng.

**Đã kiểm và sạch trong phạm vi đo.**

[Lệnh đầy đủ, mã thoát và băm log](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-7e7be8db/evidence.json). Python dùng `PYTHONDONTWRITEBYTECODE=1`; scratch nằm ngoài kho.

| Phép đo | rc | Bằng chứng dương |
|---|---:|---|
| `lease_publish_test.py --chi-ca=t312_` | 0 | 1/1 ca, 50/50 đột biến đúng chốt |
| `lease_publish_test.py --chi-ca=t314_` | 0 | 1/1 ca, 13/13 đột biến đúng chốt |
| Bộ chọn `ca ds1899_` | 0 | 13/13 ca |
| Hai mảnh `db ds` và `meta_probe.py` | 0 mỗi lệnh | 47 đột biến sản phẩm; 9 đột biến test chạy riêng |
| `identity_probe.py` | 0 | 770 biến thể lease sai bị từ chối; 176 biến thể state sai trả rc 8, không traceback/ghi state; 315 lease cũ không lệch nền |
| `non_ds_probe.py` | 0 | 10/10 kết quả phân loại ngoài họ DeepSeek khớp nền |
| `deepseek_ban_va_test.py` | 0 | 17/17 ca; 166/166 đột biến |
| `doctrine-scan`, `adr-song`, `git diff --check` | 0 từng lệnh | Các cổng đạt |
| Ruff pin/probe contract | 0 | 3 phép kiểm, không lỗi |

Thứ tự kiểm bề mặt mới, ca L23 bổ sung và câu sửa ADR-0071 điều f phù hợp kết quả đo. Không thấy mâu thuẫn mới tại điều f/k và hai chỗ protocol.

**Failed, skipped và không đo được.**

- `bien_nhan_v2_test.py`: **rc 1**, 100/104 ca đạt; 168/168 đột biến thường và 2/2 tự kiểm đạt. Bốn ca `c1`, `c14`, `c40`, `c76` vướng dangling `origin/HEAD`. CLI từ mã nền trên cùng checkout/refs trả **rc 2**, cùng lỗi. Chưa chạy toàn suite trên toàn cây nền.
- Bare Ruff 0.17.8: **rc 1** ở cả nền và ứng viên, cùng 16 lỗi; đối chiếu thông báo và mã nguồn sau dịch dòng cho **delta 0**.
- Hai probe ban đầu lỗi dựng bản sao/so sánh dòng lint; đã sửa trong scratch và chạy lại rc 0. Lịch sử được giữ trong evidence.
- `skipped`: không có ca nền bị bỏ qua trong các bộ đã chạy. Chín đột biến test được bộ chọn để riêng đã chạy bằng `meta_probe.py`.
- `not_run`: Windows, CI, `full_mutant_audit`, toàn bộ `packet_loop_test.py`, toàn bộ `lease_publish_test.py`, phép T6 nguyên bản và lượt quét 62 fault của `sap.py`. Giữ các giới hạn §10 của đặc tả.

Hai chuyển tiếp lượt 1→2 và 2→3 đều đóng **0/1 lớp**. Theo ADR-0069 Q4.4, đây là **dừng cứng**; phần còn lại đi đường tách của Q3.2.

Đã ghi và đọc lại [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/7e7be8db/ket-qua.json):

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "DEEPSEEK-REVIEWER-CODEX",
  "loai": "ma",
  "luot": 3,
  "doi_tuong": "437146fec4a133c7de62b369dee7fa55bb476255",
  "luc": "2026-12-27T15:23:30Z",
  "reviewer": {
    "provider": "codex",
    "model_family": "openai"
  },
  "nguon": "stdout",
  "ket_luan": "changes_requested",
  "findings": [
    {
      "id": "M01",
      "class_slug": "loi-phep-do-thanh-dat",
      "muc": "P2"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "loi-phep-do-thanh-dat",
      "finding_ids": [
        "M01"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "M01",
      "class_slug": "loi-phep-do-thanh-dat",
      "nhan": "VÁ HỜ",
      "bang_chung": "Đã chạy nc_probe.py và m01_probe.py trên bản sao của 437146fec4a133c7de62b369dee7fa55bb476255, đều rc=0. Hai phản chứng lượt 2 đã thành TIN_DUNG_GIA. Tuy nhiên, đổi nc[v][\"model_family\"] in (*HO_CANON,) thành nc[v] in HO_CANON làm _nc_hop_le sập TypeError: unhashable type: dict ngay trên họ claude hợp lệ; ds1899_nc_ho vẫn nhận GIET bằng ChotDs. Nền trả True, ca nền và ba đối chứng khác họ đạt. nc_regression.py rc=0 xác nhận 8/8 kết quả: giới hạn ngoại lệ vào đúng đầu vào list loại tín dụng giả, vẫn giữ GIET cho ds_nc_bam_ho. Log: /tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-7e7be8db/nc-probe.log; m01-probe.log; nc-regression-v2.log."
    }
  ]
}
```

KET_LUAN: changes_requested
