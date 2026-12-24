"""Sinh ops/gas_harness_cases.json cho wp1851 (moi ca mot dong). Ky vong viet tay tu doc ma 2.21.2q, khong lay tu bo khung."""
import json, sys
GSP = "PropertiesService.getScriptProperties()"
GPS = "kho.getProperties()"
def gp(k): return f'kho.getProperty({json.dumps(k)})'
def sp(k, v): return f'kho.setProperty({json.dumps(k)}, {json.dumps(v)})'
def ob(i): return f'SpreadsheetApp.openById({json.dumps(i)})'
CFG = "CONFIG.ROOT_FOLDER_ID"
def lst(nm_q, root):  # bo khung in doi so doi tuong voi khoa da sap xep
    a = {"fields": "files(id)", "includeItemsFromAllDrives": True, "pageSize": 1,
         "q": f"name='{nm_q}' and '{root}' in parents and trashed=false", "supportsAllDrives": True}
    return "Drive.Files.list(" + json.dumps(a, ensure_ascii=False, separators=(",", ":")) + ")"
def upd(i, root):
    return "Drive.Files.update({}, " + json.dumps(i) + ", null, " + json.dumps({"addParents": root, "removeParents": "root", "supportsAllDrives": True}, separators=(",", ":")) + ")"
def gid(i): return f"sach[{i}].getId()"
def ens(i): return f"ensureRegTabs_(sach[{i}])"
ROOT_UNSET = [GSP, gp("TL_ROOT_ID"), CFG]
LOI_REQ = "registryDocId kh\u00f4ng m\u1edf \u0111\u01b0\u1ee3c (profile): "

C = []
def ca(id, mo_ta, ham, doi_so, fx, **mong): C.append({"id": id, "mo_ta": mo_ta, "ham": ham, "doi_so": doi_so, "fx": fx, "mong": mong})

# props_
ca("P01", "props_ doc Script Properties mot lan khi cache null va giu vao V211_.props", "props_", [], {"props": {"A": "1"}},
   tra={"A": "1"}, la_v211_props=True, seq=[GSP, GPS], props_sau={"A": "1"}, v211_props_sau={"A": "1"})
ca("P02", "props_ dung cache, khong goi dich vu", "props_", [], {"props": {"A": "1"}, "v211_props": {"B": "2"}},
   tra={"B": "2"}, la_v211_props=True, seq=[], props_sau={"A": "1"}, v211_props_sau={"B": "2"})
ca("P03", "props_ voi cache la doi tuong rong van dung cache", "props_", [], {"props": {"A": "1"}, "v211_props": {}},
   tra={}, la_v211_props=True, seq=[], props_sau={"A": "1"}, v211_props_sau={})
ca("P04", "props_ voi kho rong tra doi tuong rong", "props_", [], {},
   tra={}, la_v211_props=True, seq=[GSP, GPS], props_sau={}, v211_props_sau={})
ca("P05", "props_: getProperties nem thi loi goc di ra, cache van null", "props_", [], {"props": {"A": "1"}, "nem": {"kho.getProperties#1": "het quota"}},
   nem={"thong_diep": "het quota", "goc": True}, seq=[GSP, GPS], props_sau={"A": "1"}, v211_props_sau=None)
ca("P06", "props_: getScriptProperties nem thi loi goc di ra", "props_", [], {"nem": {"PropertiesService.getScriptProperties#1": "chua cap quyen"}},
   nem={"thong_diep": "chua cap quyen", "goc": True}, seq=[GSP], props_sau={}, v211_props_sau=None)
# cfg_
ca("C01", "cfg_ tra gia tri co", "cfg_", ["K", "d"], {"props": {"K": "x"}},
   tra="x", seq=[GSP, GPS], props_sau={"K": "x"}, v211_props_sau={"K": "x"})
ca("C02", "cfg_ thieu khoa tra mac dinh", "cfg_", ["K", "d"], {"props": {"L": "x"}},
   tra="d", seq=[GSP, GPS], props_sau={"L": "x"}, v211_props_sau={"L": "x"})
ca("C03", "cfg_ chuoi rong tra mac dinh", "cfg_", ["K", "d"], {"props": {"K": ""}},
   tra="d", seq=[GSP, GPS], props_sau={"K": ""}, v211_props_sau={"K": ""})
