"""Chuẩn hoá băm, parser đóng và luật thuần (không I/O) cho bộ xử lý canonical Mission start.
Ba kiểu kết luận âm tách rời nhau và không được đổi chỗ cho nhau:
  SchemaError  dữ liệu sai hình dạng;  Reject(code)  bác rõ ràng, có audit (D);  Hold  thiếu chứng cứ, giữ chặn (H)."""
import hashlib, json, re
from datetime import datetime, timezone
ALLOWLIST = ("ducthangho",)
STATES = ("proposed", "running", "paused", "blocked", "awaiting_land", "complete", "cancelled")
DECISION_CODES = ("invalid_schema", "revoked", "denied", "out_of_window", "mismatch", "stale", "duplicate", "overload_blocked", "integrity_violation", "resume_unblocked")
REJECTION_PRIORITY = ("invalid_schema", "revoked", "denied", "out_of_window", "mismatch", "stale")
FACT_KINDS, PAUSE_REASONS = ("mission_start", "mission_resume", "incident"), ("overload_blocked", "integrity_violation")
MARKERS = {"state_event": "<!-- tl-mission-state-event:v1 -->", "state_projection": "<!-- tl-mission-state-projection:v1 -->", "audit": "<!-- tl-mission-audit:v1 -->"}
PROXY_HEADING, PLAN_HEADING = "Quyết định chủ kho — ghi hộ", "## Bản chuẩn để duyệt"
DECISION_URL = re.compile(r"https://github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)/issues/([1-9][0-9]{0,18})#issuecomment-([1-9][0-9]{0,18})")

class SchemaError(ValueError): """Dữ liệu sai hình dạng của một schema đóng."""
class Hold(Exception): """Thiếu chứng cứ hoặc lỗi API: giữ chặn, không kết luận."""
class TransportError(Exception): """Không có kết quả tin được từ kênh; với lệnh ghi nghĩa là KHÔNG RÕ đã commit hay chưa."""

class Reject(Exception):
    """Bác rõ ràng, mang đúng một mã trong DECISION_CODES."""
    def __init__(self, code, detail=""):
        super().__init__(f"{code}: {detail}")
        self.code = code
# --- Chuẩn hoá và băm -------------------------------------------------------------------------------------------
def _check_canonical(value):
    if value is None or type(value) in (bool, int): return
    if type(value) is str:
        if any(0xD800 <= ord(ch) <= 0xDFFF for ch in value): raise SchemaError("chuỗi chứa surrogate")
    elif type(value) is list:
        for item in value: _check_canonical(item)
    elif type(value) is dict:
        for key, item in value.items():
            if type(key) is not str: raise SchemaError("khoá không phải chuỗi")
            _check_canonical(key)
            _check_canonical(item)
    else: raise SchemaError(f"kiểu không canonical: {type(value).__name__}")
def canonical_json(obj):
    _check_canonical(obj)
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
def canonical_sha256(obj): return hashlib.sha256(canonical_json(obj).encode("utf-8")).hexdigest()
def raw_utf8_sha256(text):
    """Băm nguyên văn bytes UTF-8: không cắt khoảng trắng, không đổi newline."""
    try: return hashlib.sha256(text.encode("utf-8")).hexdigest()
    except UnicodeEncodeError as exc: raise SchemaError("chuỗi chứa surrogate") from exc
def loads_strict(text):
    def pairs(items):
        out = dict(items)
        if len(out) != len(items): raise SchemaError("khoá JSON trùng")
        return out
    def refuse(token): raise SchemaError(f"số không canonical: {token}")
    try: obj = json.loads(text, object_pairs_hook=pairs, parse_float=refuse, parse_constant=refuse)
    except SchemaError: raise
    except (ValueError, RecursionError) as exc: raise SchemaError("JSON hỏng") from exc
    _check_canonical(obj)
    return obj
def parse_utc(text):
    if type(text) is not str or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", text): raise SchemaError(f"không phải RFC3339 UTC: {text!r}")
    try: return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except ValueError as exc: raise SchemaError(f"thời điểm không tồn tại: {text!r}") from exc
# --- Vị từ và bộ kiểm schema đóng -------------------------------------------------------------------------------
def _integer(minimum): return lambda v: type(v) is int and v >= minimum
def _matches(pattern): return lambda v: type(v) is str and re.fullmatch(pattern, v) is not None
def _one_of(*choices): return lambda v: type(v) is str and v in choices
def _nullable(predicate): return lambda v: v is None or predicate(v)
def _shape(spec): return lambda v: type(v) is dict and set(v) == set(spec) and all(check(v[key]) for key, check in spec.items())
def _list_of(predicate): return lambda v: type(v) is list and all(map(predicate, v))
def _text(value): return type(value) is str and value.strip() != ""
def _boolean(value): return type(value) is bool
def _is_utc(value):
    try: parse_utc(value)
    except SchemaError: return False
    return True
_HEX64, _OID40, _DIGITS = _matches(r"[0-9a-f]{64}"), _matches(r"[0-9a-f]{40}"), _matches(r"[1-9][0-9]*")
_REPO, _URL = _matches(r"(?!\.{1,2}/)[A-Za-z0-9_.-]+/(?!\.{1,2}$)[A-Za-z0-9_.-]+"), _matches(DECISION_URL.pattern)
_TYPES = {"text": _text, "hex64": _HEX64, "oid": _OID40, "repo": _REPO, "url": _URL, "utc": _is_utc, "bool": _boolean, "int0": _integer(0), "int1": _integer(1),
          "state": _one_of(*STATES), "texts": _list_of(_text), "ints": _list_of(_integer(1)), "zero": lambda v: type(v) is int and v == 0, "null": lambda v: v is None}
def _spec(text, version=None, **extra):
    """Schema đóng viết gọn: "khoá:kiểu", dấu ? là cho phép null; `version` cố định giá trị khoá schema."""
    spec = {"schema": _one_of(version)} if version else {}
    for key, kind in (item.split(":") for item in text.split()): spec[key] = _nullable(_TYPES[kind[:-1]]) if kind.endswith("?") else _TYPES[kind]
    return {**spec, **extra}
_TYPES["budget"] = _shape(_spec("agent_invocations:int0 cloud_minutes:int0"))
CHECKPOINT = _spec("mission_id:text revision:int1 plan_hash:hex64 state:state state_revision:int0 activated_at_utc:utc? budget_used:budget "
                   "budget_limit:budget last_consumed_event_id:text?")
