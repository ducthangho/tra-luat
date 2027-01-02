# M chạy tối đa 3 lượt liền nhau và T một lượt, cùng trạng thái, cùng lịch hỏng: fetch lần 1 hỏng, reset lần 2-3 dở vì z/ bất biến
# Dùng (root, tệp hệ thống có chattr, PATH có pwsh): bash doi-chung-m-t.sh <checkout T> <checkout nhánh hồ sơ>, đường dẫn tuyệt đối
set -u; W=$(mktemp -d); cd $W; export GIT_CONFIG_GLOBAL=/dev/null GIT_AUTHOR_NAME=x GIT_AUTHOR_EMAIL=x@x GIT_COMMITTER_NAME=x GIT_COMMITTER_EMAIL=x@x HTTPS_PROXY=http://127.0.0.1:9
mkdir -p lam/z lam/ops may; git init -q -b master lam; echo a>lam/a.txt; echo z>lam/z/b.txt; echo 'print("PY CHAY")'>lam/ops/don_rac.py; cp lam/ops/don_rac.py lam/ops/don_rac_may_boc.py; git -C lam add -A; git -C lam commit -qm 1
for v in M T; do mkdir -p $v; git clone -q lam $v/cong-cu 2>/dev/null; echo sua>$v/cong-cu/a.txt; echo "{\"remote\":\"$W/lam\",\"repo\":\"o/r\",\"goc\":[\"$W/may\"]}">$v/cau-hinh.json; done
sed 's/Start-Sleep 60/Start-Sleep 1/;s/\$Nghi = 60/$Nghi = 3/' $1/ops/don_rac_chay_may.ps1 > T/chay-may.ps1; cp $2/ops/specs/wp2244-p2/chay-may-20270101.ps1 M/chay-may.ps1; cp lam/ops/don_rac_may_boc.py M/
git -C lam rm -q a.txt; echo moi>lam/z/b.txt; git -C lam commit -qam 2
chattr +i M/cong-cu/z T/cong-cu/z || echo KHONG_CHATTR
mv lam giau; pwsh -NoProfile -File M/chay-may.ps1 >M.out 2>&1; echo "M1 rc=$? a=$(ls M/cong-cu/a.txt 2>/dev/null)"; mv giau lam
for i in 2 3; do pwsh -NoProfile -File M/chay-may.ps1 >>M.out 2>&1; echo "M$i rc=$? a=$(ls M/cong-cu/a.txt 2>/dev/null)"; done
mv lam giau; pwsh -NoProfile -File T/chay-may.ps1 >T.out 2>&1 & P=$!; until grep -qs 'lan 1' T.out; do sleep .1; done; mv giau lam; wait $P; echo "T rc=$? a=$(ls T/cong-cu/a.txt 2>/dev/null)"
chattr -i M/cong-cu/z T/cong-cu/z; diff -r -x .git M/cong-cu T/cong-cu && echo CAY_GIONG; grep -c 'PY CHAY' M.out T.out; grep -h 'LOI\|lan' M.out T.out
