"""Bản tham chiếu của helper M3 (wp2191 r3): xếp kết quả một lượt `kiem-merge` vào tập ĐÓNG {dat, chan, kdd}; mọi thứ khác ném CliSapDo.

phan_loai(rc, out, err, h) -> ("dat", None) | ("chan", <thông điệp K2>) | ("kdd", <thông điệp K2>)
- `out`, `err` là bytes thô; giải mã UTF-8 nghiêm ngặt. Tách dòng bằng "\n", bỏ ĐÚNG một "\r" ở cuối mỗi dòng (CRLF), không strip khác.
- Ở bất kỳ luồng nào: dòng `Traceback (most recent call last):`, dòng bắt đầu `  MIỄN`, `  CẢNH BÁO` ⇒ CliSapDo (fixture không dùng miễn).
- rc 0: các dòng `out` bắt đầu `ĐỦ ĐIỀU KIỆN MERGE` đúng là [`ĐỦ ĐIỀU KIỆN MERGE trên <h>`]; không dòng nào ở hai luồng bắt đầu
  `  THIẾU  ` hay chứa `CHƯA ĐỦ ĐIỀU KIỆN MERGE` ⇒ dat.
- rc 12: `out` không có dòng bắt đầu `ĐỦ ĐIỀU KIỆN MERGE`, không có dòng `  THIẾU  `; trong `err` đúng một dòng bắt đầu `  THIẾU  `,
  dòng ấy bắt đầu `  THIẾU  K2 CI: `, và dòng khác rỗng cuối cùng của `err` bằng `CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu K2 CI` ⇒
  thông điệp = phần sau tiền tố; bắt đầu `KHÔNG ĐO ĐƯỢC: ` ⇒ kdd, còn lại chan.
- Mọi kết cục khác (rc khác, cấu trúc lệch) ⇒ CliSapDo.
Ca so trạng thái với kỳ vọng; chỉ lệch GIỮA ba trạng thái mới ném ChotWp2191(tên ca, chi tiết).
"""


class CliSapDo(Exception):
    pass


def _dong(b):
    try:
        s = b.decode("utf-8")
    except UnicodeDecodeError as ex:
        raise CliSapDo(f"UTF-8 hỏng: {ex}") from None
    ds = s.split("\n")
    if ds and ds[-1] == "":
        ds.pop()
    return [d[:-1] if d.endswith("\r") else d for d in ds]


def phan_loai(rc, out, err, h):
    o, e = _dong(out), _dong(err)
    for d in o + e:
        if d == "Traceback (most recent call last):" or d.startswith("  MIỄN") or d.startswith("  CẢNH BÁO"):
            raise CliSapDo(f"dòng ngoài tập đóng: {d!r}")
    du_o = [d for d in o if d.startswith("ĐỦ ĐIỀU KIỆN MERGE")]
    thieu_o = [d for d in o if d.startswith("  THIẾU  ")]
    thieu_e = [d for d in e if d.startswith("  THIẾU  ")]
    if rc == 0:
        if du_o == [f"ĐỦ ĐIỀU KIỆN MERGE trên {h}"] and not thieu_o and not thieu_e \
                and not any("CHƯA ĐỦ ĐIỀU KIỆN MERGE" in d for d in o + e):
            return ("dat", None)
        raise CliSapDo(f"rc 0 lệch cấu trúc: out={o[-3:]!r} err={e[-3:]!r}")
    if rc == 12:
        cuoi = [d for d in e if d]
        if not du_o and not thieu_o and len(thieu_e) == 1 and thieu_e[0].startswith("  THIẾU  K2 CI: ") \
                and cuoi and cuoi[-1] == "CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu K2 CI":
            msg = thieu_e[0][len("  THIẾU  K2 CI: "):]
            return ("kdd" if msg.startswith("KHÔNG ĐO ĐƯỢC: ") else "chan", msg)
        raise CliSapDo(f"rc 12 lệch cấu trúc: err={e[-4:]!r}")
    raise CliSapDo(f"rc {rc} ngoài tập đóng")
