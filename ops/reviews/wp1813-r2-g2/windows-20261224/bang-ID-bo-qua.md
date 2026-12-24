# wp1813 · A5 · bảng từng ID bị bỏ qua trên Windows

B `72a409fc6b83d89cae023f547bcf449ad2facd66`, T `fc1425011968a810058e96feb43af25a45d3cbce`. B và T cùng trạng thái và cùng lý do ở mọi ID.

| # | ID | B | T | Linux trên T | Lý do bỏ qua trên Windows (T) | Đánh dấu |
|---|---|---|---|---|---|---|
| 1 | `t03_git_gia_thoat_0_im_lang_van_bi_chan` | bỏ qua | bỏ qua | qua | bo qua tren Windows (can shim .cmd) | 14-ID #1817 |
| 2 | `t28_qua_han_giet_ca_CON_CHAU` | bỏ qua | bỏ qua | qua | bo qua tren Windows (can kiem bang cay tien trinh that) | 14-ID #1817 |
| 3 | `t33_stop_giet_that` | bỏ qua | bỏ qua | qua | bo qua tren Windows | 14-ID #1817 |
| 4 | `t50_stop_roi_runner_KHONG_duoc_de_len_so` | bỏ qua | bỏ qua | qua | bo qua tren Windows (can kiem rieng) | 14-ID #1817 |
| 5 | `t51_ma_thoat_ngoai_khoang_khong_bi_cat_cut` | bỏ qua | bỏ qua | qua | bo qua tren Windows (can tin hieu POSIX) |  |
| 6 | `t55_doctor_nhan_python_khong_can_ten_python3` | bỏ qua | bỏ qua | qua | bo qua tren Windows (can shim khong duoi .exe) | 14-ID #1817 |
| 7 | `t60_doctor_KHONG_tin_which_khi_cong_cu_khong_chay_duoc` | bỏ qua | bỏ qua | qua | bo qua tren Windows (can .exe rong) | 14-ID #1817 |
| 8 | `t63_chau_phot_lo_SIGTERM_ma_bao_da_giet_ca_cay_la_noi_doi` | bỏ qua | bỏ qua | qua | ca nay dung SIG_IGN cua POSIX; duong Windows la t62 |  |
| 9 | `t67_chau_sinh_SAU_luc_chup_van_phai_bi_dem` | bỏ qua | bỏ qua | qua | dua tren SIGTERM cua POSIX; duong Windows la t62 |  |
| 10 | `t66_chau_setsid_roi_khoi_nhom_van_phai_bi_giet` | bỏ qua | bỏ qua | qua | setsid la khai niem POSIX; duong Windows la t62 |  |
| 11 | `t76_wrapper_thoat_khong_duoc_xoa_prompt_cua_chau` | bỏ qua | bỏ qua | qua | ca nhom tien trinh POSIX; Windows can fixture that rieng | 14-ID #1817 |
| 12 | `t72_bi_ngat_KHONG_duoc_ghi_thanh_xong` | bỏ qua | bỏ qua | qua | SIGINT tren Windows khong cung ngu nghia; can ca rieng | 14-ID #1817 |
| 13 | `t108_hook_phai_probe_CHAY_DUOC_khong_chi_CO_MAT` | bỏ qua | bỏ qua | qua | bo qua tren Windows (can shim .cmd cho fixture) | 14-ID #1817 |
| 14 | `t125_bridge_bo_bash_hong_dau_PATH_va_truyen_rc_hook_ve_nguyen_ven` | bỏ qua | bỏ qua | qua | bo qua tren Windows (can fake bash .exe chay duoc; duong POSIX do o CI ubuntu) | 14-ID #1817 |
| 15 | `t126_bridge_hook_vuot_han_phai_rc124_khong_phai_treo_hay_0` | bỏ qua | bỏ qua | qua | bo qua tren Windows (can fake bash .exe chay duoc; duong POSIX do o CI ubuntu) | 14-ID #1817 |
| 16 | `r925_chau_giu_ong_stderr_thi_khong_treo_va_KHONG_DO_DUOC` | bỏ qua | bỏ qua | qua | bo qua tren Windows (chau thua ke handle stderr can fixture rieng; duong POSIX do o CI ubuntu) | 14-ID #1817 |
| 17 | `r351_co_chi_thi_thi_KHONG_duoc_dat_moc` | bỏ qua | bỏ qua | qua | bo qua: khoi dat moc la shell POSIX | nhóm r351 |
| 18 | `r351_KHONG_co_chi_thi_thi_van_phai_dat_moc` | bỏ qua | bỏ qua | qua | bo qua: khoi dat moc la shell POSIX | nhóm r351 |
| 19 | `r484_g2_hook_shell_scrub_truoc_probe` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX; verified on WSL Linux | nhóm r484 |
| 20 | `r484_g8_hook_scrub_kin_voi_bash_env` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX; verified on WSL Linux | nhóm r484 |
| 21 | `r484_g6_trust_posix_backslash_is_not_separator` | bỏ qua | bỏ qua | qua | POSIX literal backslash semantics measured on Linux | nhóm r484 |
| 22 | `r484_g7_bridge_codex_co_mat_nhung_hong_van_hoan` | bỏ qua | bỏ qua | qua | BO QUA shim POSIX | 14-ID #1817, nhóm r484 |
| 23 | `r484_g7_hook_vang_codex_cai_cli_truoc_materialize` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r484 |
| 24 | `r484_g7_auth_doi_truoc_khi_thay_thi_giu_ban_moi` | bỏ qua | bỏ qua | qua | đo trên POSIX; nhánh Windows dùng cùng phép đọc lại trước os.replace | 14-ID #1817, nhóm r484 |
| 25 | `r1077_doctor_khong_shebang_chay_duoc_khong_BI_CHE` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX |  |
| 26 | `r1077_doctor_khong_shebang_hong_van_BI_CHE` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX |  |
| 27 | `r1077_probe_khong_chay_lai_khi_khong_phai_ENOEXEC` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX |  |
| 28 | `r1077_xac_thuc_khong_shebang_chay_duoc` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX |  |
| 29 | `r1077_retry_giu_argv_env` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX |  |
| 30 | `r1077_doctor_codex_status_khong_shebang` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX |  |
| 31 | `r1077_llm_khong_shebang_ten_tran_giai_PATH` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX |  |
| 32 | `r1077_PATH_rong_khong_bo_qua_wrapper_dau` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX |  |
| 33 | `r1077_cwd_dai_khong_keo_dai_duong_da_chay_duoc` | bỏ qua | bỏ qua | qua | BO QUA can getcwd Linux dai hon PATH_MAX |  |
| 34 | `r1077_PATH_hop_dong_glibc` | bỏ qua | bỏ qua | qua | BO QUA can Linux (ETXTBSY, glibc) |  |
| 35 | `r802_cai_rg_windows_chon_ban_chay_duoc` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r802 |
| 36 | `r802_hook_linux_rg_hong_van_thu_cargo` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r802 |
| 37 | `r802_hook_windows_khong_cai_in_dung_lenh` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r802 |
| 38 | `r1474_thieu_chuan_bi_thi_cai_dung_mot_lan` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r1474 |
| 39 | `r1474_du_het_khong_cai_gi` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r1474 |
| 40 | `r1474_trinh_cai_xanh_ma_do_lai_thieu_la_CHUA_DAT` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r1474 |
| 41 | `r1474_cong_cu_tuy_chon_thieu_khong_cai` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r1474 |
| 42 | `r1474_cong_cu_vang_khoi_ket_qua_do_la_thieu` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r1474 |
| 43 | `r1474_ket_qua_do_hong_la_KHONG_DO_DUOC` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r1474 |
| 44 | `r1474_do_hong_khong_pip_ruff` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r1474 |
| 45 | `r1474_ten_la_trong_ban_ke_la_KHONG_DO_DUOC` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r1474 |
| 46 | `r1474_hai_cong_cu_thieu_cai_ca_hai` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r1474 |
| 47 | `r1474_ruff_lech_ban_ghim_thi_pip_dung_ban` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r1474 |
| 48 | `r1474_hai_ban_ghim_ruff_la_KHONG_DO_DUOC` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r1474 |
| 49 | `r1474_ruff_tran_lech_chi_canh_bao` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r1474 |
| 50 | `r1474_probe_ruff_tran_treo_bi_cat` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r1474 |
| 51 | `r1474_trinh_cai_lo_TERM_van_bi_giet` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r1474 |
| 52 | `r1474_het_ngan_sach_khong_cai` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r1474 |
| 53 | `r1474_bien_tran_khong_phai_so_dung_mac_dinh` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r1474 |
| 54 | `r1474_tran_bang_0_ve_mac_dinh_so_0_dau_la_thap_phan` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r1474 |
| 55 | `r831_cai_rg_linux_chon_ban_chay_duoc` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX |  |
| 56 | `r831_cai_rg_macos_chon_ban_chay_duoc` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX |  |
| 57 | `r831_cai_rg_linux_python_ham_ke_thua` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX |  |
| 58 | `r831_cai_rg_macos_python_ham_ke_thua` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX |  |
| 59 | `r1078_ham_python_khong_phai_python_khong_duoc_goi` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX |  |
| 60 | `r1078_py_dung_lai_khong_tuyet_doi_phai_thoat_4` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX |  |
| 61 | `r1079_n13_do_bash_cung_phai_loc_env_cha` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r1079 |
| 62 | `r858_cai_linux_chon_ban_chay_duoc` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r858 |
| 63 | `r1404_cai_apt_update_roi_thu_lai` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX |  |
| 64 | `r1479_gian_cach_va_so_lan` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX |  |
| 65 | `r1479_thu_tu_sleep_update_va_ten_kenh` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX |  |
| 66 | `r1479_sleep_hong_van_cai_lai_va_giu_ma_lan_cuoi` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX |  |
| 67 | `r1479_bien_hong_ve_mac_dinh` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX |  |
| 68 | `r1479_khong_phai_apt_khong_thu_lai` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX |  |
| 69 | `r1479_kenh_rieng_tung_lan_thu_lai` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX |  |
| 70 | `r1479_source_khong_lot_bien` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX |  |
| 71 | `r1404_thu_lai_chot_chi_tiet` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX |  |
| 72 | `r858_cai_macos_chon_ban_chay_duoc` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r858 |
| 73 | `r858_cai_windows_chon_ban_chay_duoc` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r858 |
| 74 | `r858_cai_python_khong_in_thu_muc_ban_hong` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r858 |
| 75 | `r886_n3_chi_python3_DAT_va_do_dung_interpreter` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r886 |
| 76 | `r886_n1_bo_qua_tep_khong_thuc_thi` | bỏ qua | bỏ qua | qua | BO QUA X_OK khong co nghia tren Windows | nhóm r886 |
| 77 | `r858_bat_buoc_bash_khong_dua_rg_hong_len_dau` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r858 |
| 78 | `r868_kenh_rieng_khong_doc_stdout_trinh_cai` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r868 |
| 79 | `r868_writer_muon_khong_lam_treo` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r868 |
| 80 | `r868_khong_bo_chon_doc_dong_cuoi` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r868 |
| 81 | `r868_doc_kenh_hong_thi_dung` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r868 |
| 82 | `r868_ghi_kenh_hong_thi_dung` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r868 |
| 83 | `r868_don_kenh_khi_loi` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r868 |
| 84 | `r868_vong_duyet_ung_vien` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r868 |
| 85 | `r1045_cong_cu_tuy_chon_vang_mat_khong_duoc_nhan_giu_path` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r1045 |
| 86 | `r1045_bat_buoc_cong_cu_tuy_chon_thieu_khong_chan_cong_cu_sau` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r1045 |
| 87 | `r1045_bat_buoc_cong_cu_bat_buoc_hong_van_dung` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r1045 |
| 88 | `r1045_bat_buoc_kiem_cuoi_luot_source_hong_thi_dung_ca_loat` | bỏ qua | bỏ qua | qua | BO QUA shell POSIX | nhóm r1045 |
| 89 | `t156_con_song_esrch_va_mien_loi_proc_stat_theo_nhan` | bỏ qua | bỏ qua | qua | bo qua: nhanh /proc chi co tren Linux |  |
| 90 | `t157_giet_cay_khi_stat_EACCES_van_tron_ven` | bỏ qua | bỏ qua | qua | bo qua: nhanh /proc chi co tren Linux |  |
| 91 | `r743_con_song_tham_do_bang_stat_giu_errno_moi_phien_ban` | bỏ qua | bỏ qua | qua | bo qua: nhanh /proc chi co tren Linux |  |
| 92 | `t158_comm_hong_SAU_luc_sinh_qua_han_khong_duoc_124_khi_con_song` | bỏ qua | bỏ qua | qua | bo qua: comm/prctl/proc chi co tren Linux |  |
| 93 | `t159_chuong_trinh_ten_tieng_Viet_qua_han_phai_giet_duoc` | bỏ qua | bỏ qua | qua | bo qua: comm/proc chi co tren Linux |  |
| 94 | `t160_giet_cay_chau_setsid_comm_hong_phot_lo_SIGTERM` | bỏ qua | bỏ qua | qua | bo qua: setsid/proc chi co tren Linux |  |
| 95 | `t161_giet_cay_me_da_thoat_chau_cung_nhom_comm_hong` | bỏ qua | bỏ qua | qua | bo qua: nhom tien trinh/proc chi co tren Linux |  |
| 96 | `r927_lay_mau_that_thay_sandbox_sau_exec_va_khong_doc_environ` | bỏ qua | bỏ qua | qua | can /proc cua Linux | ca lai |
| 97 | `r927_lay_mau_loi_doc_va_danh_tinh_doi_khong_bi_nuot` | bỏ qua | bỏ qua | qua | can /proc cua Linux | ca lai |
| 98 | `r927_canh_cha_doi_giua_hai_luot_quet` | bỏ qua | bỏ qua | qua | can /proc cua Linux | ca lai |
| 99 | `r1105_cha_zombie_ve_to_tien` | bỏ qua | bỏ qua | qua | can /proc cua Linux |  |
| 100 | `r1105_chuyen_cha_xuyen_luot` | bỏ qua | bỏ qua | qua | can /proc cua Linux |  |
| 101 | `r1105_tha_doc_lai_chuoi_to_tien` | bỏ qua | bỏ qua | qua | can /proc cua Linux |  |
| 102 | `r1105_tien_trinh_that_ve_subreaper` | bỏ qua | bỏ qua | qua | can prctl(PR_SET_CHILD_SUBREAPER) cua Linux |  |
| 103 | `r927_cmdline_tho_giu_doi_so_rong_qua_bo_giai_ma_that` | bỏ qua | bỏ qua | qua | phan _quet can /proc cua Linux | ca lai |
| 104 | `r927_lenh_run_ghi_effort_va_sandbox_vao_run_json` | bỏ qua | bỏ qua | qua | phan sandbox can /proc cua Linux (effort va KHONG_DO_DUOC ngoai Linux da do o tren) | ca lai |
| 105 | `r1252_ghi_qua_dir_fd` | bỏ qua | bỏ qua | qua | bo qua: nen khong co dir_fd/O_NOFOLLOW (Windows dung nhanh du phong, xem _ghi_tep_0600) | ca lai |
| 106 | `r1252_status_va_chu_ky_byte_la` | bỏ qua | bỏ qua | qua | bo qua ve status: Windows khong tao duoc ten tep byte khong phai UTF-8 | ca lai |
| 107 | `r1252_doi_to_tien_thu_muc_luot` | bỏ qua | bỏ qua | qua | bo qua: nen tu choi doi ten thu muc luot dang mo tep (do A10) | ca lai |
| 108 | `r1252_mo_thu_muc_luot_dung_mot_lan` | bỏ qua | bỏ qua | qua | bo qua: nen khong co dir_fd | ca lai |
| 109 | `r1252_bam_tep_khong_theo_lien_ket` | bỏ qua | bỏ qua | qua | bo qua: nen khong co FIFO/O_NOFOLLOW | ca lai |
| 110 | `r1335_giu_argv0_goc_khi_ghim_tep` | bỏ qua | bỏ qua | qua | BO QUA r1335_argv0: Windows van thay argv[0] bang duong da bam (venv Windows mac dinh la ban sao) |  |
| 111 | `r1335_F4_ung_vien_exec_hong_sang_ung_vien_ke` | bỏ qua | bỏ qua | qua | BO QUA r1335_F4: shebang/errno exec la khai niem POSIX (nhanh chon ung vien dung chung, do tren Linux) |  |
