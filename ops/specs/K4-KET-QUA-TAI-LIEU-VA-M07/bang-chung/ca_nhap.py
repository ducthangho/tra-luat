

@ca
def r1806_dong_fd_khi_doc_kq_nem():
    """M07 vế 2 (#1806): fd ghim của tệp kết quả đóng NGAY ở `finally`, cả đường thường lẫn khi `_doc_ket_qua` ném
    `BaseException`; giữ tham chiếu mạnh tới `_FdGhim` nên `__del__` không thể cứu. Không `dir_fd`: `dfd_kq` là None, ngoại lệ ra nguyên."""
    m, goc, gc_bat = _tai_launcher_thu(), None, gc.isenabled()
    goc, ghim = m._doc_ket_qua, []

    def gia(thu_muc, dfd, dt, nem=False):
        ghim.append(dfd)
        if dfd is not None:
            os.fstat(dfd)   # còn mở lúc vào: bắt đột biến đóng TRƯỚC khi đọc
        if nem:
            raise KeyboardInterrupt("tiem #1806")
        return goc(thu_muc, dfd, dt)
    try:
        gc.disable()
        for nem in (False, True):
            ghim.clear()
            m._doc_ket_qua = lambda a, b, c, nem=nem: gia(a, b, c, nem)
            with San() as s:
                try:
                    kq, ra = _r1695_trong(m, _r1252_kho(s), s / "runs", _R1695_LENH("pass")), None
                except KeyboardInterrupt as e:
                    kq, ra = None, e
            bang(len(ghim) == 1 and (ra is not None) == nem and (nem or kq[0] == 0), f"nem={nem}: ghim={len(ghim)} ra={ra!r} kq={kq!r}"[:300])
            g = ghim[0]
            if not m._CO_DIR_FD:
                bang(g is None, f"khong dir_fd ma dfd_kq={g!r}")
                continue
            dong = getattr(g, "da_dong", False) is True
            try:
                os.fstat(int(g)); ebadf = False
            except OSError as e:
                ebadf = e.errno == errno.EBADF
            bang(dong and ebadf, f"nem={nem}: fd ghim chua dong ngay (da_dong={dong} ebadf={ebadf})")
    finally:
        m._doc_ket_qua = goc
        for g in ghim:
            if g is not None:
                g.dong()
        ghim.clear()
        (gc.enable if gc_bat else gc.disable)()