_TYPES["checkpoint"] = _shape(CHECKPOINT)
STATE_EVENT = _spec("event_id:text command_id:text? object_id:text? command_content_sha256:hex64? decision_url:url? actor:text activated_at_utc:utc "
                    "activation_close_utc:utc? checkpoint:checkpoint state_hash:hex64 prev_event_hash:hex64 event_hash:hex64 evidence_hash:hex64?", "mission_state_event.v1",
                    event_type=_one_of("start", "paused"), pause_reason=_nullable(_one_of(*PAUSE_REASONS)), invocation_mode=_one_of("manual", "scheduled", "auto"))
STATE_PROJECTION = _spec("checkpoint:checkpoint command_id:text event_id:text activation_close_utc:utc? state_hash:hex64", "mission_state_projection.v1")
AUDIT = _spec("repo:repo mission_id:text object_id:text received_content_sha256:hex64 command_id:text? actor:text created_at_utc:utc block_id:text?",
              "mission_audit.v1", fact_kind=_one_of(*FACT_KINDS), decision_code=_one_of(*DECISION_CODES))
BLOCK_RECEIPT = _spec("block_id:text repo:repo mission_id:text revision:int1 plan_hash:hex64 cursor:text? reason:text budget_used:budget "
                      "budget_limit:budget activated_at_utc:null created_at_utc:utc", "external_block_receipt.v1",
                      prior_state=_nullable(_one_of("proposed")), facts_snapshot=_list_of(_shape(_spec("object_id:text content_sha256:hex64"))))
FENCE = _spec("fence_epoch:int1 holder_id:text acquired_at_utc:utc revoked_epochs:ints revoked_holders:texts dispatch_locked:bool writes_closed:bool "
              "in_flight_intent_id:text?", "mission_write_fence.v1", ambiguous_block=_nullable(_shape(_spec("intent_id:text kind:text detected_at_utc:utc"))))
E4_ACTIVATION = _spec("repo:repo mission_id:text revision:int1 plan_hash:hex64 command_id:text code_commit_sha:oid code_tree_sha:oid "
                      "e5c_grant_revoked_ref:text l2_receipt_sha256:hex64 expires_at_utc:utc", "e4_live_activation.v1")
MISSION_CANCELLED = _spec("repo:repo mission_id:text reason:text", "mission_cancelled.v1")
MCR_APPROVED = _spec("repo:repo mission_id:text supersedes_revision:int1", "mcr_approved.v1", decision=_one_of("approved"),
                     change_request_id=lambda v: _matches(r"mcr-[A-Za-z0-9_.-]+-[1-9][0-9]*")(v) or v in MCR_LITERAL_IDS)
# v1.wp2038 (E5 #2038, MCR-2009-001), #2053 (MCR-2009-002), MCR-2009-003, MCR-2009-004, MCR-2009-005, MCR-2009-006 & MCR-2009-007 — ID nguyên văn chỉ hợp lệ trong đúng ngữ cảnh repo, Mission, supersedes_revision; không mở regex chung.
MCR_LITERAL_IDS = {"mcr-2009-001": ("ducthangho/tra-luat", "gh-2009", 2), "mcr-2009-002": ("ducthangho/tra-luat", "gh-2009", 3),
                   "mcr-2009-003": ("ducthangho/tra-luat", "gh-2009", 4), "mcr-2009-004": ("ducthangho/tra-luat", "gh-2009", 5),
                   "mcr-2009-005": ("ducthangho/tra-luat", "gh-2009", 6), "mcr-2009-006": ("ducthangho/tra-luat", "gh-2009", 7),
                   "mcr-2009-007": ("ducthangho/tra-luat", "gh-2009", 8)}
TRANSITION_KEYS = ("change_request_id", "from_revision", "from_plan_hash", "to_revision", "to_plan_hash")
TRANSITIONS = {("ducthangho/tra-luat", "gh-2009"): {
    "change_request_id": "mcr-2009-001", "from_revision": 2, "from_plan_hash": "56fe1b2cbabf5dba7dbbe44ef12aba6a21c5e827858291d1444af9e11407b440",
    "to_revision": 3, "to_plan_hash": "b1e7c0e9b89c96b8cf687f16cf4fb1a45e0b3238921af4a5b4c38a90845b891b", "cancelled": ["wp2004", "wp2008"],
    "eligible": ["wp2031", "wp2032"], "seed_generation": 2,  # mọi seed R3 lên G2; hai G1 dưới đây bị vô hiệu đúng ID và generation
    "leases": [{"lease_id": "wp2004-r1-g1-codex", "packet_id": "wp2004", "generation": 1}, {"lease_id": "wp2008-r1-g1-claude", "packet_id": "wp2008", "generation": 1}],
    "g1_heads": {"wp2004-r1-g1-codex": "935576045de4b07fcf45a30cbd31b731ad2e90ff", "wp2008-r1-g1-claude": "84fed13254ab518dbb591b4c0f04e83546214d7d"},
    # (comment ID, băm nguyên văn UTF-8) đo 27-12-2026: event và projection R2 trước chuyển, quyết định chủ kho ghi hộ, hồ sơ được duyệt.
    "r2_event": [8113488768, "0823e5d683053d9b42080123c85c6269e603d6cfe853922edf611677e5056913"],
    "r2_projection": [8113489289, "a2dc1d97337d3850f2a96238de1a3c2a4a78d64441311a83d220fd49f237aab7"],
    "sources": {"approval": [8114678044, "52b73ef94d3673dcdfcff0d4f28fd46a65987d4a2990965ebaaf379889df7625"],
                "dossier": [8114529077, "3cfdffd78786826ebad4e4b4458d61967e7568baa557bb90ad1f8f42515bc3ef"]}}}
