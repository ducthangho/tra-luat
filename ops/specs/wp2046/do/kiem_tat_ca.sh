#!/usr/bin/env bash
# Áp tiêu chí mục 6 (đặc tả r4) lên các log đo r4 trong log-r4/, rc đọc từ do-r4.tsv. Chạy: bash kiem_tat_ca.sh
# Mỗi dòng `CA <tên>` kèm output của kiem_out.py; dòng cuối `TONG: <đạt>/<tổng>`.
cd "$(dirname "$0")" || exit 2
K="python3 -I kiem_out.py"; dat=0; tong=0
# rc của cặp (ban, nhan): khớp CHÍNH XÁC cả hai cột và phải có đúng một dòng; khác thì in rỗng (kiem_out.py trả rc 2).
R() { awk -F'\t' -v b="$1" -v n="$2" '$1==b && $2==n {c++; r=$3} END {if (c==1) print r}' do-r4.tsv; }
ca() { local ten=$1 ban=$2 nhan=$3; shift 3; tong=$((tong+1)); echo "CA $ten"; if $K "log-r4/$ban.$nhan.log" "$(R "$ban" "$nhan")" "$@"; then dat=$((dat+1)); fi; }
PE="PermissionError: [Errno 13] Permission denied: '"
GT="/pr9001-thu-provenance/danh-gia-gate-output-44669622916.txt'"
for b in thu-rw thu-ro; do
  ca "$b idiom" $b idiom 0 --co 'nền: 7/7 đạt · BỎ QUA: 0' --co 'TỔNG: ĐẠT'
  ca "$b gate" $b gate 0 --co 'CA: 85/85 dat' --co 'DOT BIEN: 247/247 bi giet dung ly do' --co2 'TONG: DAT' --dau '[HONG:' 0
  ca "$b canh_do" $b canh_do 0 --co 'CA: 55/55 dat' --co 'DOT BIEN: 122/122 bi giet dung ly do' --co 'TONG: DAT'
  for g in a123 w14; do ca "$b $g" $b $g 0 --chi-lf; done
done
# đối chiếu base: `rw` đạt, `ro` đỏ đúng chữ ký (mục 2)
ca "base-rw idiom" base-rw idiom 0 --co 'nền: 7/7 đạt · BỎ QUA: 0' --co 'TỔNG: ĐẠT'
ca "base-rw canh_do" base-rw canh_do 0 --co 'CA: 55/55 dat' --co 'DOT BIEN: 122/122 bi giet dung ly do' --co 'TONG: DAT'
for g in a123 w14; do ca "base-rw $g" base-rw $g 0 --chi-lf; done
ca "base-ro idiom" base-ro idiom 1 --dau 'PermissionError:' 1 --mau "$PE" "/.claude/skills/cross-review/SKILL.md'" 1 --khong 'TỔNG: ĐẠT'
ca "base-ro canh_do" base-ro canh_do 1 --dau 'PermissionError:' 1 --mau "$PE" "/.github/workflows/canh-do-lien-tiep.yml'" 1 --khong 'TONG: DAT'
ca "base-ro a123" base-ro a123 4 --mot-dong "HONG:a123_thu_tu_va_dinh_dang:$PE" "$GT"
ca "base-ro w14" base-ro w14 4 --mot-dong "HONG:w14_dung_muc_kiem_ho_so_thu_muc:$PE" "$GT"
# N3
ca "M_S1" m_idiom idiom 1 --dau 'PermissionError:' 1 --mau "$PE" "/.claude/skills/cross-review/SKILL.md'" 1 --khong 'TỔNG: ĐẠT'
ca "M_S3 a123" m_gate a123 4 --mot-dong "HONG:a123_thu_tu_va_dinh_dang:$PE" "$GT"
ca "M_S3 w14" m_gate w14 4 --mot-dong "HONG:w14_dung_muc_kiem_ho_so_thu_muc:$PE" "$GT"
ca "M_S4" m_canh_do canh_do 1 --dau 'PermissionError:' 1 --mau "$PE" "/.github/workflows/canh-do-lien-tiep.yml'" 1 --khong 'TONG: DAT'
echo "TONG: $dat/$tong"
[ "$dat" -eq "$tong" ]
