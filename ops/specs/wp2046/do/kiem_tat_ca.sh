#!/usr/bin/env bash
# Áp tiêu chí mục 6 (đặc tả r3) lên các log đã lưu trong log/, với rc ghi ở các tệp tsv. Chạy: bash kiem_tat_ca.sh
# Mỗi dòng `CA <tên>` kèm output của kiem_out.py; dòng cuối `TONG: <đạt>/<tổng>`.
cd "$(dirname "$0")" || exit 2
K="python3 -I kiem_out.py"; dat=0; tong=0
R() { awk -F'\t' -v b="$2" -v k="$3" '$1==b && index($2,k){print $3; exit}' "$1"; }
ca() { local ten=$1; shift; tong=$((tong+1)); echo "CA $ten"; if $K "$@"; then dat=$((dat+1)); fi; }
PE="PermissionError: [Errno 13] Permission denied: '"
L886="LAP r886_n3_chi_python3_DAT_va_do_dung_interpreter:"
HG="  HONG r886_n3_chi_python3_DAT_va_do_dung_interpreter: $PE"
GT="/pr9001-thu-provenance/danh-gia-gate-output-44669622916.txt'"
DL='498/498 ca DA CHAY QUA (tong 500, bo qua 2, hong 0) - KHONG DU: 2 ca BO QUA, chua do gi'
for b in thu-rw thu-ro; do
  ca "$b idiom" log/$b._claude_dev_idiom_py_test_py.log "$(R thu-ad228f0.tsv $b idiom)" 0 --co 'nền: 7/7 đạt · BỎ QUA: 0' --co 'TỔNG: ĐẠT'
  ca "$b launcher" log/$b._claude_dev_launcher_test_py.log "$(R thu-ad228f0.tsv $b launcher_test)" 0 --co "$DL" --dau '  BO QUA ' 2 \
     --dau '  BO QUA t62_qua_han_ma_khong_giet_het_cay_phai_tra_125:' 1 --dau '  BO QUA r484_g4_windows_sid_alias_identity:' 1 --dau '  HONG ' 0
  ca "$b gate" log/$b.ops_gate_output_doi_chieu_test_py.log "$(R thu-ad228f0.tsv $b gate_output)" 0 --co 'CA: 85/85 dat' --co 'DOT BIEN: 247/247 bi giet dung ly do' --co2 'TONG: DAT' --dau '[HONG:' 0
  ca "$b canh_do" log/$b.ops_canh_do_lien_tiep_test_py.log "$(R thu-ad228f0.tsv $b canh_do)" 0 --co 'CA: 55/55 dat' --co 'DOT BIEN: 122/122 bi giet dung ly do' --co 'TONG: DAT'
  ca "$b l886" log/tt.$b.l886.log "$(R tap-trung.tsv $b l886)" 0 --co "$L886 1/1 qua, 0 bo qua, 0 hong"
  for g in a123_thu_tu_va_dinh_dang w14_dung_muc_kiem_ho_so_thu_muc; do
    ca "$b $g" log/tt.$b.$g.log "$(R tap-trung.tsv $b ${g%%_*})" 0 --chi-lf
  done
done
# đối chứng base `ro` (mục 2) — log ở 0880408
ca "ro idiom" log/ro._claude_dev_idiom_py_test_py.log "$(R nen-0880408.tsv ro idiom)" 1 --dau 'PermissionError:' 1 --mau "$PE" "/.claude/skills/cross-review/SKILL.md'" 1 --khong 'TỔNG: ĐẠT'
ca "ro launcher" log/ro._claude_dev_launcher_test_py.log "$(R nen-0880408.tsv ro launcher_test)" 1 --co '497/498 ca DA CHAY QUA (tong 500, bo qua 2, hong 1) - KHONG DU: 2 ca BO QUA, chua do gi' --dau '  HONG ' 1 --mau "$HG" "/kho/ops/cong_cu.py'" 1
ca "ro gate" log/ro.ops_gate_output_doi_chieu_test_py.log "$(R nen-0880408.tsv ro gate_output)" 1 --dau '[HONG:' 2 --mau "[HONG:a123_thu_tu_va_dinh_dang:$PE" "$GT]" 1 --mau "[HONG:w14_dung_muc_kiem_ho_so_thu_muc:$PE" "$GT]" 1 --co 'CA: 83/85 dat' --co 'DOT BIEN: 239/247 bi giet dung ly do' --co 'TONG: DO'
ca "ro canh_do" log/ro.ops_canh_do_lien_tiep_test_py.log "$(R nen-0880408.tsv ro canh_do)" 1 --dau 'PermissionError:' 1 --mau "$PE" "/.github/workflows/canh-do-lien-tiep.yml'" 1 --khong 'TONG: DAT'
# N3
ca "M_S1" log/m_idiom._claude_dev_idiom_py_test_py.log "$(R dot-bien.tsv m_idiom idiom)" 1 --dau 'PermissionError:' 1 --mau "$PE" "/.claude/skills/cross-review/SKILL.md'" 1 --khong 'TỔNG: ĐẠT'
ca "M_S2" log/tt.m.l886.log "$(R tap-trung.tsv m_launcher l886)" 1 --co "$L886 0/1 qua, 0 bo qua, 1 hong" --dau '  HONG ' 1 --mau "$HG" "/kho/ops/cong_cu.py'" 1
for g in a123_thu_tu_va_dinh_dang w14_dung_muc_kiem_ho_so_thu_muc; do
  ca "M_S3 $g" log/tt.m.$g.log "$(R tap-trung.tsv m_gate ${g%%_*})" 4 --mau "HONG:$g:$PE" "$GT" 1 --dau 'HONG:' 1 --dau 'DO:' 0
done
ca "M_S4" log/m_canh_do.ops_canh_do_lien_tiep_test_py.log "$(R dot-bien.tsv m_canh_do canh_do)" 1 --dau 'PermissionError:' 1 --mau "$PE" "/.github/workflows/canh-do-lien-tiep.yml'" 1 --khong 'TONG: DAT'
echo "TONG: $dat/$tong"
[ "$dat" -eq "$tong" ]