# #2053 (MCR-2009-002): đúng một bước R3 -> R4; lịch sử R3 ghim nguyên văn độc lập với G1 cũ.
FOLLOWUP_TRANSITIONS = {("ducthangho/tra-luat", "gh-2009"): {
    "change_request_id": "mcr-2009-002", "from_revision": 3, "from_plan_hash": "b1e7c0e9b89c96b8cf687f16cf4fb1a45e0b3238921af4a5b4c38a90845b891b",
    "to_revision": 4, "to_plan_hash": "3f48b42c06f7de09cc32b1b34fe4361466541462356fb4314f02c7bb5788de3b", "cancelled": ["wp2004", "wp2008"],
    "eligible": ["wp2031", "wp2032"], "seed_generation": {"wp2031": 3, "wp2032": 3, "wp2033": 2, "wp2034": 2, "wp2035": 2, "wp2006": 2, "wp2007": 2},
    "leases": [{"lease_id": "wp2031-r2-g2-claude", "packet_id": "wp2031", "generation": 2}, {"lease_id": "wp2032-r3-g2-codex", "packet_id": "wp2032", "generation": 2}],
    "lease_heads": {"wp2031-r2-g2-claude": "37ae2dfdb6442498d588c1a1ea574d2df8ae5f9a", "wp2032-r3-g2-codex": "4a879129d9f06a923753dd844f1d22b8f2c7491f"},
    "r3_event": [8118401937, "3fc231a53fa015d6adac1e82e5315d5e12b90f4000be0e8654fc897c3ee26f25"],
    "r3_projection": [8113489289, "a92600e96a672a42c1f2e84a60af80e13ea8767b9eccc61e1d2163126685ecf0"],
    "r3_decision": [8118395912, "195353efdac5c66b3feb63bb4082eded80f7cc30492b66ac7dd38dd1eb1730eb"],
    "sources": {"approval": [8119540769, "7c9ef9655b8a332ee98834f3c8f0f32859d386cc28f6d97c74c13cd816e418da"],
                "dossier": [8119550443, "d6562a88fb3480197fdb9bd0bddd6101927a9a4c837bbd0181268126635aaff9"]}}}
# MCR-2009-003: đúng một bước R4 -> R5; chỉ wp2031 lên G4 (vô hiệu G3 của nó), giữ wp2032 G3 và năm seed khác G2.
# Nguồn ghim là hồ sơ/duyệt do owner ủy quyền cho R5 (approval 8123157825, dossier 8123158254); mốc lịch sử R4/R2 và quyết định E4/E5 mới vẫn kiểm riêng khi chạy.
R5_TRANSITIONS = {("ducthangho/tra-luat", "gh-2009"): {
    "change_request_id": "mcr-2009-003", "from_revision": 4, "from_plan_hash": "3f48b42c06f7de09cc32b1b34fe4361466541462356fb4314f02c7bb5788de3b",
    "to_revision": 5, "to_plan_hash": "4f4bc1fc2e1c4769203efeee377278dcc8587ec1da736f93d166b790b9bec757", "cancelled": ["wp2004", "wp2008"],
    "eligible": ["wp2031", "wp2032"], "seed_generation": {"wp2031": 4, "wp2032": 3, "wp2033": 2, "wp2034": 2, "wp2035": 2, "wp2006": 2, "wp2007": 2},
    "leases": [{"lease_id": "wp2031-r3-g3-google_antigravity", "packet_id": "wp2031", "generation": 3}],
    "lease_heads": {"wp2031-r3-g3-google_antigravity": "370f9df3e9e288c004360ae6c1bafbf681b46b7f"},
    "r4_event": [8121282626, "a2a28533581f32d0473fdc741addd2f7c28b0c4dcfd3806eb1ccf6cd04515c63"],
    "r4_projection": [8113489289, "e7c1236e296f656a037abed0edda28278960258faccf927e011c3b6308ebebb9"],
    "r4_decision": [8121272050, "6fab8aa897b09adf8ad5b091adb6697c524537d068a684eb6cc5c212276d1794"],
    "r2_decision": [8113469181, "ee9cd8a1b2ba4e306f133f94ce7ecab14ece45c6713a375879087e673417e71b"],
    "sources": {"approval": [8123157825, "6de140d99904283559520a295c53f2f8e751b8f6d59cb80d31c6996e562c4170"],
                "dossier": [8123158254, "df9862abf6cdd1fba4da4140eebf52c4d02e8af0fe16bce02551febbd1094cf8"]}}}
# MCR-2009-004: đúng một bước R5 -> R6; thay wp2031 (vô hiệu G4) bằng wp2068 G5, giữ wp2032 G3 và năm seed khác G2; wp2033 phụ thuộc wp2068 (chưa eligible).
# Nguồn ghim thật trên #2009 do owner ủy quyền cho R6 (approval 8125565172, dossier 8125565567), thay ghim tạm #2068; vẫn cần quyết định E4/E5 kép mới khi chạy.
R6_TRANSITIONS = {("ducthangho/tra-luat", "gh-2009"): {
    "change_request_id": "mcr-2009-004", "from_revision": 5, "from_plan_hash": "4f4bc1fc2e1c4769203efeee377278dcc8587ec1da736f93d166b790b9bec757",
    "to_revision": 6, "to_plan_hash": "5389e81485b72c807208ff2808be0e3483dcc35955c3238145ce2ed292b2e560", "cancelled": ["wp2004", "wp2008", "wp2031"],
    "eligible": ["wp2032", "wp2068"], "seed_generation": {"wp2068": 5, "wp2032": 3, "wp2033": 2, "wp2034": 2, "wp2035": 2, "wp2006": 2, "wp2007": 2},
    "leases": [{"lease_id": "wp2031-r3-g4-google_antigravity", "packet_id": "wp2031", "generation": 4}],
    "lease_heads": {"wp2031-r3-g4-google_antigravity": "d70b7cf0289de2411d1d22664cd7e0b8e0cefb09"},
    "r5_event": [8123740427, "067194dcfe58356a8c417af10cd3a68220da2e41254805547e470ec916ba36a6"],
    "r5_projection": [8113489289, "f1a4e6b432065f20ac0bfca203ee3c90806c11fefe7d234b5ce4592c67d2a43d"],
    "r5_decision": [8123734728, "05ffe974139e22dd37f643827aed79ff847e01549e63e7e8dec287c5b316afe4"],
    "r2_decision": [8113469181, "ee9cd8a1b2ba4e306f133f94ce7ecab14ece45c6713a375879087e673417e71b"],
    "sources": {"approval": [8125565172, "ac3c5ebd4957ab3b507a7bb741cf5bf838844cc12b6f85eae76f1baa47438e05"],
                "dossier": [8125565567, "400317f554ed808d52b549e3af1e461fe52c53abae31dda2dd8e9c714c75be87"]}}}
