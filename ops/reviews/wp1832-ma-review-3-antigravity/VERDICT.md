# Biên bản Review Mã Độc Lập Lượt 3 (`loai: ma`, `luot: 3`) — `wp1832` (r2 · g1)

- `packet_id`: `wp1832` (`#1832`)
- `revision` · `generation`: `2` · `1`
- `provider`: `google_antigravity`
- `model_family`: `KHONG_DO_DUOC`
- `execution_surface`: `antigravity_subagent_research_readonly`
- `session_id`: `dd025949976701f5fbfcc7f250daaf20`
- `base_sha`: `30866b0807c382ffc6df4141e51f3938b1680bb0`
- `reviewed_sha`: `819a8861948bc0298c331c4b8f56225e66925d23` (`tree: 58a399a5f62177cd05330bfc9d51928ab7d5a5b3`)
- `spec_sha256`: `84759ee3b0781a91b80db3d27bab48f11422509409105539644e8e631477fb65`
- `windows` (`ADR-0060` M3): `required` (Bước 2)
- `full_mutant_audit` (`ADR-0060` M9): `required`

## ĐỐI CHIẾU LƯỢT TRƯỚC (`ma-2` → `ma-3`)
- `F1-wp1832-r2-g1` (`phep-do-nhom-tien-trinh-dua-thu-hoi-hau-due-va-da-nen`): **`VÁ SINH LỖI MỚI`** (`P2`) — `_con_truc_tiep_posix` và `_ghi_popen` đã bịt `RecursionError` ở `ps -A` và đăng ký sớm `da_spawn`, nhưng khối tự kiểm ngoại lệ sau spawn mới trong `t260` (`ops/lease_publish_test.py:15799-15803`) bọc `_do_doc_im_lang` (gồm cả `finally:` `_giet_ca_cay`) trong `mock.patch.object(mod.subprocess, "Popen", ...)` không lọc `argv[0] == str(im)` làm Darwin/POSIX không `/proc` đỏ tất định (`len(da_mo) == 5 != 1` do `launcher.py` gọi `ps` 4 lần), đồng thời ném `RuntimeError` ở `~0.05ms` trước khi `/bin/sh` kịp `fork()` `sleep 30` nên lọt đột biến meta `M4` bỏ thu hồi nhóm/hậu duệ trong `finally:` (`rc=0`).
- Tỷ lệ hội tụ `ma-2 → ma-3`: `|F|/|U| = 0/1 = 0%` (hai chuyển tiếp liên tiếp `ma-1 → ma-2` và `ma-2 → ma-3` đều `< 50%` ⇒ dừng cứng phải tách packet kế nhiệm theo `ADR-0069` Q4 mục 4 & Q3 mục 2).

## Bảng lớp (`ma-3`)
| `class_slug` | `finding_ids` | `trang_thai` | `muc_cao_nhat_con_mo` |
|---|---|---|---|
| `phep-do-nhom-tien-trinh-dua-thu-hoi-hau-due-va-da-nen` | `F1-wp1832-r2-g1` | `mo` | `P2` |

KET_LUAN: changes_requested