ca("C04", "cfg_ null trong cache tra mac dinh", "cfg_", ["K", "d"], {"v211_props": {"K": None}},
   tra="d", seq=[], props_sau={}, v211_props_sau={"K": None})
ca("C05", "cfg_ so 0 trong cache giu nguyen 0 (khong ep thanh chuoi, khong ra mac dinh)", "cfg_", ["K", "d"], {"v211_props": {"K": 0}},
   tra=0, seq=[], props_sau={}, v211_props_sau={"K": 0})
ca("C06", "cfg_ chuoi false giu nguyen", "cfg_", ["K", 7], {"props": {"K": "false"}},
   tra="false", seq=[GSP, GPS], props_sau={"K": "false"}, v211_props_sau={"K": "false"})
ca("C07", "cfg_ khong truyen mac dinh, thieu khoa tra undefined", "cfg_", ["K"], {},
   tra={"$k": "undefined"}, seq=[GSP, GPS], props_sau={}, v211_props_sau={})
ca("C08", "cfg_ mac dinh false khi gia tri rong", "cfg_", ["K", False], {"v211_props": {"K": ""}},
   tra=False, seq=[], props_sau={}, v211_props_sau={"K": ""})
ca("C09", "cfg_: loi doc kho di ra nguyen loi goc", "cfg_", ["K", "d"], {"nem": {"kho.getProperties#1": "loi mang"}},
   nem={"thong_diep": "loi mang", "goc": True}, seq=[GSP, GPS], props_sau={}, v211_props_sau=None)
# rootId_
ca("R01", "rootId_ uu tien TL_ROOT_ID, khong doc CONFIG", "rootId_", [], {"props": {"TL_ROOT_ID": "ROOT_P"}},
   tra="ROOT_P", seq=[GSP, gp("TL_ROOT_ID")], props_sau={"TL_ROOT_ID": "ROOT_P"}, v211_props_sau=None)
ca("R02", "rootId_ thieu TL_ROOT_ID thi doc CONFIG.ROOT_FOLDER_ID", "rootId_", [], {},
   tra="ROOT_CFG", seq=ROOT_UNSET, props_sau={}, v211_props_sau=None)
ca("R03", "rootId_ TL_ROOT_ID rong thi doc CONFIG", "rootId_", [], {"props": {"TL_ROOT_ID": ""}, "config_root": "ROOT_C2"},
   tra="ROOT_C2", seq=ROOT_UNSET, props_sau={"TL_ROOT_ID": ""}, v211_props_sau=None)
ca("R04", "rootId_ khong dung cache V211_.props", "rootId_", [], {"v211_props": {"TL_ROOT_ID": "CACHE"}},
   tra="ROOT_CFG", seq=ROOT_UNSET, props_sau={}, v211_props_sau={"TL_ROOT_ID": "CACHE"})
ca("R05", "rootId_: getProperty nem thi loi goc di ra", "rootId_", [], {"nem": {"kho.getProperty#1": "khong doc duoc"}},
   nem={"thong_diep": "khong doc duoc", "goc": True}, seq=[GSP, gp("TL_ROOT_ID")], props_sau={}, v211_props_sau=None)
# qEsc_
for id, mo_ta, ds, kq in [
    ("Q01", "qEsc_ thoat nhay don", ["a'b"], "a\\'b"),
    ("Q02", "qEsc_ thoat gach nguoc", ["a\\b"], "a\\\\b"),
    ("Q03", "qEsc_ thoat gach nguoc truoc nhay don", ["\\'"], "\\\\\\'"),
    ("Q04", "qEsc_ null ra chuoi rong", [None], ""),
    ("Q05", "qEsc_ khong doi so ra chuoi rong", [], ""),
    ("Q06", "qEsc_ so 0 ra chuoi rong", [0], ""),
    ("Q07", "qEsc_ true ra chuoi true", [True], "true"),
    ("Q08", "qEsc_ giu nguyen nhay kep va khoang trang", ['  "x" '], '  "x" '),
    ("Q09", "qEsc_ thoat moi nhay don, khong chi dau thu nhat", ["a'b'c"], "a\\'b\\'c"),
    ("Q10", "qEsc_ thoat moi gach nguoc, khong chi dau thu nhat", ["a\\b\\c"], "a\\\\b\\\\c"),
]:
    ca(id, mo_ta, "qEsc_", ds, {}, tra=kq, seq=[], props_sau={}, v211_props_sau=None)
