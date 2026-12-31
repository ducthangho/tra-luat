"""Trợ giúp kiểm thử cô lập cho ops/tool_manager (wp2107 r1); chỉ stdlib và test_giao_dich."""
import ast, contextlib, importlib.util, pathlib, sys, types

__all__ = ["BiChan", "bo_chan", "chup", "kiem_ast", "nap_tep", "so_khop", "tam_modules"]
_TEP_GD = pathlib.Path(__file__).resolve().with_name("test_giao_dich.py")
_IMP_ANH_EM = frozenset(("kiem_ke", "ke_hoach", "giao_dich"))
_IMP_TUYET_DOI = _IMP_ANH_EM | frozenset(("hashlib", "json"))
_TEN_CAM = frozenset(("open input print eval exec compile breakpoint "
                      "getattr setattr delattr globals locals vars").split())
_DUNDER_GHI = frozenset(("__all__", "__slots__"))
_LA, _LA_TAG, _NUT_TAG = frozenset((type(None), bool, int, str, bytes)), object(), object()
_NUT_CO_NAME = (ast.AsyncFunctionDef, ast.ClassDef, ast.ExceptHandler, ast.MatchAs, ast.MatchStar,
                *(t for k in ("TypeVar", "ParamSpec", "TypeVarTuple") if (t := getattr(ast, k, None))))
_TYPE_ALIAS = getattr(ast, "TypeAlias", None)

def _doi(dk, ly_do):
    if not dk: raise ValueError(ly_do)
def _du(ten): return ten.startswith("__") and ten.endswith("__")
def _kiem_ten(ten): _doi(ten is None or (ten not in _TEN_CAM and not _du(ten)), f"dinh danh bi cam: {ten}")

@contextlib.contextmanager
def tam_modules(cap_nhat, xoa=()):
    """Tạm thay/bỏ khóa trong sys.modules; phục hồi đúng sự hiện diện và identity bằng is."""
    _doi(isinstance(cap_nhat, dict) and isinstance(xoa, tuple), "cap_nhat phai la dict, xoa la tuple")
    sao, bo = dict(cap_nhat), tuple(xoa)
    _doi(all(type(t) is str and bool(t) for t in (*sao, *bo)), "ten module phai la str khong rong")
    _doi(set(sao).isdisjoint(bo), "cap_nhat va xoa giao nhau")
    truoc = {k: (k in sys.modules, sys.modules.get(k)) for k in (*sao, *bo)}
    try:
        for k in bo: sys.modules.pop(k, None)
        sys.modules.update(sao)
        yield
    finally:
        for k, (co, cu) in truoc.items():
            if co: sys.modules[k] = cu
            else: sys.modules.pop(k, None)

def nap_tep(ten, duong):
    """Nạp tệp .py cục bộ theo đường dẫn tuyệt đối dưới đúng ten và trả lại slot ban đầu."""
    _doi(type(ten) is str and bool(ten), "ten module phai la str khong rong")
    tep = duong if isinstance(duong, pathlib.Path) else (pathlib.Path(duong) if type(duong) is str else None)
    _doi(tep is not None and tep.is_absolute() and tep.suffix == ".py", "can duong dan tuyet doi toi tep .py")
    spec = importlib.util.spec_from_file_location(ten, tep)
    if spec is None or spec.loader is None: raise ImportError(f"khong tao duoc spec cho {ten}")
    mod = importlib.util.module_from_spec(spec)
    with tam_modules({ten: mod}): spec.loader.exec_module(mod)
    return mod

def _nap_gd():
    truoc = {k for k in sys.modules if k.partition(".")[0] not in sys.stdlib_module_names}
    try:
        with tam_modules({"ke_hoach": None}): return nap_tep("_tl_ho_tro_test_giao_dich", _TEP_GD)
    finally:
        for k in [k for k in sys.modules if k not in truoc and k.partition(".")[0] not in sys.stdlib_module_names]:
            sys.modules.pop(k, None)

_GD = _nap_gd()
BiChan = _GD.BiChan

@contextlib.contextmanager
def bo_chan():
    """Bọc test_giao_dich.bo_chan tại B0, giữ đủ các điểm chặn và phục hồi patch."""
    with _GD.bo_chan() as dem: yield dem