# MCR-2009-005: đúng một bước R6 -> R7; chỉ vô hiệu wp2032 G3 và tăng wp2032 lên G4, giữ wp2068 G5 đã tích hợp và năm seed khác G2.
R7_TRANSITIONS = {("ducthangho/tra-luat", "gh-2009"): {
    "change_request_id": "mcr-2009-005", "from_revision": 6, "from_plan_hash": "5389e81485b72c807208ff2808be0e3483dcc35955c3238145ce2ed292b2e560",
    "to_revision": 7, "to_plan_hash": "95620bd7d96a5ee70cc86a67ae0c391eaaf988049829e63d2fd9b33991b9080c", "cancelled": ["wp2004", "wp2008", "wp2031"],
    "eligible": ["wp2032", "wp2068"], "seed_generation": {"wp2068": 5, "wp2032": 4, "wp2033": 2, "wp2034": 2, "wp2035": 2, "wp2006": 2, "wp2007": 2},
    "leases": [{"lease_id": "wp2032-r3-g3-codex", "packet_id": "wp2032", "generation": 3}],
    "lease_heads": {"wp2032-r3-g3-codex": "062a6f0e12619ed4e832a4193a61521827fd9a99"},
    "r6_event": [8126862311, "1d9c4ffb5cb006d26cbb97a36baf38200183a36f470bef13bde2ad7a1b0d6ad1"],
    "r6_projection": [8113489289, "c919c2700fe885eb4fa8951d53b3bf0040972f56e9428a3ccc5077640ec86a71"],
    "r6_decision": [8126856610, "2e2a05b29c361fdc3ea0ad5b55a37391d6ef09eb07025a53c8ab023fa5a1bed0"],
    "r2_decision": [8113469181, "ee9cd8a1b2ba4e306f133f94ce7ecab14ece45c6713a375879087e673417e71b"],
    "sources": {"approval": [8138564963, "c29f06775c33db11e0465b732486648893b82344d5d0b6422cc859fd75c9e97b"],
                "dossier": [8138565428, "68c13eaa8ef605c68b6f59b1067164142df3aea22b1686c07d841ee9a861ac78"]}}}
# MCR-2009-006: đúng một bước R7 -> R8; thay wp2034 bằng wp2098 G1, wp2033 G3; giữ wp2032 G4 và wp2068 G5 đã tích hợp, ba seed còn lại G2; không vô hiệu lease trong transition.
R8_TRANSITIONS = {("ducthangho/tra-luat", "gh-2009"): {
    "change_request_id": "mcr-2009-006", "from_revision": 7, "from_plan_hash": "95620bd7d96a5ee70cc86a67ae0c391eaaf988049829e63d2fd9b33991b9080c",
    "to_revision": 8, "to_plan_hash": "c2e80dda361e71fa639a1c2e77bbafa509d6131ccfa79da9af29887e8457457d", "cancelled": ["wp2004", "wp2008", "wp2031", "wp2034"],
    "eligible": ["wp2032", "wp2068"], "seed_generation": {"wp2068": 5, "wp2032": 4, "wp2033": 3, "wp2098": 1, "wp2035": 2, "wp2006": 2, "wp2007": 2},
    "leases": [],
    "lease_heads": {},
    "r7_event": [8139093055, "2f9838129096a120cf921d885df6da002f4df39bc94f07ff932c1982961fd596"],
    "r7_projection": [8113489289, "6be8c781d5bc3cc8adcbe316e9b1f8f2a8cd52c697009308b74ee13fc9ba3f3b"],
    "r7_decision": [8139088634, "15c8671c7c4702b657c2d025123e5ddd218c4b4e811883b67852ffcc26b561c7"],
    "r2_decision": [8113469181, "ee9cd8a1b2ba4e306f133f94ce7ecab14ece45c6713a375879087e673417e71b"],
    "sources": {"approval": [8145451398, "fa450acbf9f1f89e44fdc4be33833b8d92a8ed4bebf23b1f0545ff5c4a41c616"],
                "dossier": [8145452105, "e09dc0d15ef439e9552ed7efff94cb94b84d8ba3b229be0f1a44a590733ada62"]}}}
# MCR-2009-007: đúng một bước R8 -> R9; thay wp2033 bằng wp2110 G1; giữ wp2098 G1, wp2032 G4 và wp2068 G5 đã tích hợp, ba seed còn lại G2; không vô hiệu lease trong transition.
R9_TRANSITIONS = {("ducthangho/tra-luat", "gh-2009"): {
    "change_request_id": "mcr-2009-007", "from_revision": 8, "from_plan_hash": "c2e80dda361e71fa639a1c2e77bbafa509d6131ccfa79da9af29887e8457457d",
    "to_revision": 9, "to_plan_hash": "44805f39c73f3996fbd8b26bbccada6d8b0e52d7473fad13b522c949b7b2bbe9", "cancelled": ["wp2004", "wp2008", "wp2031", "wp2033", "wp2034"],
    "eligible": ["wp2032", "wp2068"], "seed_generation": {"wp2068": 5, "wp2032": 4, "wp2110": 1, "wp2098": 1, "wp2035": 2, "wp2006": 2, "wp2007": 2},
    "leases": [],
    "lease_heads": {},
    "r8_event": [8147937991, "e6025372314ac667a125e3b0d535d51919764af61e7271834de448363e29e0f9"],
    "r8_projection": [8113489289, "e79932a66f436547ba86453811c5fe5c673025a96890d11c8c846335e6406121"],
    "r8_decision": [8147928445, "4831e1736d9411b063a6c96f89494305cdb52e5eea4e0ad413c399e154796d14"],
    "r2_decision": [8113469181, "ee9cd8a1b2ba4e306f133f94ce7ecab14ece45c6713a375879087e673417e71b"],
    "sources": {"approval": [8150391310, "e9d671985031fcac191f21a234980ee48097248b97c3adb1c590786d8f256131"],
                "dossier": [8150391940, "1c65ae98a4eb922da77f25107d080e332495318970e0c54cb6106464e1784b01"]}}}