# regSS_
ca("S01", "regSS_ co registryDocId cua profile thi mo dung Sheet do, khong ghi gi", "regSS_", [], {"req": "SS_REQ", "sach": ["SS_REQ"]},
   tra={"$sach": "SS_REQ"}, seq=[GSP, ob("SS_REQ")], props_sau={}, v211_props_sau=None)
ca("S02", "regSS_ registryDocId mo hong thi nem loi boc, khong tim tiep", "regSS_", [], {"req": "SS_REQ", "props": {"TL_REGSHEET_ID": "SS_P"}, "sach": ["SS_P"]},
   nem={"thong_diep": LOI_REQ + "SS_REQ \u2014 khong mo duoc SS_REQ"}, seq=[GSP, ob("SS_REQ")], props_sau={"TL_REGSHEET_ID": "SS_P"}, v211_props_sau=None)
ca("S03", "regSS_ registryDocId: loi do gia boc nguyen thong diep", "regSS_", [], {"req": "SS_REQ", "sach": ["SS_REQ"], "nem": {"SpreadsheetApp.openById#1": "Access denied"}},
   nem={"thong_diep": LOI_REQ + "SS_REQ \u2014 Access denied"}, seq=[GSP, ob("SS_REQ")], props_sau={}, v211_props_sau=None)
ca("S04", "regSS_ TL_REGSHEET_ID mo duoc thi tra luon, khong ghi AUTO", "regSS_", [], {"props": {"TL_REGSHEET_ID": "SS_P", "TL_REGSHEET_ID_AUTO": "SS_A"}, "sach": ["SS_P", "SS_A"]},
   tra={"$sach": "SS_P"}, seq=[GSP, GSP, GPS, ob("SS_P")], props_sau={"TL_REGSHEET_ID": "SS_P", "TL_REGSHEET_ID_AUTO": "SS_A"}, v211_props_sau={"TL_REGSHEET_ID": "SS_P", "TL_REGSHEET_ID_AUTO": "SS_A"})
ca("S05", "regSS_ thieu TL_REGSHEET_ID thi doc TL_REGSHEET_ID_AUTO", "regSS_", [], {"props": {"TL_REGSHEET_ID_AUTO": "SS_A"}, "sach": ["SS_A"]},
   tra={"$sach": "SS_A"}, seq=[GSP, GSP, GPS, gp("TL_REGSHEET_ID_AUTO"), ob("SS_A")], props_sau={"TL_REGSHEET_ID_AUTO": "SS_A"}, v211_props_sau={"TL_REGSHEET_ID_AUTO": "SS_A"})
ca("S06", "regSS_ ID co nhung mo hong thi tim theo ten, thay thi ghi AUTO va xoa cache", "regSS_", [],
   {"props": {"TL_REGSHEET_ID_AUTO": "SS_CU"}, "tim": ["SS_F"], "sach": ["SS_F"]},
   tra={"$sach": "SS_F"},
   seq=[GSP, GSP, GPS, gp("TL_REGSHEET_ID_AUTO"), ob("SS_CU"), *ROOT_UNSET, lst("tra_luat_registry", "ROOT_CFG"), ob("SS_F"), gid("SS_F"), sp("TL_REGSHEET_ID_AUTO", "SS_F"), ens("SS_F")],
   props_sau={"TL_REGSHEET_ID_AUTO": "SS_F"}, v211_props_sau=None)
ca("S07", "regSS_ khong ID, khong thay thi tao Sheet, chuyen vao ROOT, ghi AUTO", "regSS_", [], {"props": {"TL_ROOT_ID": "ROOT_P"}, "tao_id": "SS_N"},
   tra={"$sach": "SS_N"},
   seq=[GSP, GSP, GPS, gp("TL_REGSHEET_ID_AUTO"), GSP, gp("TL_ROOT_ID"), lst("tra_luat_registry", "ROOT_P"), "SpreadsheetApp.create(\"tra_luat_registry\")",
        gid("SS_N"), GSP, gp("TL_ROOT_ID"), upd("SS_N", "ROOT_P"), gid("SS_N"), sp("TL_REGSHEET_ID_AUTO", "SS_N"), ens("SS_N")],
   props_sau={"TL_ROOT_ID": "ROOT_P", "TL_REGSHEET_ID_AUTO": "SS_N"}, v211_props_sau=None)