def kiem_ast(ma):
    """Kiểm tĩnh AST nguồn Python hợp lệ; đạt trả None, vi phạm ném ValueError."""
    _doi(type(ma) is str, "ma phai la str")
    try: cay = ast.parse(ma)
    except (SyntaxError, ValueError) as exc: raise ValueError(f"cu phap Python khong hop le: {exc}") from exc
    ngan = [(cay, False)]
    while ngan:
        nut, trong_lop = ngan.pop()
        if isinstance(nut, (ast.Import, ast.ImportFrom)):
            la_from = isinstance(nut, ast.ImportFrom)
            _doi(not la_from or (nut.level == 1 and nut.module is None), "from import ngoai pham vi anh em")
            cho_phep = _IMP_ANH_EM if la_from else _IMP_TUYET_DOI
            for a in nut.names:
                _doi(a.name in cho_phep, f"import bi cam: {a.name}")
                _kiem_ten(a.asname)
        elif isinstance(nut, ast.Name):
            _doi(nut.id not in _TEN_CAM and (
                not _du(nut.id) or (nut.id == "__package__" and isinstance(nut.ctx, ast.Load))
                or (nut.id in _DUNDER_GHI and isinstance(nut.ctx, ast.Store))
            ), f"ten bi cam: {nut.id}")
        elif isinstance(nut, ast.AugAssign):
            _doi(not (isinstance(nut.target, ast.Name) and _du(nut.target.id)), "dunder cam cong don")
        elif isinstance(nut, ast.Attribute): _kiem_ten(nut.attr)
        elif isinstance(nut, ast.FunctionDef):
            if not (trong_lop and nut.name == "__init__"): _kiem_ten(nut.name)
        elif isinstance(nut, _NUT_CO_NAME): _kiem_ten(nut.name)
        elif isinstance(nut, (ast.arg, ast.keyword)): _kiem_ten(nut.arg)
        elif isinstance(nut, (ast.Global, ast.Nonlocal, ast.MatchClass)):
            for ten in (nut.kwd_attrs if isinstance(nut, ast.MatchClass) else nut.names): _kiem_ten(ten)
        elif isinstance(nut, ast.MatchMapping): _kiem_ten(nut.rest)
        elif _TYPE_ALIAS is not None and isinstance(nut, _TYPE_ALIAS): _kiem_ten(nut.name.id)
        elif isinstance(nut, ast.Call):
            _doi(not isinstance(nut.func, (ast.Call, ast.Subscript)), "dich goi dong bi cam")
        if isinstance(nut, ast.ClassDef):
            for truong, val in ast.iter_fields(nut):
                lop_con = truong == "body"
                ngan.extend((c, lop_con) for c in (val if isinstance(val, list) else (val,)) if isinstance(c, ast.AST))
        else:
            lop_con = False if isinstance(nut, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)) else trong_lop
            ngan.extend((con, lop_con) for con in ast.iter_child_nodes(nut))
    return None

class _Anh:
    __slots__ = ("goc", "nut")
    def __init__(self, goc, nut): self.goc, self.nut = goc, nut

def chup(x):
    """Chụp độc lập đồ thị list/tuple/dict(khóa str) và lá None/bool/int/str/bytes."""
    da_tham, nut = {}, []
    def _di(v):
        t = type(v)
        if t in _LA: return (_LA_TAG, t, v)
        _doi(t in (list, tuple, dict), f"kieu khong ho tro: {t.__name__}")
        oid = id(v)
        if oid in da_tham: return (_NUT_TAG, da_tham[oid])
        nid = len(nut)
        da_tham[oid] = nid
        nut.append(None)
        if t is dict:
            _doi(all(type(k) is str for k in v), "khoa dict phai la str")
            nut[nid] = (dict, types.MappingProxyType({k: _di(val) for k, val in v.items()}))
        else: nut[nid] = (t, tuple(_di(e) for e in v))
        return (_NUT_TAG, nid)
    return _Anh(_di(x), tuple(nut))

def so_khop(x, anh):
    """So khớp x với ảnh theo kiểu, giá trị, vị trí, tập khóa và ánh xạ hai chiều."""
    _doi(isinstance(anh, _Anh), "anh khong hop le")
    x_anh, anh_x, ngan = {}, {}, [(x, anh.goc)]
    while ngan:
        v, ref = ngan.pop()
        if ref[0] is _LA_TAG:
            if type(v) is not ref[1] or v != ref[2]: return False
            continue
        nid, oid = ref[1], id(v)
        kieu, du_lieu = anh.nut[nid]
        if type(v) is not kieu or len(v) != len(du_lieu): return False
        cu_nid, cu_oid = x_anh.get(oid), anh_x.get(nid)
        if cu_nid is not None or cu_oid is not None:
            if cu_nid != nid or cu_oid != oid: return False
            continue
        x_anh[oid], anh_x[nid] = nid, oid
        if kieu is dict:
            if any(type(k) is not str or k not in du_lieu for k in v): return False
            ngan.extend((v[k], con) for k, con in du_lieu.items())
        else: ngan.extend(zip(v, du_lieu))
    return True
