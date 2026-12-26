"""Phát lại 551 lượt `gate` thật qua `phan_loai` của MỘT bản `ops/ci_duong_nhanh.py`. Không gọi mạng,
không ghi vào kho: object mà `git merge-tree --write-tree` sinh ra đi vào một thư mục tạm.

Dùng: python3 -B phat_lai.py <kho git có đủ OID> <thư mục ops chứa ci_duong_nhanh.py cần đo> [--gia-loi N]
`--gia-loi N` là phản chứng của chính script: lời gọi `git merge-tree` thứ N trong vòng phát lại bị trả rc 128, nên script phải ra rc 2.
rc 0 = ĐẠT: 551/551 lượt ra đúng cột `moi`; ba OID đã dùng đúng bằng `goc_so`, `dau`, `hop`; 0 lượt không đo được; và mọi lượt đường
nhanh chỉ đổi tệp thường dưới bốn thư mục hồ sơ (kiểm bằng `git diff-tree`, độc lập với bộ phân loại). rc 1 = ĐỎ: git
chạy được ở mọi lượt mà kết quả phân loại sai. rc 2 = KHÔNG ĐO ĐƯỢC, xét TRƯỚC rc 1: thiếu OID, không ghi được object tạm, hay có bất kỳ
lời gọi git nào ở bất kỳ lượt nào ném lỗi hoặc trả rc ngoài {0, 1}. Kết quả rc 2 không phải đạt và không phải đỏ; lệnh git lỗi được in ra.
"""
import collections
import os
import re
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HO_SO = re.compile(rb"ops/(?:land|leases|reviews|specs)/")
THUONG = (b"100644", b"000000")


def main(kho, thu_muc, tam, gia_loi=0):
    sys.path.insert(0, thu_muc)
    import ci_duong_nhanh as m
    dong = Path(__file__).with_name("bong-551.tsv").read_text(encoding="ascii").splitlines()
    luot = [dict(zip(dong[0].split("\t"), x.split("\t"))) for x in dong[1:]]
    oid = sorted({x[k] for x in luot for k in ("goc_su_kien", "goc_so", "dau", "hop")})
    ra = subprocess.run(["git", "-C", kho, "cat-file", "--batch-check"], input="\n".join(o + "^{commit}" for o in oid).encode(),
                        capture_output=True).stdout.splitlines()
    thieu = sum(1 for x in ra if x.endswith(b"missing"))
    if len(luot) != 551 or len(ra) != len(oid) or thieu:
        print(f"KHONG DO DUOC: {len(luot)} luot, {len(oid)} OID, thieu {thieu}")
        return 2
    os.environ["GIT_ALTERNATE_OBJECT_DIRECTORIES"] = subprocess.run(
        ["git", "-C", kho, "rev-parse", "--path-format=absolute", "--git-path", "objects"], capture_output=True, text=True, check=True).stdout.strip()
    os.environ["GIT_OBJECT_DIRECTORY"] = tam
    thu = subprocess.run(["git", "-C", kho, "merge-tree", "--write-tree", "--no-messages", luot[0]["goc_so"], luot[0]["dau"]], capture_output=True)
    if thu.returncode:
        print(f"KHONG DO DUOC: git merge-tree rc={thu.returncode}: {thu.stderr.decode('utf-8', 'replace').strip()[:200]}")
        return 2

    ha_tang, dem, khoa = [], [0], threading.Lock()

    def chay(lenh, **k):
        """`subprocess.run` cho bộ phân loại; ghi lại mọi lỗi thực thi git để tách khỏi sai kết quả phân loại."""
        try:
            r = subprocess.run(lenh, **k)
        except Exception as e:
            ha_tang.append(f"{lenh[:3]}: {type(e).__name__}")
            raise
        if "merge-tree" in lenh:
            with khoa:
                dem[0] += 1
                if dem[0] == gia_loi:
                    r = subprocess.CompletedProcess(lenh, 128, b"", b"gia loi")
        if r.returncode not in (0, 1):
            ha_tang.append(f"{lenh[:3]}: rc={r.returncode}")
        return r

    def mot(x):
        env = {m.BIEN_SU_KIEN: "pull_request", m.BIEN_GOC: x["goc_su_kien"], m.BIEN_DAU: x["dau"], m.BIEN_MERGE: x["hop"]}
        che_do, ly_do, env2 = m.phan_loai(env, chay, kho, tra_env=True)
        goc_dung = [(env2 or {}).get(k) for k in (m.BIEN_GOC, m.BIEN_DAU, m.BIEN_MERGE)] == [x["goc_so"], x["dau"], x["hop"]]
        ngoai = None
        if che_do == "duong_nhanh":
            d = subprocess.run(["git", "-C", kho, "diff-tree", "-r", "-z", "--raw", "--no-renames", x["goc_so"], x["hop"]],
                               capture_output=True, check=True).stdout.split(b"\0")[:-1]
            ngoai = sum(1 for h, p in zip(d[::2], d[1::2]) if not HO_SO.match(p) or h[1:7] not in THUONG or h[8:14] not in THUONG)
        return x["cu"], x["moi"], che_do, goc_dung, "KHONG DO DUOC" in ly_do, ngoai

    with ThreadPoolExecutor(6) as t:
        kq = list(t.map(mot, luot))
    for (cu, moi, chay, goc, kdd, ngoai), n in sorted(collections.Counter(kq).items(), key=str):
        print(f"{n}\tlog_cu={cu} log_moi={moi} chay={chay} ba_oid_dung={goc} khong_do_duoc={kdd} ngoai_ho_so={ngoai}")
    if ha_tang:
        print(f"KHONG DO DUOC: {len(ha_tang)} loi goi git loi, vd {ha_tang[0]}")
        return 2
    sai = sum(1 for cu, moi, chay, goc, kdd, ngoai in kq if chay != moi or not goc or kdd or ngoai)
    print(f"PHAT LAI: {len(kq) - sai}/{len(kq)} khop - {'DO' if sai else 'DAT'}")
    return 1 if sai else 0


if __name__ == "__main__":
    try:
        with tempfile.TemporaryDirectory(prefix="phat_lai_") as _tam:
            _rc = main(sys.argv[1], sys.argv[2], _tam, int(sys.argv[4]) if sys.argv[3:4] == ["--gia-loi"] else 0)
    except (OSError, subprocess.SubprocessError) as _e:
        print(f"KHONG DO DUOC: {type(_e).__name__}: {_e}")
        _rc = 2
    raise SystemExit(_rc)
