"""python do_nen.py <kho> <B>: phần TĨNH của "B hợp lệ" ở đặc tả wp1951, so với nền lúc soạn. rc 0 khi khớp.
Khoá trọn thân hai ca t56 và r16, dòng đột biến khong_chup_prompt, và trọn đoạn launcher.py từ lần ghi sổ đầu tới lần ghi sổ sau khi chụp prompt."""
import subprocess, sys
kho, B = sys.argv[1:3]; S = "6600e84061e351798abc13d27ed24e8bc0bbcbec"
def doc(oid, tep): return subprocess.run(["git", "-C", kho, "show", f"{oid}:.claude/dev/{tep}"], check=True, capture_output=True).stdout.decode("utf-8")
def cat(t, dau, cuoi):
    if t.count(dau) != 1: sys.exit(f"KHONG THAY DUNG MOT MOC {dau!r}")
    i = t.index(dau); return t[i:t.index(cuoi, i + len(dau))]
PHAN = {"t56": ("launcher_test.py", "def t56_prompt_doi_sau_khi_kiem_KHONG_toi_duoc_con():", "\n@ca\n"), "r16": ("launcher_test.py", "def r16_consumer_doc_dung_byte_va_trao_snapshot_cung_co_phai_DO():", "\n\n\n"),
        "dot bien": ("launcher_test.py", '    ("khong_chup_prompt",', '    ("prompt_sau_preflight_khong_rehash",'),
        "chup prompt": ("launcher.py", '        ban_ghi["checkpoint_sha256"] = hashlib.sha256(data).hexdigest()', '    elif any("{PROMPT_FILE}" in x for x in lenh_con):')}
lech = [k for k, (tep, a, b) in PHAN.items() if cat(doc(S, tep), a, b) != cat(doc(B, tep), a, b)]
print(f"DO_NEN {len(PHAN)} phan, lech={lech}"); sys.exit(1 if lech else 0)
