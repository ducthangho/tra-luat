#!/usr/bin/env bash
# ops/cai_cong_cu.sh <ten>|--bat-buoc — doc ops/cong_cu.yaml (G1), cai roi DO LAI,
# KHONG tin rc trinh cai (r244). Giu 2 tinh chat cua cai_actionlint.sh: ban ghim o MOT noi
# (YAML) · KHONG `command -v` roi thoat som (T5). Thu muc vua cai di qua KENH KET QUA rieng
# (`chon_thu_muc_chay_duoc`, wp868); cong thuc KHONG goi bo chon thi DONG CUOI stdout cua no
# la thu muc (vd cai_actionlint.sh); khong in duong dan (vd pip) thi `[ -d ]` tra sai an toan.
set -euo pipefail
KICH="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/$(basename -- "${BASH_SOURCE[0]}")"
GOC="$(cd -- "$(dirname -- "$KICH")/.." && pwd)"
cd -- "$GOC"  # cong thuc YAML la duong dan TUONG DOI; doc lap CWD nguoi goi
TEN="${1:-}"
[ -n "$TEN" ] || { echo "cai_cong_cu: thieu ten cong cu (vi du: actionlint)" >&2; exit 2; }
# Windows thuong chi co `python`; Linux/macOS co the chi co `python3` (CLAUDE.md).
# wp831 (Codex luot 3 F03): luot duoc `source` trong vong `--bat-buoc` cua CUNG shell DUNG LAI PY da ghim cua luot
# cha — chon lai o day se doc PATH ma cong thuc cong cu truoc vua doi (vd thu muc rg co Python thieu PyYAML). Dau hieu
# la bien shell KHONG export gan voi $$, va PY phai la MANG do luot cha tao.
# Codex luot 4 F04: dau den tu MOI TRUONG luon mang thuoc tinh export (va `exec` giu nguyen PID, nen so gia tri voi $$
# khong du) => bo dau ay truoc khi xet; PY vo huong tu moi truong khong bao gio duoc dung lai.
case "$(declare -p CAI_CONG_CU_PY_CUA 2>/dev/null)" in "declare -x"*) unset CAI_CONG_CU_PY_CUA ;; esac
if [ "${CAI_CONG_CU_PY_CUA:-}" = "$$" ] && [[ "$(declare -p PY 2>/dev/null)" == "declare -a"* ]]; then :
# wp1078 (review doc lap #832 F03 tai mo): chon bang `type -P` — CHI tep tren PATH. `command -v` thanh cong voi HAM
# (vd `BASH_FUNC_python%%` ke thua) va in TEN TRAN, nen phep ghim ben duoi tung khong ghim gi.
elif _PY_TEP="$(type -P python)"; then PY=("$_PY_TEP")
elif _PY_TEP="$(type -P python3)"; then PY=("$_PY_TEP")
elif _PY_TEP="$(type -P py)"; then PY=("$_PY_TEP" -3)
else echo "cai_cong_cu: khong tim thay python, python3 hay py" >&2; exit 4
fi
unset _PY_TEP
# wp831 (Codex luot 2 F03): PY[0] phai la duong dan tuyet doi. Cong thuc `rg.cai` goi checker duoi `PATH="$RG_D:$PATH"`,
# va dong kiem cuoi chay sau `export PATH="$DICH:$PATH"`: ten tran se doi sang Python cua thu muc ung vien (vd thieu
# PyYAML). wp1078: khong tuyet doi => DUNG (fail-close), ke ca PY dung lai tu luot cha; khong chay tiep voi ten tran.
case "${PY[0]}" in /*) ;; *) echo "cai_cong_cu: PY[0] khong phai duong dan tuyet doi: '${PY[0]}'" >&2; exit 4 ;; esac

# wp858 (L1, Q1): MOT bo chon thu muc cho cong thuc `cai` (duoc `eval` duoi day). `dirname "$(command -v X)"` in thu
# muc ban DAU PATH, ke ca ban HONG. Chuan DUY NHAT: CHINH `cong_cu.py kiem-tra --chi <ten>` bang PY da ghim (wp831 F03),
# khong loc `-f/-x/.exe` (ten tran chua DAT thi thu muc khong co <ten> khong doi phep tra ten — F858-02).
# wp868 (N1, Q1): ket qua ghi vao KENH RIENG `$KENH_KQ` (tep mktemp, bien KHONG export => trinh cai con khong biet duong
# dan), KHONG in ra stdout: stdout di chung voi trinh cai nen moi dong canh/LF deu thua (F858-03, 4 duong). Noi dung
# kenh: `GIU_PATH` (ten tran da DAT => khong doi PATH, Q3) hoac nhan + LF + thu muc (khong LF cuoi, doc nguyen van); nhan
# la `DICH`, hoac `DICH_WIN` khi bo chon THAT SU duoc goi voi `--win` (wp1488 r4). Kenh co byte NUL/0x01 => 7 (wp1488 r5).
# `--win`: ung vien qua `cygpath -u`; dong $GITHUB_PATH qua `cygpath -w` o script chinh, theo nhan `DICH_WIN` (wp1488 r4),
# chi khi ten tran chua DAT. Moi buoc
# hong => `return 1` TUONG MINH vi cong thuc chay voi `errexit` tat (F858-01/04).
# wp1045: "<ten> DAT" = `trang_thai` cua CHINH cong cu ay trong `kiem-tra --chi <ten> --json`, KHONG phai rc. `tong_hop`
# chi nang KHONG_DO_DUOC len trang_thai_tong khi `bat_buoc: true` (#498, hop dong #290) => cong cu tuy chon VANG MAT van
# rc=0. Tin rc la nhan `GIU_PATH` cho shellcheck khong co tren PATH (run 41069257658, windows-latest: bo chon khong thu
# `choco\bin`, khong ghi $GITHUB_PATH, buoc xanh roi `G5 probe` do). Ket qua JSON phai co DUNG MOT muc, dung ten.
cong_cu_json_dung() {  # <ten> <khoa> <gia tri JSON> — muc DUY NHAT cua <ten> trong `kiem-tra --chi` co <khoa> == <gia tri>
  local json
  json="$("${PY[@]}" "$GOC/ops/cong_cu.py" kiem-tra --chi "$1" --json 2>/dev/null)" || return 1
  printf '%s' "$json" | "${PY[@]}" -c 'import json, sys
c = json.load(sys.stdin).get("cong_cu") or []
sys.exit(0 if len(c) == 1 and c[0].get("ten") == sys.argv[1] and c[0].get(sys.argv[2]) == json.loads(sys.argv[3]) else 1)' \
    "$1" "$2" "$3" 2>/dev/null
}
cong_cu_dat() { cong_cu_json_dung "$1" trang_thai '"DAT"'; }  # <ten>

# wp1488 r6 (ops/specs/wp1488-r6.md B7, lop `thay-the-lenh-lam-mat-du-lieu`, Codex luot 4/5/8): MOT ham doc giu byte cho
# MOI ranh gioi dua dau ra vao bien tren duong du lieu toi PATH/$GITHUB_PATH (kenh, `cygpath -u`, `cygpath -w`, stdout roi
# ve). `$( )` cua Bash bo byte NUL (chi canh bao) va an moi LF duoi: doi NUL thanh 0x01 trong CUNG lan doc (pipefail: loi
# cua bat ky ve nao la loi doc), sentinel `x` giu LF duoi. Noi goi tu choi moi 0x01 TRUOC side effect, roi moi bo delimiter
# cua giao thuc cua minh. Khong mo nguon lan hai. allexport: go export ca ham.
_tl1488_doc() {  # <ten bien dich> <lenh> [doi so]...
  local _tl1488_ten="$1" _tl1488_v; shift
  _tl1488_v="$("$@" | tr '\000' '\001' && printf x)" || return 1
  printf -v "$_tl1488_ten" '%s' "${_tl1488_v%x}"
}
export -nf _tl1488_doc

chon_thu_muc_chay_duoc() {  # [--win] <ten> <ung vien>...
  local win="" ten d dich="" nhan
  [ -n "${KENH_KQ:-}" ] || { echo "cai_cong_cu: chon_thu_muc_chay_duoc chi chay duoi cai_cong_cu.sh (thieu KENH_KQ)" >&2; return 1; }
  if [ "${1:-}" = "--win" ]; then win=1; shift; fi
  ten="$1"; shift
  if cong_cu_dat "$ten"; then
    echo "cai_cong_cu: '$ten' ten tran da DAT, giu nguyen PATH" >&2
    printf 'GIU_PATH' > "$KENH_KQ" || { echo "cai_cong_cu: khong ghi duoc kenh ket qua" >&2; return 1; }
    return 0
  fi
  for d in "$@"; do
    if [ -n "$win" ]; then
      _tl1488_doc d cygpath -u "$d" || { echo "cai_cong_cu: cygpath -u hong cho ung vien cua '$ten'" >&2; return 1; }
      d="${d%$'\n'}"   # wp1488 r6 B1: bo DUNG MOT LF ket thuc dong; NUL/0x01, LF/CR con lai hay rong => loi nhu cygpath -u hong
      case "$d" in ""|*$'\001'*|*$'\n'*|*$'\r'*)
        echo "cai_cong_cu: cygpath -u tra dau ra sai dang cho ung vien cua '$ten' — tu choi" >&2; return 1 ;; esac
    fi
    if PATH="$d:$PATH" cong_cu_dat "$ten"; then dich="$d"; break; fi
  done
  [ -n "$dich" ] || { echo "cai_cong_cu: khong thu muc nao co '$ten' chay duoc" >&2; return 1; }
  # wp1488 (r3, B1): bo chon CHI ghi kenh. Dong $GITHUB_PATH do script chinh dung tu DICH cua lan doc kenh duy nhat, khi
  # luot CUOI thanh cong (xem `_tl1488_ghi_github_path`).
  # wp1488 r4 (B1, no WP1488-WIN-THEO-LENH): bo chon tu khai co `--win` qua NHAN kenh. r3 doan `--win` bang khop chuoi tren
  # `$LENH`, sai ca bon bien the (`"--win"` co nhay, tab, chuoi `--win` trong du lieu, nhanh `--win` khong chay).
  nhan=DICH; if [ -n "$win" ]; then nhan=DICH_WIN; fi
  printf '%s\n%s' "$nhan" "$dich" > "$KENH_KQ" || { echo "cai_cong_cu: khong ghi duoc kenh ket qua" >&2; return 1; }
}

if [ "$TEN" = "--bat-buoc" ]; then
  # PyYAML la bootstrap cua chinh ban ke. Ghim nay duoc t20 doi chieu voi YAML/CI;
  # khong the doc YAML de tim cong thuc cai khi module doc YAML chua ton tai.
  if ! "${PY[@]}" -c 'import yaml' 2>/dev/null; then
    if ! "${PY[@]}" -c 'import pip' 2>/dev/null; then
      "${PY[@]}" -m ensurepip --upgrade >/dev/null 2>&1 || true
    fi
    if ! "${PY[@]}" -c 'import pip' 2>/dev/null; then
      case "$(uname -s 2>/dev/null || true)" in
        Linux*)
          if command -v sudo >/dev/null 2>&1; then sudo apt-get update && sudo apt-get install -y python3-pip
          else apt-get update && apt-get install -y python3-pip
          fi ;;
        *) echo "cai_cong_cu: thieu pip; 'python -m ensurepip --upgrade' khong thanh cong" >&2; exit 6 ;;
      esac
    fi
    "${PY[@]}" -m pip install --quiet PyYAML==6.0.3
  fi
  BAT_BUOC=()
  # Windows: stdout cua python (text mode) la CRLF, `read -r` GIU `\r` => ten cong cu
  # thanh 'rg\r' va cong_cu.py tra "khong biet cong cu". Do that: run 33629605694 lane
  # windows-latest, batch rc=3 voi "khong biet cong cu 'batch-path-t21\r'". Cat CR o
  # phia DOC vi day la noi CRLF den; python phia kia khong doi duoc newline cua -c.
  while IFS= read -r cong_cu; do
    cong_cu="${cong_cu%$'\r'}"
    [ -n "$cong_cu" ] && BAT_BUOC+=("$cong_cu")
  done < <("${PY[@]}" -c '
import yaml
d=yaml.safe_load(open("ops/cong_cu.yaml", encoding="utf-8"))
print("\n".join(k for k,v in d["cong_cu"].items() if v["bat_buoc"] or v.get("chuan_bi")))')
  [ "${#BAT_BUOC[@]}" -gt 0 ] || { echo "cai_cong_cu: ban ke khong co cong cu bat buoc" >&2; exit 5; }
  # Gan ROI MOI go export: duoi `allexport` (`bash -a`, SHELLOPTS) chinh phep gan tu export lai, ke ca sau `unset`
  # hay `declare +x X=...` mot buoc (Codex luot 5: luot `source` cho rg thay dau export, xoa no, va bash chon lai Python).
  CAI_CONG_CU_PY_CUA=$$
  declare +x CAI_CONG_CU_PY_CUA  # chi cac luot `source` duoi day thay (xem khoi chon python); installer con khong thay
  for cong_cu in "${BAT_BUOC[@]}"; do
    # source de PATH do installer vua them ton tai o parent cho vong sau + probe cuoi.
    # KICH la path tuyet doi, khong dung lai $0 tu CWD cua caller.
    . "$KICH" "$cong_cu"
  done
  "${PY[@]}" "$GOC/ops/cong_cu.py" kiem-tra --json
  exit $?
fi
DAU_RA="$("${PY[@]}" "$GOC/ops/cong_cu.py" cai-lenh "$TEN")" || {
  echo "cai_cong_cu: '$TEN' khong co cong thuc cai tu dong cho nen nay" >&2
  exit 3
}
DAU_RA="${DAU_RA//$'\r'/}"  # cung ly do CRLF o tren: LENH/bien moi truong khong duoc mang \r
# #675: `| head -1` duoi pipefail = SIGPIPE khi head thoat truoc printf (do 2/3000; 20000 dong -> rc=141).
# Khai trien tham so khong co pipeline; do lai: ops/do_sigpipe.sh
LENH="${DAU_RA%%$'\n'*}"
while IFS= read -r dong; do
  case "$dong" in *=*) export "${dong?}" ;; esac
done < <(printf '%s\n' "$DAU_RA" | tail -n +2)

# wp868 (N1/N2, Q1/Q2): thu muc TAM rieng cho kenh ket qua + stdout trinh cai. Gan ROI MOI go export (allexport, nhu
# CAI_CONG_CU_PY_CUA): trinh cai con khong thay duong dan kenh. `rm` tuong minh sau khi doc; `trap` lo duong thoat loi
# (luot `source` cua --bat-buoc ghi de trap cua nhau, nen moi luot tu xoa thu muc cua no).
TAM_CAI="$(mktemp -d "${TMPDIR:-/tmp}/cai_cong_cu.XXXXXX")"
declare +x TAM_CAI
trap 'rm -rf -- "$TAM_CAI"' EXIT
KENH_KQ="$TAM_CAI/kq"
declare +x KENH_KQ
: > "$KENH_KQ"
# eval TREN LENH doc tu ban ke cua CHINH kho — khong phai dau vao nguoi dung/mang ngoai. Subshell `( )` + chuyen huong
# vao TEP thay cho `$( )`: bash chi cho subshell thoat, KHONG cho EOF cua stdout — tien trinh con chay nen giu stdout
# (writer muon) khong lam treo (N2), va moi gi no ghi sau do khong con duoc doc lam ket qua. `set +e`: giu ngu nghia
# `$( )` cu (errexit tat) — ma thoat la cua chuoi `&&`, cac `return 1` tuong minh cua bo chon la chot.
# wp1045 (M2): bo chon nay THU ung vien cho cong cu tuy chon vang mat, nen no co the hong o day; luot `source` cua --bat-buoc
# KHONG duoc dung vi cong cu `bat_buoc: false` (vd shellcheck dung truoc rg) — canh bao roi di tiep, `kiem-tra --json` toan bo
# cuoi vong quyet. Moi truong hop khac thoat DUNG ma cu (errexit truoc day thoat bang chinh ma cua lenh hong).
# Codex wp1045 luot 1 (P3): KHONG `( … ) || RC_CAI=$?` — `||` dat CA subshell vao ngu canh dieu kien, nen cong thuc tu bat lai
# `set -e` cung khong dung (base rc=1, ban `||` rc=0). Tat errexit o shell CHA, chay subshell o vi tri khong dieu kien, lay `$?`.
# wp1404: runner Ubuntu doi khi chua co danh sach goi apt => `apt-get install` bao "Unable to locate package" (do: 1/343 lan
# cai rg trong 19 luot gate, run 44347295196). Cong thuc trong cong_cu.yaml KHONG duoc sua (phan truoc ` && ` dau tien phai
# khop CONG_CU cua launcher.py), nen va o day: loi + lenh co `apt-get install` => `apt-get update` MOT lan roi chay lai
# DUNG MOT lan. Dong `eval` nam trong HAM goi hai lan, khong chep lai: bang dot bien wp868/wp1045 neo vao no va doi khop dung
# mot cho. Ham, khong vong + bien dem: lan `source` cua --bat-buoc khong de lai bien moi o shell goi (Codex wp1404 luot 2,
# P3). Ham goi o vi tri cau lenh doc lap nen ngu canh errexit nhu cu (wp1045 P3); truyen "$@" de cong thuc van thay
# tham so vi tri cua script/luot `source` nhu khi `eval` nam ngoai ham (luot 3, P3). Update loi khong dung script: loi cuoi
# cung la cua lan cai lai. Stdout cua update sang stderr: stdout cua script la JSON cua `kiem-tra` (luot 1, P2). Truoc khi
# chay lai: KENH MOI (duong dan khac; `export -n` vi allexport tu export phep gan — khong viet lai dong `declare` cua kenh dau, neo dot bien wp868 doi khop dung mot cho) va XOA tep stdout — tien trinh con cua
# lan dau con giu FD/duong dan cu thi ghi vao tep khong con ai doc (luot 1 P2 voi stdout, luot 2 P2 voi kenh).
_wp1404_chay_cong_thuc() {
set +e
( set +e; eval "$LENH" ) > "$TAM_CAI/stdout"
RC_CAI=$?
set -e
}
# wp1479 (CAI-APT-BACKOFF r1, ops/specs/cai-apt-backoff-r1.md): mot lan thu lai TUC THI khong du — do 19-11-2026, mirror
# security.ubuntu.com sap vai phut, ca lan dau lan lan thu lai deu `Connection failed` (run 44521507190, 44522844747; 5/500
# luot ci.yml tu 01-11 phai chay lai, ca 5 do o buoc cai rg). Nay thu lai toi da N lan (mac dinh 3), cho CHO*2^(k-1) giay
# truoc lan k (mac dinh 15/30/60). Moi lan giu DUNG cac chot wp1404: dong bao, update qua sudo dung nhanh, KENH MOI rieng
# tung lan, xoa stdout cu, chay lai qua `_wp1404_chay_cong_thuc "$@"`. Vong nam trong HAM voi bien `local` tien to rieng:
# luot `source` cua --bat-buoc chay trong shell CHA, khong duoc de lai/dung toi bien cua shell goi (Codex wp1404 luot 2).
# Bien dieu chinh: CAI_CONG_CU_THU_LAI (0..9), CAI_CONG_CU_CHO_GIAY (0..600); hong => mac dinh. `10#`: `08` la so BAT PHAN
# trong `$(( ))` va lam CHET script (bai hoc #1474 F1474-05).
_tl1479_so() {   # <gia tri> <mac dinh> <toi da> — so nguyen thap phan <= 3 chu so trong [0, toi da], khong thi mac dinh
  local _tl1479_v
  case "$1" in ''|*[!0-9]*) echo "$2"; return 0 ;; esac
  [ "${#1}" -le 3 ] || { echo "$2"; return 0; }
  _tl1479_v=$(( 10#$1 ))
  if [ "$_tl1479_v" -le "$3" ]; then echo "$_tl1479_v"; else echo "$2"; fi
}
# wp1547 (B1/B3, ops/specs/wp1547.md): stdout cua trinh cai chi nam o "$TAM_CAI/stdout" nen luot loi KHONG DO DUOC tu log
# (run 45685386364: choco thoat 0 ma khong co shim, khong biet vi sao). Luot loi in toi da 200 dong cuoi cua CHINH luot ay ra
# stderr, giua hai dong moc; doc tep loi => mot dong bao, khong doi ma thoat. Stdout cua script (JSON kiem-tra) khong doi.
_tl1547_in_stdout() {
  echo "cai_cong_cu: --- stdout trinh cai ($TEN) ---" >&2
  tail -n 200 -- "$TAM_CAI/stdout" >&2 2>/dev/null || echo "cai_cong_cu: khong doc duoc stdout trinh cai" >&2
  echo "cai_cong_cu: --- het stdout ---" >&2
}
# wp1547 (B2): choco tren windows-latest doi khi thoat 0 ma khong de lai shim (§1 dac ta) => thu lai theo dung khung #1479
# (tran N, cho CHO*2^(k-1), KENH MOI, xoa stdout cu), KHONG apt-get update. Ham rieng: khong cham dong neo cua vong apt.
_tl1547_thu_lai_choco() {
  local _tl1547_n _tl1547_cho _tl1547_k=0 _tl1547_s
  _tl1547_n="$(_tl1479_so "${CAI_CONG_CU_THU_LAI:-}" 3 9)"
  _tl1547_cho="$(_tl1479_so "${CAI_CONG_CU_CHO_GIAY:-}" 15 600)"
  while [ "$RC_CAI" -ne 0 ] && [ "$_tl1547_k" -lt "$_tl1547_n" ]; do
    _tl1547_k=$(( _tl1547_k + 1 ))
    _tl1547_s=$(( _tl1547_cho << (_tl1547_k - 1) ))
    _tl1547_in_stdout
    echo "cai_cong_cu: '$TEN' cai loi (rc=$RC_CAI); cho ${_tl1547_s}s roi thu lai choco lan $_tl1547_k/$_tl1547_n" >&2
    sleep "$_tl1547_s" || echo "cai_cong_cu: sleep ${_tl1547_s}s loi (rc=$?) — thu lai ngay" >&2
    KENH_KQ="$TAM_CAI/kq-thu-lai-$_tl1547_k"
    # wp1547 F1547-03: dong khac vong apt (`;`, chu thich cuoi dong) de cac neo dot bien wp1404 van khop DUNG MOT cho.
    export -n KENH_KQ; : > "$KENH_KQ"
    rm -f -- "$TAM_CAI/stdout"  # wp1547
    _wp1404_chay_cong_thuc "$@"  # wp1547
  done
}
export -nf _tl1547_in_stdout _tl1547_thu_lai_choco
_tl1479_thu_lai_apt() {
  local _tl1479_n _tl1479_cho _tl1479_k=0 _tl1479_s
  _tl1479_n="$(_tl1479_so "${CAI_CONG_CU_THU_LAI:-}" 3 9)"
  _tl1479_cho="$(_tl1479_so "${CAI_CONG_CU_CHO_GIAY:-}" 15 600)"
  while [ "$RC_CAI" -ne 0 ] && [ "$_tl1479_k" -lt "$_tl1479_n" ]; do
    _tl1479_k=$(( _tl1479_k + 1 ))
    _tl1479_s=$(( _tl1479_cho << (_tl1479_k - 1) ))
    echo "cai_cong_cu: '$TEN' cai loi (rc=$RC_CAI); cho ${_tl1479_s}s, apt-get update roi thu lai lan $_tl1479_k/$_tl1479_n" >&2
    # Codex luot 1 F1479-01: `sleep` hong/vang duoi `set -e` tung lam script thoat NGAY voi ma cua sleep (127/23), bo qua lan
    # cai lai va ma cua lan cai cuoi. Hong thi bao roi thu lai ngay (van trong tran N lan).
    sleep "$_tl1479_s" || echo "cai_cong_cu: sleep ${_tl1479_s}s loi (rc=$?) — thu lai ngay" >&2
    case "$LENH" in
      "sudo apt-get"*) sudo apt-get update -qq >&2 || echo "cai_cong_cu: apt-get update loi (bo qua, van thu lai)" >&2 ;;
      *) apt-get update -qq >&2 || echo "cai_cong_cu: apt-get update loi (bo qua, van thu lai)" >&2 ;;
    esac
    KENH_KQ="$TAM_CAI/kq-thu-lai-$_tl1479_k"
    export -n KENH_KQ
    : > "$KENH_KQ"
    _tl1547_in_stdout
    rm -f -- "$TAM_CAI/stdout"
    _wp1404_chay_cong_thuc "$@"
  done
}
_wp1404_chay_cong_thuc "$@"
if [ "$RC_CAI" -ne 0 ]; then
  case "$LENH" in
    *"apt-get install"*)
      _tl1479_thu_lai_apt "$@" ;;
    *"choco install"*)
      _tl1547_thu_lai_choco "$@" ;;
  esac
fi
# wp1488 (r3, ops/specs/wp1488-r3.md B2/B3/B5): chi luot CUOI thanh cong moi duoc them dong vao $GITHUB_PATH. Truoc day bo
# chon ghi thang trong luc chay cong thuc (no WP1404-GITHUB-PATH-LAN-LOI, Codex wp1404 luot 2 P3). r1/r2 dung them mot TEP CHO
# canh kenh, va ba luot Codex wp1488 deu tim ra ca bien moi quanh no (hai nguon su that, doc kenh hai lan, sai danh tinh,
# xuong dong, sai dang). r3 bo han tep cho: kenh doc DUNG MOT LAN ngay day khi `RC_CAI = 0`, va dong $GITHUB_PATH dung tu
# chinh DICH ay — doi bang `cygpath -w` khi nhan kenh la `DICH_WIN` (r4: bo chon tu khai, cung lan doc; KHONG doan tu `$LENH`).
# Duong dan co ky tu xuong dong / dong rong => tu choi (mot dong $GITHUB_PATH khong duoc tach thanh nhieu dong). Tu choi,
# `cygpath -w` loi hay ghi loi => coi nhu cai loi, di dung nhanh loi ben duoi (B3). Ham + bien `local`, go export ca ham
# lan `KQ` (allexport tu export moi phep gan va dinh nghia ham): luot `source` sau khong de lo cho tien trinh con.
_tl1488_ghi_github_path() {  # <DICH cua lan doc kenh duy nhat> <che do: win | rong>
  local _tl1488_w="$1"
  [ -n "${GITHUB_PATH:-}" ] || return 0
  case "$2" in
    win)
      # Codex wp1488 luot 4 (P3) + r6 B7: doc qua `_tl1488_doc` (giu LF duoi va dau vet NUL), bo DUNG MOT LF ket thuc dong
      # cua giao thuc, phan con lai de chot 0x01 / `\n` / `\r` ben duoi xet.
      _tl1488_doc _tl1488_w cygpath -w "$1" || { echo "cai_cong_cu: cygpath -w hong cho '$1'" >&2; return 1; }
      _tl1488_w="${_tl1488_w%$'\n'}" ;;
  esac
  case "$_tl1488_w" in
    *$'\001'*) echo "cai_cong_cu: dau ra cygpath -w co byte NUL hoac 0x01 — tu choi ghi \$GITHUB_PATH" >&2; return 1 ;;
  esac
  case "$1$_tl1488_w" in
    *$'\n'*|*$'\r'*) echo "cai_cong_cu: duong dan co ky tu xuong dong — tu choi ghi \$GITHUB_PATH" >&2; return 1 ;;
  esac
  [ -n "$_tl1488_w" ] || { echo "cai_cong_cu: dong \$GITHUB_PATH rong — tu choi ghi" >&2; return 1; }
  printf '%s\n' "$_tl1488_w" >> "$GITHUB_PATH" || { echo "cai_cong_cu: khong ghi duoc \$GITHUB_PATH" >&2; return 1; }
}
export -nf _tl1488_ghi_github_path
# F868-01 (Codex luot 1): `;` truoc `printf x` che loi doc kenh => kenh "rong" => roi ve stdout. Doc hong => DUNG.
# wp1488 r5 (ops/specs/wp1488-r5.md B2, no WP1488-NUL-KENH, Codex luot 5 P2): `$( )` cua Bash BO byte NUL (chi canh bao),
# nen `DICH_WIN\0\n<dir>` tung duoc nhan nhu `DICH_WIN\n<dir>`. r6: doc qua `_tl1488_doc` (B7; loi doc => 7), roi tu choi
# moi 0x01 TRUOC moi phan nhanh: khong ghi $GITHUB_PATH, khong goi cygpath.
if [ "$RC_CAI" -eq 0 ]; then
_tl1488_doc KQ cat -- "$KENH_KQ" || { echo "cai_cong_cu: khong doc duoc kenh ket qua" >&2; exit 7; }
export -n KQ
case "$KQ" in *$'\001'*) echo "cai_cong_cu: kenh ket qua co byte NUL hoac 0x01 — tu choi" >&2; exit 7 ;; esac
case "$KQ" in
  DICH$'\n'?*) _tl1488_ghi_github_path "${KQ#DICH$'\n'}" "" || RC_CAI=1 ;;
  DICH_WIN$'\n'?*) _tl1488_ghi_github_path "${KQ#DICH_WIN$'\n'}" win || RC_CAI=1 ;;
esac
fi
if [ "$RC_CAI" -ne 0 ]; then
  _tl1547_in_stdout
  if [ "${CAI_CONG_CU_PY_CUA:-}" = "$$" ] && cong_cu_json_dung "$TEN" bat_buoc false; then
    echo "cai_cong_cu: '$TEN' (bat_buoc: false) khong cai duoc (rc=$RC_CAI); --bat-buoc di tiep" >&2
    rm -rf -- "$TAM_CAI"
    return 0
  fi
  exit "$RC_CAI"
fi
# wp1488 r2: KQ da doc DUNG MOT LAN o tren (truoc nhanh loi); khong doc kenh lan hai.
case "$KQ" in
  GIU_PATH) DICH="" ;;
  DICH$'\n'?*) DICH="${KQ#DICH$'\n'}" ;;
  DICH_WIN$'\n'?*) DICH="${KQ#DICH_WIN$'\n'}" ;;
  "")  # cong thuc khong goi bo chon (pip, cai_actionlint.sh): dong cuoi stdout nhu truoc (N3)
    # wp1488 r6 (B7, §5): doc qua `_tl1488_doc`; byte NUL/0x01 => 7. Giao thuc "dong cuoi khong rong" giu nguyen: bo moi LF
    # cuoi nhu `$( )` cu (ten thu muc ket thuc bang LF khong bieu dien duoc qua stdout — gioi han da biet).
    _tl1488_doc KET_QUA_CAI cat -- "$TAM_CAI/stdout" || { echo "cai_cong_cu: khong doc duoc stdout cua cong thuc" >&2; exit 1; }
    case "$KET_QUA_CAI" in *$'\001'*) echo "cai_cong_cu: stdout cua cong thuc co byte NUL hoac 0x01 — tu choi" >&2; exit 7 ;; esac
    while [ "${KET_QUA_CAI%$'\n'}" != "$KET_QUA_CAI" ]; do KET_QUA_CAI="${KET_QUA_CAI%$'\n'}"; done
    DICH="$(printf '%s\n' "$KET_QUA_CAI" | tail -1)"
    DICH="${DICH%$'\r'}" ;;  # trinh cai Windows (choco) in CRLF; \r lam `[ -d ]` sai am tham
  *) echo "cai_cong_cu: kenh ket qua hong: $(printf '%q' "$KQ")" >&2; exit 7 ;;
esac
rm -rf -- "$TAM_CAI"
[ -d "$DICH" ] && export PATH="$DICH:$PATH"

# wp1045 (M2): goi TRUC TIEP mot cong cu => cai xong ma CHINH no chua DAT thi thoat 3 (KHONG_DO_DUOC) kem dong neu ten, ke ca
# khi `bat_buoc: false` lam kiem-tra rc=0. Codex luot 1 (P2): kiem cuoi KHONG duoc dung tran duoi `set -e` o nhanh nay — DO
# (rc=2) / bat buoc vang (rc=3) se thoat truoc chot. Luot `source` cua --bat-buoc (CAI_CONG_CU_PY_CUA = $$) giu hanh vi cu:
# dong kiem tran, rc khac 0 cham dut vong nhu truoc; cong cu tuy chon thieu (rc=0) khong chan cong cu dung sau no.
if [ "${CAI_CONG_CU_PY_CUA:-}" = "$$" ]; then
  "${PY[@]}" "$GOC/ops/cong_cu.py" kiem-tra --chi "$TEN" --json
else
  RC_KT=0
  "${PY[@]}" "$GOC/ops/cong_cu.py" kiem-tra --chi "$TEN" --json || RC_KT=$?
  if [ "$RC_KT" -ne 0 ] || ! cong_cu_dat "$TEN"; then
    echo "cai_cong_cu: '$TEN' chua DAT sau khi cai (trang_thai cua chinh no khac DAT; kiem-tra rc=$RC_KT)" >&2
    exit 3
  fi
fi