ca("S08", "regSS_ Drive tra khong co files thi coi nhu khong thay", "regSS_", [], {"tim": None},
   tra={"$sach": "SS_TAO"},
   seq=[GSP, GSP, GPS, gp("TL_REGSHEET_ID_AUTO"), *ROOT_UNSET, lst("tra_luat_registry", "ROOT_CFG"), "SpreadsheetApp.create(\"tra_luat_registry\")",
        gid("SS_TAO"), *ROOT_UNSET, upd("SS_TAO", "ROOT_CFG"), gid("SS_TAO"), sp("TL_REGSHEET_ID_AUTO", "SS_TAO"), ens("SS_TAO")],
   props_sau={"TL_REGSHEET_ID_AUTO": "SS_TAO"}, v211_props_sau=None)
ca("S09", "regSS_ ten Sheet tu cau hinh duoc thoat trong q", "regSS_", [], {"props": {"TL_REGSHEET_NAME": "reg'o\\x"}, "tim": ["SS_F"], "sach": ["SS_F"]},
   tra={"$sach": "SS_F"},
   seq=[GSP, GSP, GPS, gp("TL_REGSHEET_ID_AUTO"), *ROOT_UNSET, lst("reg\\'o\\\\x", "ROOT_CFG"), ob("SS_F"), gid("SS_F"), sp("TL_REGSHEET_ID_AUTO", "SS_F"), ens("SS_F")],
   props_sau={"TL_REGSHEET_NAME": "reg'o\\x", "TL_REGSHEET_ID_AUTO": "SS_F"}, v211_props_sau=None)
ca("S10", "regSS_ TL_REGSHEET_ID rong thi doc AUTO", "regSS_", [], {"props": {"TL_REGSHEET_ID": "", "TL_REGSHEET_ID_AUTO": "SS_A"}, "sach": ["SS_A"]},
   tra={"$sach": "SS_A"}, seq=[GSP, GSP, GPS, gp("TL_REGSHEET_ID_AUTO"), ob("SS_A")],
   props_sau={"TL_REGSHEET_ID": "", "TL_REGSHEET_ID_AUTO": "SS_A"}, v211_props_sau={"TL_REGSHEET_ID": "", "TL_REGSHEET_ID_AUTO": "SS_A"})
ca("S11", "regSS_ dung cache cho TL_REGSHEET_ID, chi goi getScriptProperties mot lan", "regSS_", [], {"v211_props": {"TL_REGSHEET_ID": "SS_C"}, "sach": ["SS_C"]},
   tra={"$sach": "SS_C"}, seq=[GSP, ob("SS_C")], props_sau={}, v211_props_sau={"TL_REGSHEET_ID": "SS_C"})
ca("S12", "regSS_: Drive.Files.list nem thi loi goc di ra, khong ghi AUTO", "regSS_", [], {"nem": {"Drive.Files.list#1": "Drive tam ngung"}},
   nem={"thong_diep": "Drive tam ngung", "goc": True},
   seq=[GSP, GSP, GPS, gp("TL_REGSHEET_ID_AUTO"), *ROOT_UNSET, lst("tra_luat_registry", "ROOT_CFG")], props_sau={}, v211_props_sau={})
ca("S13", "regSS_: setProperty nem thi loi goc di ra, cache khong bi xoa, khong goi ensureRegTabs_", "regSS_", [],
   {"tim": ["SS_F"], "sach": ["SS_F"], "nem": {"kho.setProperty#1": "quota ghi"}},
   nem={"thong_diep": "quota ghi", "goc": True},
   seq=[GSP, GSP, GPS, gp("TL_REGSHEET_ID_AUTO"), *ROOT_UNSET, lst("tra_luat_registry", "ROOT_CFG"), ob("SS_F"), gid("SS_F"), sp("TL_REGSHEET_ID_AUTO", "SS_F")],
   props_sau={}, v211_props_sau={})
