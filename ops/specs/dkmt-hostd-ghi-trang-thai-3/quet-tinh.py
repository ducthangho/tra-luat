"""Phép quét tĩnh G18 (#1902 §6.5) trên supervisor.rs.

python quet-tinh.py <thư mục rust của skill>      kiểm bản thật, rồi kiểm các đột biến của G18 trên bản sao trong bộ nhớ
"""
import re, sys
from pathlib import Path

MAU = {r"save_host_state": 0, r"atomic_write_private\(": 1, r"read_host_state\(": 2, r"\bwrite_state\(": 2,
       r"fs::rename\(": 1, r"locks_intact\(": 1, r"fs::write\(": 0, r"\.output\(\)": 0, r"\.status\(\)": 0,
       r"run_with_timeout\(": 5, r"\bstop_tracked\(": 3, r"\bstop_bridge\(": 5, r"\.check\(": 12, r"\bEXIT_WAIT\b": 2,
       r"\.parent\(\)": 1}  # chỉ trong state_dir (review mã lượt 1, F02)
THU_TU = r"(QueryFullProcessImageName|GetExitCodeProcess|WaitForSingleObject)W?\(h, "


def quet(sup):
    """Đếm dòng khớp ở phần mã trước ca. Trả danh sách chỗ lệch."""
    dong = [re.sub(r"\s*//.*", "", d) for d in sup.split("\nmod tests {")[0].split("\n")]
    dem = {m: sum(len(re.findall(m, d)) for d in dong) for m in MAU}
    lech = [f"{m}: {dem[m]}, đòi {n}" for m, n in MAU.items() if dem[m] != n]
    # hai dòng phải nằm đúng chỗ, không chỉ đúng số lượng
    i = next((k for k, d in enumerate(dong) if "fs::rename(" in d), None)
    if i is None or not any("locks_intact(" in d for d in dong[max(0, i - 3):i + 1]):
        lech.append("locks_intact không đứng ngay trước fs::rename")
    if not re.search(r"(?m)^\s*(super::)?stop_bridge\(.*\bEXIT_WAIT\)", "\n".join(dong)):
        lech.append("bản thật không truyền EXIT_WAIT cho stop_bridge")
    hoi = re.findall(THU_TU, "\n".join(dong))
    if hoi != ["QueryFullProcessImageName", "GetExitCodeProcess", "WaitForSingleObject"]:
        lech.append(f"thứ tự hỏi: {hoi}")
    return lech


def thay(chu, cu, moi):
    assert re.search(cu, chu), f"mẫu đột biến không khớp: {cu}"
    return re.sub(cu, lambda _: moi, chu, count=1)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sup = (Path(sys.argv[1]) / "dkmt-hostd/src/supervisor.rs").read_text("utf-8")
    lech = quet(sup)
    print("bản thật:", lech or "khớp")
    them = lambda d: sup.replace("\nmod tests {", f"\nfn them() {{\n    {d}\n}}\nmod tests {{", 1)
    hoi = [m.group(0) for m in re.finditer(r"(?m)^.*(?:QueryFullProcessImageName|GetExitCodeProcess)W?\(h, .*$", sup)]
    dao = sup.replace(hoi[0], "\0").replace(hoi[1], hoi[0]).replace("\0", hoi[1]) if len(hoi) == 2 else sup
    DB = {"thêm một lời gọi fs::write": them('fs::write(p, b"");'),
          "đọc trạng thái bằng read_host_state ở lệnh ghi": them("let st = read_host_state(path);"),
          "gọi icacls không có hạn chờ": them('Command::new("icacls").output();'),
          "xoá một lời gọi so danh tính": thay(sup, r"(?m)^.*\.check\(.*\n", ""),
          "thêm một lời gọi stop_tracked": them("stop_tracked(pid, &TUNNEL_IMAGES);"),
          "đảo thứ tự hỏi trong process_image": dao,
          "truyền hạn khác EXIT_WAIT": thay(sup, r"(stop_bridge\([^\n]*), EXIT_WAIT\)", "stop_bridge(pid, port, secret, force, Duration::from_secs(9))")}
    DB["lấy thư mục cha không qua state_dir"] = sup.replace("!state_dir(path).is_some_and(", "!path.parent().is_some_and(", 1)
    bat = {t: quet(b) for t, b in DB.items()}
    for t, l in bat.items():
        print("BẮT" if l else "SỐNG", "|", t, "|", "; ".join(l))
    print(f"{sum(map(bool, bat.values()))}/{len(DB)}")
    sys.exit(bool(lech) or not all(bat.values()))
