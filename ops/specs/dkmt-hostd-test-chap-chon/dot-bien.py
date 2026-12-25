#!/usr/bin/env python3
"""Bán kính đột biến của packet dkmt-hostd-test-chap-chon.

    dot-bien.py <thư mục dkmt-hostd đã vá> <thư mục tạm> [tên đột biến ...]

Mỗi đột biến làm hỏng mã chạy thật (không phải test) trong một bản sao, rồi chạy đúng các ca phải đỏ.
Đạt khi mọi ca nêu tên đều đỏ, ở đúng dòng mã đã nêu. Cây nguồn không bị ghi.
"""
import os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

STUCK, LATE, FOUR, ALONE = "a_stuck_direct_write_blocks_only_its_file", "a_late_temporary_write_is_harmless", "four_late_writes_stop_all_writes", "a_running_child_is_left_alone"
HONG = [  # tên, tệp, chỗ thay (đúng một lần), thay bằng, {ca phải đỏ: chữ có ở dòng mã nơi ca ấy đỏ}
    ("hoang_loan_khong_nha", "bridge.rs", "            StartTurn(self)\n", "            std::mem::ManuallyDrop::new(StartTurn(self))\n",
     {"a_panic_while_starting_frees_the_next_caller": "recv_timeout"}),
    ("khong_giu_khoang", "fileguard.rs", " || last.is_some_and(|t| t.elapsed() < self.timing.restart_gap)", "",
     {STUCK: "too early", LATE: '"list_sessions"'}),
    ("quen_moc_sau_lan_mo_lai", "fileguard.rs", "        let _ = self.bridge.ensure_ready();\n    }\n",
     "        let _ = self.bridge.ensure_ready();\n        *last = None;\n    }\n", {STUCK: "too early"}),
    ("quen_moc_moi_vong", "fileguard.rs", "me.free_stuck_files(&mut restarted, &settled);",
     "me.free_stuck_files(&mut restarted, &settled);\n                restarted = None;", {LATE: '"list_sessions"'}),
    ("khong_bao_gio_mo_lan_hai", "fileguard.rs", "last.is_some_and(|t| t.elapsed() < self.timing.restart_gap)", "last.is_some()", {STUCK: "after the gap"}),
    ("mo_lai_khi_con_phien", "fileguard.rs", ".is_ok_and(|s| s.is_empty())", ".is_ok()", {STUCK: "{answer}", LATE: "Some(1)"}),
    ("mo_lai_khi_loi", "fileguard.rs", ".is_ok_and(|s| s.is_empty())", ".map_or(true, |s| s.is_empty())", {STUCK: "{answer}"}),
    ("khong_giu_tep_ket", "fileguard.rs", "if states.contains(&true) {", "if false {", {STUCK: '"STUCK_WRITE"'}),
    ("khong_don_tep_tam", "fileguard.rs", "                    let _ = fs::remove_file(tmp);\n                }\n                self.release",
     "                    let _ = tmp;\n                }\n                self.release", {LATE: "no_temp_left", FOUR: "no_temp_left"}),
    ("khong_tran_ghi_treo", "fileguard.rs", "const MAX_LATE_WRITES: usize = 4;", "const MAX_LATE_WRITES: usize = 40;", {FOUR: '"STUCK_WRITE"'}),
    ("khong_thay_con_chet", "bridge.rs", "if let Ok(None) = st.child.try_wait() {", "if { let _ = st.child.try_wait(); true } {",
     {"a_dead_child_with_an_open_stdout_is_noticed": "status_snapshot"}),
    ("khong_cho_loi_cuoi", "bridge.rs", "while self.current_gen() == Some(gen_id) && Instant::now() < deadline {", "while false && Instant::now() < deadline {",
     {"last_words_of_a_child_arrive": '"bye"'}),
    ("dung_nham_doi", "bridge.rs", "Some(st) if gen_id.is_none() || gen_id == Some(st.link.gen_id) => st,", "Some(st) => st,", {ALONE: "busy.join"}),
    ("mo_lai_du_dang_chay", "bridge.rs", "            if self.status_snapshot().0 {", "            if false {",
     {ALONE: "busy.join", "one_new_child_for_many_callers": '"hi"'}),
]
LUONG = 5


def nhom(goc, tam, i):
    cay = Path(tam) / f"db{i}"
    shutil.copytree(goc.parent, cay, ignore=shutil.ignore_patterns("target"), dirs_exist_ok=True)
    crate, dat = cay / goc.name, True
    for ten, tep, cu, moi, ca in HONG[i::LUONG]:
        f = crate / "src" / tep
        sach = (goc / "src" / tep).read_text(encoding="utf-8")
        if sach.count(cu) != 1:
            print(f"{ten}: LỆCH, thấy {sach.count(cu)} chỗ thay", flush=True)
            dat = False
            continue
        f.write_text(sach.replace(cu, moi), encoding="utf-8")
        r = subprocess.run(["cargo", "+1.83.0", "test", "--locked", "--", *ca], cwd=crate, text=True, capture_output=True,
                           env={**os.environ, "CARGO_TARGET_DIR": str(Path(tam) / f"t{i}")})
        ma, do = f.read_text(encoding="utf-8").splitlines(), {}
        for c in re.findall(r"^test \S*::(\w+) \.\.\. FAILED$", r.stdout, re.M):
            cho = re.search(rf"thread '\S*::{c}' panicked at src/{re.escape(tep)}:(\d+)", r.stdout + r.stderr)
            do[c] = ma[int(cho[1]) - 1].strip() if cho else "không rõ chỗ"
        dung = set(do) == set(ca) and all(chu in do[c] for c, chu in ca.items())
        f.write_text(sach, encoding="utf-8")
        dat &= dung
        print(f"{ten}: {'ĐỎ đúng' if dung else 'SAI'} {do}", flush=True)
    return dat


goc, tam = Path(sys.argv[1]).resolve(), sys.argv[2]
HONG = [h for h in HONG if len(sys.argv) < 4 or h[0] in sys.argv[3:]]
with ThreadPoolExecutor(LUONG) as e:
    dat = all(list(e.map(lambda i: nhom(goc, tam, i), range(LUONG))))
dat &= bool(HONG)
print("ĐẠT" if dat else "KHÔNG ĐẠT", len(HONG), "đột biến")
sys.exit(not dat)
