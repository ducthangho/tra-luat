#!/usr/bin/env python3
"""Proxy CONNECT lọc theo DANH SÁCH CHO PHÉP host, chuyển tiếp qua proxy gốc của container.

    python loc_proxy.py --cong 39001 --cho-phep api.deepseek.com --nhat-ky ket_noi.jsonl

Vì sao: proxy gốc của container gắn credential (GitHub, …) vào mọi request đi qua nó. Agent đánh giá chỉ được với tới
đúng host của model; mọi host khác bị từ chối (403) và ghi nhật ký. Chặn đường vòng (nối thẳng proxy gốc) là việc của
iptables theo uid, không phải của tệp này.
"""
from __future__ import annotations

import argparse
import json
import os
import socket
import threading
import time
from urllib.parse import urlparse


def _ghi(tep, **kv):
    with open(tep, "a", encoding="utf-8") as f:
        f.write(json.dumps({"luc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), **kv}) + "\n")


def _bom(a, b):
    try:
        while True:
            d = a.recv(65536)
            if not d:
                break
            b.sendall(d)
    except OSError:
        pass
    finally:
        for s in (a, b):
            try:
                s.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass


def xu_ly(con, cho_phep, goc, nhat_ky):
    try:
        dau = b""
        while b"\r\n\r\n" not in dau and len(dau) < 65536:
            phan = con.recv(4096)
            if not phan:
                return
            dau += phan
        dong = dau.split(b"\r\n", 1)[0].decode("latin-1")
        phuong_thuc, dich, *_ = dong.split(" ")
        host = dich.rsplit(":", 1)[0].lower() if phuong_thuc == "CONNECT" else (urlparse(dich).hostname or "")
        if phuong_thuc != "CONNECT" or host not in cho_phep:
            _ghi(nhat_ky, ket_qua="TU_CHOI", phuong_thuc=phuong_thuc, host=host)
            con.sendall(b"HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\n\r\n")
            return
        len_tren = socket.create_connection(goc, timeout=30)
        len_tren.sendall(dau)   # chuyển nguyên yêu cầu CONNECT cho proxy gốc; phản hồi của nó đi thẳng về client
        len_tren.settimeout(None)
        con.settimeout(None)
        _ghi(nhat_ky, ket_qua="CHO_PHEP", host=host)
        t = threading.Thread(target=_bom, args=(len_tren, con), daemon=True)
        t.start()
        _bom(con, len_tren)
        t.join()
    except (OSError, ValueError) as e:
        _ghi(nhat_ky, ket_qua="LOI", loi=f"{type(e).__name__}: {e}")
    finally:
        con.close()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--cong", type=int, required=True)
    p.add_argument("--cho-phep", action="append", required=True)
    p.add_argument("--nhat-ky", required=True)
    a = p.parse_args()
    u = urlparse(os.environ["HTTPS_PROXY"])
    goc = (u.hostname, u.port)
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("127.0.0.1", a.cong))
    s.listen(64)
    cho_phep = {h.lower() for h in a.cho_phep}
    _ghi(a.nhat_ky, ket_qua="MO", cong=a.cong, cho_phep=sorted(cho_phep))
    while True:
        con, _ = s.accept()
        threading.Thread(target=xu_ly, args=(con, cho_phep, goc, a.nhat_ky), daemon=True).start()


if __name__ == "__main__":
    main()