def transition_chain(repo, mission_id):
    chain = ()
    for table in (TRANSITIONS, FOLLOWUP_TRANSITIONS, R5_TRANSITIONS, R6_TRANSITIONS, R7_TRANSITIONS, R8_TRANSITIONS, R9_TRANSITIONS):
        step = table.get((repo, mission_id))
        if step is None: break
        if chain and (step["from_revision"], step["from_plan_hash"]) != (chain[-1]["to_revision"], chain[-1]["to_plan_hash"]): break
        chain += (step,)
    return chain
SEED = _spec("packet_id:text revision:int1 generation:int1 spec_ref:text spec_commit:oid spec_path:text spec_sha256:hex64 depends_on:texts")
INSTALL_PAYLOAD = _spec("plan_line:text cancelled:texts eligible:texts", "mcr_install_payload.v1", seeds=_list_of(_shape(SEED)),
                        invalidated_leases=_list_of(_shape(_spec("lease_id:text packet_id:text generation:int1"))))
INSTALL_EVENT = {**STATE_EVENT, "event_type": _one_of("install"), "transition": _shape(INSTALL_PAYLOAD),
                 "anchors": _list_of(_shape(_spec("role:text object_id:text content_sha256:hex64")))}
MCR_INSTALL = _spec("repo:repo mission_id:text change_request_id:text from_revision:int1 from_plan_hash:hex64 to_revision:int1 to_plan_hash:hex64 command_id:text "
                    "payload_sha256:hex64 master_sha:oid code_commit_sha:oid code_tree_sha:oid expires_at_utc:utc", "mcr_install.v1", decision=_one_of("approved"))
def install_evidence(event): return canonical_sha256({"anchors": event["anchors"], "transition": event["transition"]})
def check_mcr_context(record):
    context = MCR_LITERAL_IDS.get(record["change_request_id"])
    if context is not None and (record["repo"], record["mission_id"], record["supersedes_revision"]) != context: raise SchemaError("change_request_id nguyên văn sai ngữ cảnh")
    return record
def find_block(body, name, spec):
    """Đúng một khối yaml `name` trong comment; MCR còn kiểm ngữ cảnh ID nguyên văn."""
    blocks = [text for language, text, _ in fenced_blocks(body.replace("\r\n", "\n")) if is_yaml(language) and name in text]
    if len(blocks) != 1: raise SchemaError(f"phải có đúng một khối {name}")
    record = check_closed(parse_flat_yaml(blocks[0]), spec, name)
    return check_mcr_context(record) if name == "mcr_approved.v1" else record
def check_install_payload(payload, transition):
    """AC3: bảy seed bằng đúng packet_plan.seeds của plan R3 đã băm (generation ghim), packet huỷ = superseded, đúng hai G1 và hai packet đầu."""
    check_closed(payload, INSTALL_PAYLOAD, "mcr_install_payload")
    if raw_utf8_sha256(payload["plan_line"]) != transition["to_plan_hash"]: raise SchemaError("plan_line lệch plan_hash đích")
    try:
        plan, seed_gen = loads_strict(payload["plan_line"])["packet_plan"], transition["seed_generation"]
        if type(seed_gen) is dict and set(seed_gen) != {seed["packet_id"] for seed in plan["seeds"]}: raise SchemaError("bảng seed_generation lệch danh sách seed")
        wanted = [{"packet_id": seed["packet_id"], "revision": seed["revision"], "generation": seed_gen[seed["packet_id"]] if type(seed_gen) is dict else seed_gen, "spec_ref": seed["spec_ref"],
                   "spec_commit": seed["spec_commit"], "spec_path": seed["source"], "spec_sha256": seed["spec_hash"], "depends_on": seed["dependencies"]} for seed in plan["seeds"]]
        superseded, change_id = sorted(plan["superseded"]), plan["change_request_id"]
    except (KeyError, TypeError) as exc: raise SchemaError(f"plan R3 thiếu packet_plan: {exc}") from exc
    if payload["seeds"] != wanted or change_id != transition["change_request_id"]: raise SchemaError("seed lệch packet_plan của plan R3")
    if not payload["cancelled"] == superseded == transition["cancelled"] or payload["invalidated_leases"] != transition["leases"]: raise SchemaError("packet huỷ hoặc lease G1 sai")
    if payload["eligible"] != transition["eligible"] or sorted(seed["packet_id"] for seed in wanted if not seed["depends_on"]) != payload["eligible"]:
        raise SchemaError("packet đủ điều kiện đầu sai")
    return payload
DEDUP_PROOF = _spec("channel_id:text original_object_id:text linked_command_id:text decision_url:url actor:text verified_by:text")
START_REQUIRED = _spec("command_id:text mission_id:text revision:int1 plan_hash:hex64 expected_state:state decision_url:url")
START_OPTIONAL = _spec("repo:repo expected_state_revision:int0 generation:int1")
RESUME = _spec("repo:repo mission_id:text revision:int0 plan_hash:hex64 expected_state_revision:zero command_id:text decision_url:url",
               operation=_one_of("resume"), expected_state=_one_of("proposed"), block_id=_text)
def check_closed(obj, spec, name):
    if type(obj) is not dict or set(obj) != set(spec): raise SchemaError(f"{name}: tập khoá không đúng")
    for key, check in spec.items():
        if not check(obj[key]): raise SchemaError(f"{name}.{key}: giá trị không hợp lệ")
    _check_canonical(obj)
    return obj
def validate_state_event(event):
    install = type(event) is dict and event.get("event_type") == "install"
    check_closed(event, INSTALL_EVENT if install else STATE_EVENT, "state_event")
    point, fact_keys = event["checkpoint"], ("command_id", "object_id", "command_content_sha256", "decision_url")
    if event["event_type"] in ("start", "install"):
        good = (all(event[key] is not None for key in fact_keys) and _DIGITS(event["object_id"]) and event["pause_reason"] is None
                and event["evidence_hash"] == (install_evidence(event) if install else None) and point["state"] == "running"
                and (not install or all(_DIGITS(anchor["object_id"]) for anchor in event["anchors"])))
    else:
        good = (all(event[key] is None for key in fact_keys) and event["actor"] == "system" and event["pause_reason"] is not None
                and event["evidence_hash"] is not None and point["state"] == "paused")
    if not good or point["last_consumed_event_id"] != event["event_id"] or point["activated_at_utc"] != event["activated_at_utc"]:
        raise SchemaError(f"state_event: sai quy tắc của event_type {event['event_type']}")
    return event
