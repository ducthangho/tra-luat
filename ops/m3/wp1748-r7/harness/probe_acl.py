#!/usr/bin/env python3
"""probe_acl.py - nhom B cua dac ta r7 muc 5.1: do xem fixture ACL cua `wp1342_native_seed_*` co can quyen admin khong.

Khong dung ma B/T. Tao mot tep tam, dat OWNER|DACL theo dung hai SDDL ma fixture `_acl1342` dung o r6
(owner = SID nguoi dung hien tai; DACL bao ve: nguoi dung + SY, va nguoi dung + SY + BA), bang cung chuoi lenh Win32
(ConvertStringSecurityDescriptorToSecurityDescriptorW -> GetSecurityDescriptorOwner/Dacl -> SetNamedSecurityInfoW
OWNER|DACL|PROTECTED_DACL). In JSON: nang_quyen, sid, va ma loi tung SDDL (0 = dat duoc). Chi chay tren Windows."""
import ctypes as c, ctypes.wintypes as w, json, os, subprocess, sys, tempfile


def main():
    if os.name != "nt":
        print(json.dumps(dict(loi="chi chay tren Windows")))
        return 2
    sid = subprocess.run(["whoami", "/user", "/fo", "csv", "/nh"], capture_output=True, text=True).stdout.strip().split(",")[-1].strip('"')
    a, k = c.WinDLL("advapi32", use_last_error=True), c.WinDLL("kernel32", use_last_error=True)
    V, D, S, PV, PB = c.c_void_p, w.DWORD, w.LPCWSTR, c.POINTER(c.c_void_p), c.POINTER(w.BOOL)
    k.LocalFree.argtypes, k.LocalFree.restype = [V], V
    for ten, args, kq in (("ConvertStringSecurityDescriptorToSecurityDescriptorW", [S, D, PV, V], w.BOOL),
                          ("GetSecurityDescriptorOwner", [V, PV, PB], w.BOOL), ("GetSecurityDescriptorDacl", [V, PB, PV, PB], w.BOOL),
                          ("SetNamedSecurityInfoW", [S, c.c_int, D, V, V, V, V], D)):
        getattr(a, ten).argtypes, getattr(a, ten).restype = args, kq
    kq = dict(nang_quyen=bool(c.windll.shell32.IsUserAnAdmin()), sid=sid, ket_qua={})
    for sddl in (f"O:{sid}D:P(A;;FA;;;{sid})(A;;FA;;;SY)", f"O:{sid}D:P(A;;FA;;;{sid})(A;;FA;;;SY)(A;;FA;;;BA)"):
        fd, p = tempfile.mkstemp(prefix="probe-acl-")
        os.close(fd)
        sd, owner, dacl, co = V(), V(), V(), w.BOOL()
        try:
            if not a.ConvertStringSecurityDescriptorToSecurityDescriptorW(sddl, 1, c.byref(sd), None):
                ma = c.get_last_error()
            elif not (a.GetSecurityDescriptorOwner(sd, c.byref(owner), c.byref(co)) and
                      a.GetSecurityDescriptorDacl(sd, c.byref(co), c.byref(dacl), c.byref(co))):
                ma = c.get_last_error()
            else:
                ma = a.SetNamedSecurityInfoW(p, 1, 5 | 0x80000000, owner, None, dacl, None)
        finally:
            if sd:
                k.LocalFree(sd)
            try:
                os.remove(p)
            except OSError:
                pass
        kq["ket_qua"][sddl] = int(ma)
    kq["can_admin"] = any(v == 5 for v in kq["ket_qua"].values()) and not kq["nang_quyen"]
    print(json.dumps(kq, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
