import sys; from pathlib import Path
ten = sys.argv[1]
B = {
 "m_idiom": (".claude/dev/idiom_py_test.py", "        shutil.copyfile(p, dich)\n", "        shutil.copy2(p, dich)\n"),
 "m_launcher": (".claude/dev/launcher_test.py", '    shutil.copyfile(CONG_CU_DANG_DUNG, ops / "cong_cu.py")\n', '    shutil.copy2(CONG_CU_DANG_DUNG, ops / "cong_cu.py")\n'),
 "m_gate": ("ops/gate_output_doi_chieu_test.py", "symlinks=True, copy_function=shutil.copyfile)", "symlinks=True)"),
 "m_canh_do": ("ops/canh_do_lien_tiep_test.py", "            shutil.copyfile(ROOT / r, g / r)\n", "            shutil.copy(ROOT / r, g / r)\n"),
}
t, cu, moi = B[ten]; p = Path(t); s = p.read_text(encoding="utf-8"); assert s.count(cu) == 1; p.write_text(s.replace(cu, moi), encoding="utf-8")