def validate_projection(projection):
    check_closed(projection, STATE_PROJECTION, "state_projection")
    if projection["event_id"] != projection["checkpoint"]["last_consumed_event_id"]: raise SchemaError("state_projection: event_id lệch checkpoint")
    return projection
def validate_audit(record):
    check_closed(record, AUDIT, "audit")
    kind, code = record["fact_kind"], record["decision_code"]
    unblocked = code == "resume_unblocked"
    if unblocked and kind != "mission_resume" or unblocked != (record["block_id"] is not None):
        raise SchemaError("audit: resume_unblocked và block_id chỉ đi cùng mission_resume")
    if kind == "incident" and (record["actor"] != "system" or code not in PAUSE_REASONS):  # "system" cũng là login công khai có thật
        raise SchemaError("audit: actor hoặc mã không hợp fact_kind")
    if kind != "incident" and not _DIGITS(record["object_id"]): raise SchemaError("audit: object_id phải là ID comment")
    if record["command_id"] is None and kind != "incident" and code != "invalid_schema": raise SchemaError("audit: thiếu command_id")
    return record
def audit_key(record):
    """Khoá khử trùng 6 cột dạng JSON có cấu trúc, không nối chuỗi."""
    return canonical_json([record[key] for key in ("repo", "mission_id", "fact_kind", "object_id", "received_content_sha256", "decision_code")])
_VALIDATORS = {"state_event": validate_state_event, "state_projection": validate_projection, "audit": validate_audit}
def render_marker(kind, obj): return f"{MARKERS[kind]}\n```json\n{canonical_json(_VALIDATORS[kind](obj))}\n```"
def marker_kind(body):
    first = body.split("\n", 1)[0].strip()
    return next((kind for kind, marker in MARKERS.items() if marker == first), None)
def parse_marker(kind, body):
    lines = body.strip().split("\n")
    if len(lines) != 4 or lines[1] != "```json" or lines[3] != "```": raise SchemaError(f"{kind}: thân comment sai khuôn")
    obj = _VALIDATORS[kind](loads_strict(lines[2]))
    if canonical_json(obj) != lines[2]: raise SchemaError(f"{kind}: JSON không ở dạng canonical")
    return obj
# --- YAML phẳng, khối rào, lệnh và thân Mission Issue ------------------------------------------------------------
def _scalar(raw):
    if raw[0] == '"':
        value = loads_strict(raw)
        if type(value) is not str: raise SchemaError("chuỗi nháy kép hỏng")
        return value
    if raw[0] == "'":
        if len(raw) < 2 or raw[-1] != "'" or "'" in raw[1:-1].replace("''", ""): raise SchemaError("chuỗi nháy đơn hỏng")
        return raw[1:-1].replace("''", "'")
    if raw[0] in "&*!|>[]{}%@`,?#" or raw.startswith("- ") or raw == "-" or " #" in raw or ": " in raw or raw.endswith(":"):
        raise SchemaError(f"YAML ngoài tập con phẳng: {raw!r}")
    if raw in ("true", "false"): return raw == "true"
    if raw in ("null", "~"): return None
    if re.fullmatch(r"-?(0|[1-9][0-9]{0,18})", raw): return int(raw)  # dài hơn thì int() có thể ném ValueError ngoài hợp đồng
    if re.fullmatch(r"[-+]?([0-9][0-9_]*|[0-9]*\.[0-9]*([eE][-+]?[0-9]+)?|\.(inf|nan))", raw, re.IGNORECASE): raise SchemaError(f"số không canonical: {raw!r}")
    return raw
def parse_flat_yaml(text):
    out = {}
    for line in text.split("\n"):
        if line == "": continue
        match = re.fullmatch(r"([A-Za-z_][A-Za-z0-9_]*): *(\S(?:.*\S)?)", line)
        if match is None: raise SchemaError(f"dòng YAML không phẳng hoặc rỗng giá trị: {line!r}")
        if match[1] in out: raise SchemaError(f"khoá YAML trùng: {match[1]}")
        out[match[1]] = _scalar(match[2])
    _check_canonical(out)
    return out
def fenced_blocks(text):
    """Trả [(ngôn ngữ, thân, dòng mở)]; khối không đóng là lỗi vì ranh giới không xác định được."""
    blocks, opened = [], None
    for number, line in enumerate(text.split("\n")):
        if opened is None and line.startswith("```"): opened = (line[3:], [], number)
        elif opened is not None and line.rstrip() == "```":
            blocks.append((opened[0], "\n".join(opened[1]), opened[2]))
            opened = None
        elif opened is not None: opened[1].append(line)
    if opened is not None: raise SchemaError("khối rào không đóng")
    return blocks
def is_yaml(language): return language.strip().lower() in ("yaml", "yml")
def _command_block(body, heading):
    if body.split("\n", 1)[0] != heading: raise SchemaError(f"dòng đầu phải đúng {heading!r}")
    blocks = [block for block in fenced_blocks(body) if is_yaml(block[0])]
    if len(blocks) != 1 or blocks[0][0] != "yaml": raise SchemaError("phải có đúng một khối rào yaml")
    return parse_flat_yaml(blocks[0][1])
def parse_start_command(body):
    """Chỉ xét cú pháp; expected_state hợp lệ nhưng lệch hiện trạng là việc của bước stale."""
    raw = _command_block(body, "/mission start")
    present = {key: check for key, check in START_OPTIONAL.items() if key in raw}
    return check_closed(raw, {**START_REQUIRED, **present}, "start")
def parse_resume_command(body): return check_closed(_command_block(body, "/mission resume"), RESUME, "resume")
def extract_command_id(body):
    """Tách command_id cho audit invalid_schema; không tách được thì None."""
    try: value = _command_block(body, body.split("\n", 1)[0]).get("command_id")
    except SchemaError: return None
    return value if _text(value) else None
