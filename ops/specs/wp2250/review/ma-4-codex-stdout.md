## ĐỊNH DANH ĐÃ KIỂM

- Packet `wp2250`, review mã lượt 4, phạm vi hẹp.
- Nhánh `m1-k2-base-b`, Review Class `sensitive`.
- HEAD `86267affe370a9469a57d8204a7d7e24e35cc6cb`.
- Tree `9790ea0d813894b7bcbcc741053246b341bdd53d`.
- Base `af10b8cc5de743a3cf2b470a6de3b00ddf4a711d`.
- Patch-id `dc15fbc800c054c9f567f5b445fc5419f1cf5f96` khớp.
- Reviewer `openai_codex / codex_cli / machine`.

## ĐỐI CHIẾU LƯỢT TRƯỚC

**F17 — ĐÃ VÁ THẬT.** Đã tái hiện phản chứng trên cả hai vị trí P và Q bằng Git thật.

| Trạng thái | r3 khi trùng tên | r4 P | r4 Q |
|---|---|---|---|
| M = B | 12, lỗi tập | 0 | 0 |
| M con B, giữ workflow | 12, lỗi tập | 0 | 0 |
| M con B, đổi workflow | 12, lỗi tập | 12, đúng M | 12, đúng M |

Khi workflow thay đổi, r4 nêu đúng commit `df842b288686` và không còn báo sai `KHÔNG ĐO ĐƯỢC`.

F14, F18, F19, F20, F21, F22, F23 đều **CHƯA VÁ**, giữ nguyên P3 và class_slug theo chỉ thị. Không đo lại bảy finding này.

## FINDINGS

Không phát hiện finding mới trong diff r3 → r4 (+24/−12).

- Hai lời gọi `tap` kết thúc đúng bằng `--`.
- Tám đột biến Q đã sửa giữ nguyên tác động và ca đích.
- Hai đột biến bỏ riêng dấu phân cách P hoặc Q đều bị bắt đúng.
- Bốn đột biến bổ sung về vị trí dấu phân cách và đường dẫn đều bị ca argv bắt.

## BẢNG LỚP

| class_slug | Finding | Trạng thái |
|---|---|---|
| `k2-phan-cach-revision-duong-dan` | F17 | Đóng |
| `doi-chung-va-do-phu-r1` | F14, F19, F20, F21, F23 | Mở P3 |
| `k2-phan-loai-loi-git` | F18 | Mở P3 |
| `dieu-kien-va-dau-ra-ca-comment` | F22 | Mở P3 |

Tỷ lệ đóng lớp 1/4 = 25%. Không có lớp mới hoặc tái mở.

## TỰ ĐO

| Phép kiểm | rc | Kết quả |
|---|---:|---|
| Phản chứng F17 và ma trận ba trạng thái | 0 | Đạt |
| Bộ tập trung `k2g2156_ k2g2210_` | 0 | 37/37 ca, 97/97 đột biến |
| Ruff HEAD và base | 1, 1 | Cùng 16 lỗi nền |
| Ruff delta | 0 | Không thêm lỗi |
| `kiem-verdict --truoc` | 0 | Hợp lệ |
| So snapshot trước và sau | 0 | 22.937 tệp không đổi |

Môi trường Linux x86_64, Python 3.13.18, Git 2.43.0, Ruff 0.17.8. Không có ca tập trung bị skipped.

Windows **required** theo ADR-0060 M3 bước 2. Windows CI, đo trên Windows, full mutant audit và full selftest đều `not_run` theo phạm vi được miễn của lượt này. Model và effort phục vụ chưa đo được từ launcher.

## VERDICT

**Approve review mã lượt 4.** Còn 0 P0, 0 P1, 0 P2 và 7 P3.

- [Báo cáo đầy đủ](sandbox:/tmp/wp2250-m4/bao-cao.md)
- [Verdict máy đọc ma-4.json](sandbox:/tmp/wp2250-m4/ma-4.json)

`kiem-verdict HỢP LỆ: wp2250 ma-4 ket_luan=approve`

CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu xử lý bảy P3 theo M1, các cổng bắt buộc chưa chạy, receipt xác minh assurance và duyệt merge của chủ kho.

KET_LUAN: approve
