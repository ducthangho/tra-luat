# #1774 — lượt Windows cặp nền/ứng viên trên ASUS-LAPTOP (19-12-2026)

- Máy: ASUS-LAPTOP, Windows NT 10.0.26300.0, PowerShell 5.1.26100, Python 3.13.1, git 2.55.0.windows.5.
- Script: `../chay-1774.ps1`, sha256 `542f800ccbd5e17e82c71738120b488d9ccbde33a459a9aa9c0fe3d2045f0ade`
  (khớp bản ở commit `b9a3f38` của nhánh này; đo trên máy trước khi chạy).
- Gọi qua Desktop Commander, khoá `D:\tl-win\KHOA.txt` giữ từ 12:25:28Z, nhả lúc xong (khoá đọc lại rỗng).
- BASE `1d6cf71`: 471 ID, 359 qua, 111 bỏ qua, 1 hỏng (`t53_doctor_bao_du_khi_du`), `# XONG TRON VEN`.
- HEAD `4f550a8`: 477 ID, 364 qua, 111 bỏ qua, 2 hỏng (`t53_doctor_bao_du_khi_du`,
  `t56_prompt_doi_sau_khi_kiem_KHONG_toi_duoc_con`), `# XONG TRON VEN`.
- M3(b): `do_moi_tren_HEAD=1` (`t56`). **M3 CHƯA XANH theo chữ của ADR-0060.** `t56` nằm trong
  `.claude/dev/launcher_test.py`, thuộc write set ⇒ M3(c): chủ kho quyết.
- Đối chứng sau lượt cặp (`lap-t56.log`, cùng clone, cùng máy): `--lap-ca t56_... --lan 10` ⇒ HEAD 10/10 qua,
  BASE 10/10 qua. Lượt lặp này KHÔNG giữ `KHOA.txt` và không ghi `do-luong.csv`.
- Lỗi đã biết của script: cột `rc=` rỗng ở cả hai lượt (`Start-Process -PassThru` trên PowerShell 5.1 không giữ
  handle nên `ExitCode` là `$null`). Kết luận dựa trên từng ID và dấu `# XONG TRON VEN`, không dựa trên rc.

sha256 dưới đây đo trên BYTE GỐC ở máy (CRLF), TRƯỚC khi git chuẩn hoá dòng; bản trong git có thể khác byte:

```
21bad94fbdd05612fe7896b2ed8a6ebfd74be9a3f7c328348b96dfb9c779b634  BASE-nhat-ky.txt
d952e6eea101b345c976cd7c6330fdcc4230efb9e3f7660433a0315666aa2e45  BASE-stdout.txt
1898cde9e9207d82a5043e4be4c56593bcf426637cdd8b7ac60e7bd04839503e  HEAD-nhat-ky.txt
814bcf42e960680e86be87e1523d9733c35b1a312fc758d783c98c1de289ce2c  HEAD-stdout.txt
3124215ac9e4092e5e9ffbd28ac94a7d316881d78bc0475c8fe93e01aa75d24d  TOM-TAT.txt
de0a9baaf4453633f9afd5072af35f52d08d277c96b4ad16077b61d004f14636  ket-qua.tsv
2b644a8e6ce4c462e56a73f85ac7dc7db50f8462a13a09f7d69e3bb677727699  lap-t56.log
```
BASE-stderr.txt, HEAD-stderr.txt, clone.log: 0 byte, không chép.