def parse_mission_issue(body):
    """Đọc genesis từ thân Issue. Mọi thiếu, hỏng, lệch băm đều là Hold, không suy proposed từ im lặng."""
    try:
        blocks = fenced_blocks(body)
        head = next((block for block in blocks if is_yaml(block[0])), None)
        lines = body.split("\n")
        anchors = [index for index, line in enumerate(lines) if line.rstrip() == PLAN_HEADING]
        if head is None or len(anchors) != 1: raise SchemaError("thiếu khối yaml hoặc mục bản chuẩn")
        stop = next((i for i in range(anchors[0] + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
        plans = [block[1] for block in blocks if block[0] == "json" and anchors[0] < block[2] < stop]
        if len(plans) != 1 or "\n" in plans[0]: raise SchemaError("bản chuẩn phải là đúng một dòng JSON")
        fields = {}
        for line in head[1].split("\n"):
            match = re.fullmatch(r"(mission_id|revision|state|plan_hash): *(\S(?:.*\S)?)", line)
            if match and match[1] in fields: raise SchemaError(f"khoá trùng: {match[1]}")
            if match: fields[match[1]] = _scalar(match[2])
        check_closed(fields, {"mission_id": _text, "revision": _integer(1), "state": _one_of(*STATES), "plan_hash": _HEX64}, "mission_issue")
        if raw_utf8_sha256(plans[0]) != fields["plan_hash"]: raise SchemaError("plan_hash lệch bản chuẩn")
        plan = loads_strict(plans[0])
        limits = {key: plan["envelope"][key] for key in ("max_agent_invocations", "max_cloud_minutes", "max_inbox_backlog", "max_run_minutes")}
        if not all(_integer(1)(value) for value in limits.values()): raise SchemaError("envelope không hợp lệ")
    except (SchemaError, KeyError, TypeError) as exc: raise Hold(f"genesis không xác thực được: {exc}") from exc
    return {**fields, "envelope": limits, "has_close": "activation_close_utc" in plan,
            "budget_limit": {"agent_invocations": limits["max_agent_invocations"], "cloud_minutes": limits["max_cloud_minutes"]}, "activation_close_utc": plan.get("activation_close_utc")}
def genesis_hash(genesis, repo):
    return canonical_sha256({"repo": repo, "mission_id": genesis["mission_id"], "revision": genesis["revision"],
                             "plan_hash": genesis["plan_hash"], "state": "proposed", "state_revision": 0})
# --- Thẩm quyền, cửa sổ và so khớp (§1.3) -------------------------------------------------------------------------
def is_trusted(comment): return comment["user"]["type"] == "User" and comment["user"]["login"] in ALLOWLIST
def check_actor(user):
    if user["type"] != "User": raise Reject("denied", "không phải tài khoản người dùng")
    if user["login"] not in ALLOWLIST: raise Reject("denied", "ngoài allowlist")
def check_permission(status, permission):
    if status == 404 or status == 200 and permission in ("read", "triage", "write", "none"): raise Reject("denied", f"HTTP {status} {permission}")
    if status != 200 or permission not in ("maintain", "admin"): raise Hold(f"không xác minh được quyền: HTTP {status} {permission}")
def check_decision_integrity(decision):
    if decision["updated_at"] != decision["created_at"]: raise Hold("comment quyết định đã bị sửa")
    lines = [line.strip() for line in decision["body"].split("\n")]
    if PROXY_HEADING in lines or decision["body"].lstrip().startswith(PROXY_HEADING):
        quoted = any(line.startswith(">") and line[1:].strip() for line in lines)
        if not quoted or not any(line.startswith("Ngữ cảnh") for line in lines): raise Hold("ghi hộ thiếu ngữ cảnh hoặc trích dẫn nguyên văn")
def has_revocation_line(comments, decision_url): return any(line.strip() == f"bac: {decision_url}" for item in comments for line in item["body"].splitlines())
def scan_revocations(comments, decision_url, repo, mission_id, revision):
    if has_revocation_line(comments, decision_url): raise Reject("revoked", "có dòng bac")
    specs = {"mission_cancelled.v1": MISSION_CANCELLED, "mcr_approved.v1": MCR_APPROVED}
    for item in comments:
        if not is_trusted(item) or not any(name in item["body"] for name in specs): continue
        try:
            for language, text, _ in fenced_blocks(item["body"].replace("\r\n", "\n")):
                named = re.search(r"^\s*schema\s*:\s*[\"']?(mission_cancelled\.v1|mcr_approved\.v1)", text, re.MULTILINE)
                if not is_yaml(language) or named is None: continue
                record = check_closed(parse_flat_yaml(text), specs[named[1]], named[1])
                if named[1] == "mcr_approved.v1": check_mcr_context(record)
                if item["updated_at"] != item["created_at"]: raise SchemaError("comment hủy hoặc MCR đã bị sửa")
                if record["repo"] == repo and record["mission_id"] == mission_id and record.get("supersedes_revision", revision) >= revision:
                    raise Reject("revoked", named[1])
        except SchemaError as exc: raise Hold(f"khối hủy hoặc MCR không đọc được: {exc}") from exc
def check_command_context(command, genesis, state_revision, expected_generation=None):
    """Các khoá tuỳ chọn trở thành bắt buộc theo hiện trạng: thiếu là sai schema, không tự điền."""
    late = command["revision"] > 1 or genesis["revision"] > 1
    if late and "repo" not in command: raise SchemaError("revision > 1 bắt buộc khai repo")
    if "expected_state_revision" not in command and (late or state_revision >= 1): raise SchemaError("chỉ Genesis R1 được vắng expected_state_revision")
    if expected_generation is not None and "generation" not in command: raise SchemaError("hợp đồng đòi generation")
def check_window(genesis, fact_created_at, open_utc, now_utc):
    try:
        opened, created, now = parse_utc(open_utc), parse_utc(fact_created_at), parse_utc(now_utc)
        closing = parse_utc(genesis["activation_close_utc"]) if genesis["has_close"] else None
    except SchemaError as exc: raise Hold(f"mốc thời gian hỏng: {exc}") from exc
    if closing is not None and closing <= opened: raise Hold("activation_close_utc không sau mốc mở")
    if closing is None and genesis["revision"] > 1: raise Hold("revision > 1 thiếu activation_close_utc")
    if created < opened or now < opened: raise Reject("out_of_window", "trước mốc mở")
    if closing is not None and (created >= closing or now >= closing): raise Reject("out_of_window", "đã tới mốc đóng")
def check_match(command, genesis, repo, issue_number, decision, expected_generation=None):
    target = DECISION_URL.fullmatch(command["decision_url"])
    wanted = {"repo": repo, "mission_id": genesis["mission_id"], "revision": genesis["revision"], "plan_hash": genesis["plan_hash"]}
    if expected_generation is not None: wanted["generation"] = expected_generation
    for key, value in wanted.items():
        if command.get(key, value) != value: raise Reject("mismatch", key)
    if target[1] != repo or int(target[2]) != issue_number or decision is None: raise Reject("mismatch", "decision_url trỏ ngoài Mission Issue")
    named = re.search(rf"(?<![A-Za-z0-9])(?:R|revision:? *`?){command['revision']}(?![0-9])", decision["body"])
    if named is None or re.search(rf"(?<![0-9a-f]){genesis['plan_hash']}(?![0-9a-f])", decision["body"]) is None:
        raise Reject("mismatch", "quyết định không nêu đúng revision và plan_hash")
def check_fresh(command, state, state_revision):
    if (command["expected_state"], state) != ("proposed", "proposed") or command.get("expected_state_revision", 0) != state_revision:
        raise Reject("stale", f"hiện trạng {state}@{state_revision}")
# --- A1, A2 và F ------------------------------------------------------------------------------------------------
INVENTORY_LISTS = ("triggers", "service_endpoints", "write_principals", "entrypoints")
INVENTORY_FIELDS = (*INVENTORY_LISTS, "repo", "oid", "deployed_hash", "lock_domain", "durable_state_store", "grant_revoke_authority", "old_instance_revocation_proof",
                    "checked_at_utc", "owner_confirmed", "infra_admin_verified", "active_writers_count", "ambiguous_writes_count")
def classify_service_inventory(record):
    """A1: "U" chưa rõ, "R" đúng một writer canonical, "N" chứng minh không có. Cả ba đều chưa cấp quyền ghi."""
    if type(record) is not dict or any(key not in record for key in INVENTORY_FIELDS): return "U"
    get, writers, unclear = record.get, record["active_writers_count"], record["ambiguous_writes_count"]
    common = (set(record) <= set(INVENTORY_FIELDS) and all(_list_of(_text)(get(key)) for key in INVENTORY_LISTS) and _REPO(get("repo")) and _OID40(get("oid"))
              and _is_utc(get("checked_at_utc")) and _text(get("grant_revoke_authority")) and _text(get("old_instance_revocation_proof"))
              and type(writers) is int and type(unclear) is int)
    if not common or unclear != 0 or writers < 0 or get("owner_confirmed") is not True: return "U"
    if get("infra_admin_verified") is not True: return "U"
    if writers > 1: return "U"
    if writers == 0: return "U" if any(get(key) for key in INVENTORY_LISTS) or get("deployed_hash") is not None else "N"
    proven = (all(get(key) for key in INVENTORY_LISTS) and _HEX64(get("deployed_hash")) and _text(get("lock_domain")) and _text(get("durable_state_store")))
    return "R" if proven else "U"
GRANT = _spec("decision_e5_url:url packet_issue:int1 base_sha:oid spec_hash:hex64 responsible_person:text independent_verifier:text expires_at_utc:utc "
              "budget:budget revocation_method:text execution_mode:text decision_already_used:bool deploy_decision_url:url? write_set:texts",
              phase=_one_of("S", "L"), stage=_one_of("build", "deploy"))
def validate_personal_write_grant(grant, active_grants, phase_s_state, now_utc):
    """A2: hồ sơ quyền ghi cá nhân độc quyền; trả (đạt, lý do)."""
    try:
        check_closed(grant, GRANT, "grant")
        now = parse_utc(now_utc)
    except SchemaError as exc: return False, f"schema: {exc}"
    if not grant["write_set"] or len(set(grant["write_set"])) != len(grant["write_set"]): return False, "write_set"
    if grant["execution_mode"] != "human_direct_under_protocol_3_1_bootstrap": return False, "agent_not_allowed"
    if grant["responsible_person"] not in ALLOWLIST or grant["independent_verifier"] == grant["responsible_person"]: return False, "responsible_or_verifier"
    if len(active_grants) != 0: return False, "not_exclusive"
    if grant["phase"] == "L" and phase_s_state != {"landed": True, "grant_revoked": True}: return False, "phase_s_not_closed"
    if parse_utc(grant["expires_at_utc"]) <= now: return False, "expired"
    if grant["decision_already_used"]: return False, "decision_reused"
    if grant["stage"] == "deploy" and grant["deploy_decision_url"] is None: return False, "deploy_not_approved"
    return True, "ok"
def verify_lease_eligibility_readback(state_event, state_projection, fence, expected, now_utc):
    """F: 8 trường phải khớp trên CẢ HAI nguồn đọc lại độc lập, và cả hai khoá bền đều mở."""
    try:
        validate_state_event(state_event)
        validate_projection(state_projection)
        now, closing = parse_utc(now_utc), expected["activation_close_utc"]
        closed = closing is not None and now >= parse_utc(closing)
    except SchemaError as exc: return False, f"schema: {exc}"
    if state_event["event_type"] not in ("start", "install"): return False, "event_type"
    guarded = state_event["event_type"] == "install" or any(state_event["checkpoint"]["mission_id"] == mission for _, mission in TRANSITIONS)
    if guarded and expected.get("chain_verified") is not True: return False, "Mission có chuyển tiếp MCR: chỉ cổng đọc chuỗi dưới khoá được kết luận"
    for name, source in (("event", state_event), ("projection", state_projection)):
        point = source["checkpoint"]
        seen = {**point, "command_id": source["command_id"], "event_id": source["event_id"]}
        if any(seen[key] != expected[key] for key in ("mission_id", "command_id", "event_id")): return False, f"{name}: định danh"
        if any(seen[key] != expected[key] for key in ("revision", "plan_hash")): return False, f"{name}: revision hoặc plan_hash"
        if point["state"] != "running" or source["state_hash"] != canonical_sha256(point): return False, f"{name}: state"
        if point["last_consumed_event_id"] != expected["event_id"]: return False, f"{name}: last_consumed_event_id"
        if source["activation_close_utc"] != closing: return False, f"{name}: activation_close_utc"
    if closed or fence["dispatch_locked"] is not False or fence["writes_closed"] is not False: return False, "cửa sổ đã đóng hoặc khoá phát việc"
    return True, "ok"