ca("S14", "regSS_: ensureRegTabs_ nem thi loi goc di ra sau khi da ghi AUTO va xoa cache", "regSS_", [],
   {"tim": ["SS_F"], "sach": ["SS_F"], "nem": {"ensureRegTabs_#1": "khong tao duoc tab"}},
   nem={"thong_diep": "khong tao duoc tab", "goc": True},
   seq=[GSP, GSP, GPS, gp("TL_REGSHEET_ID_AUTO"), *ROOT_UNSET, lst("tra_luat_registry", "ROOT_CFG"), ob("SS_F"), gid("SS_F"), sp("TL_REGSHEET_ID_AUTO", "SS_F"), ens("SS_F")],
   props_sau={"TL_REGSHEET_ID_AUTO": "SS_F"}, v211_props_sau=None)
ca("S15", "regSS_: openById cua tep tim thay nem thi loi goc di ra, khong tao Sheet, khong ghi AUTO, cache con nguyen", "regSS_", [],
   {"tim": ["SS_F"], "sach": ["SS_F"], "nem": {"SpreadsheetApp.openById#1": "Access denied"}},
   nem={"thong_diep": "Access denied", "goc": True},
   seq=[GSP, GSP, GPS, gp("TL_REGSHEET_ID_AUTO"), *ROOT_UNSET, lst("tra_luat_registry", "ROOT_CFG"), ob("SS_F")],
   props_sau={}, v211_props_sau={})
ca("S16", "regSS_: Drive.Files.update nem sau create thi loi goc di ra, khong ghi AUTO, khong xoa cache, khong goi ensureRegTabs_", "regSS_", [],
   {"nem": {"Drive.Files.update#1": "khong chuyen duoc"}},
   nem={"thong_diep": "khong chuyen duoc", "goc": True},
   seq=[GSP, GSP, GPS, gp("TL_REGSHEET_ID_AUTO"), *ROOT_UNSET, lst("tra_luat_registry", "ROOT_CFG"), "SpreadsheetApp.create(\"tra_luat_registry\")",
        gid("SS_TAO"), *ROOT_UNSET, upd("SS_TAO", "ROOT_CFG")],
   props_sau={}, v211_props_sau={})
ca("S17", "regSS_ TL_REGSHEET_ID mo hong thi khong thu AUTO dang co, di thang tim theo ten", "regSS_", [],
   {"props": {"TL_REGSHEET_ID": "SS_HONG", "TL_REGSHEET_ID_AUTO": "SS_A"}, "tim": ["SS_F"], "sach": ["SS_A", "SS_F"]},
   tra={"$sach": "SS_F"},
   seq=[GSP, GSP, GPS, ob("SS_HONG"), *ROOT_UNSET, lst("tra_luat_registry", "ROOT_CFG"), ob("SS_F"), gid("SS_F"), sp("TL_REGSHEET_ID_AUTO", "SS_F"), ens("SS_F")],
   props_sau={"TL_REGSHEET_ID": "SS_HONG", "TL_REGSHEET_ID_AUTO": "SS_F"}, v211_props_sau=None)
ca("S18", "regSS_ khong thay thi tao Sheet voi ten tu cau hinh", "regSS_", [], {"props": {"TL_REGSHEET_NAME": "so rieng"}},
   tra={"$sach": "SS_TAO"},
   seq=[GSP, GSP, GPS, gp("TL_REGSHEET_ID_AUTO"), *ROOT_UNSET, lst("so rieng", "ROOT_CFG"), "SpreadsheetApp.create(\"so rieng\")",
        gid("SS_TAO"), *ROOT_UNSET, upd("SS_TAO", "ROOT_CFG"), gid("SS_TAO"), sp("TL_REGSHEET_ID_AUTO", "SS_TAO"), ens("SS_TAO")],
   props_sau={"TL_REGSHEET_NAME": "so rieng", "TL_REGSHEET_ID_AUTO": "SS_TAO"}, v211_props_sau=None)

out = "[\n"+ ",\n".join(json.dumps(c, ensure_ascii=False, separators=(",", ":")) for c in C) + "\n]\n"
open(sys.argv[1], "w", encoding="utf-8", newline="\n").write(out)
print(len(C), "ca")
