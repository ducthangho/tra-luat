"""Cổng ghi bảo vệ duy nhất trong một gate_dir (một máy): khoá OS, fence bền, capability và vòng đời intent.
Thứ tự bền quyết định khả năng phục hồi: intent "dispatched" luôn được fsync TRƯỚC request đầu tiên, nên
"prepared" chứng minh chưa gửi, còn "dispatched" mà không đọc thấy kết quả là BẤT ĐỊNH và cấm gửi lại."""
import errno, os, secrets
from contextlib import contextmanager
from pathlib import Path
import schema as S
if os.name == "nt": import msvcrt
else: import fcntl
EVENT_KINDS = ("state_event", "paused_event")
KINDS = EVENT_KINDS + ("audit", "state_projection")
OPEN_STATUSES = ("prepared", "dispatched", "committed_verified")
STATUSES = OPEN_STATUSES + ("aborted_before_send", "settled")
INTENT_KEYS = {"intent_id", "kind", "parent_event_id", "fence_epoch", "holder_id", "expected_object_sha256", "target_key", "status"}

class GateError(Exception): """Trạng thái bền của cổng hỏng hoặc bị dùng sai."""
class BusyError(GateError): """Tiến trình khác đang giữ write.lock."""
class AmbiguousError(GateError): """Có lần ghi chưa rõ kết quả: chỉ được đối chiếu, không được ghi tiếp."""
class StaleFenceError(GateError): """Người ghi không còn quyền: sai holder, epoch cũ, đã thu hồi hoặc capability không do cổng cấp."""
class WritesClosedError(StaleFenceError): """Cổng ghi đã đóng hẳn với mọi holder."""

class WriteCapability:
    """Vé ghi dùng một lần; chỉ có giá trị khi token còn nằm trong sổ của chính cổng đã cấp."""
    __slots__ = ("kind", "holder_id", "fence_epoch", "_token")
    def __init__(self, kind, holder_id, fence_epoch, token): self.kind, self.holder_id, self.fence_epoch, self._token = kind, holder_id, fence_epoch, token
def _os_lock(fd, hold):
    if os.name == "nt":
        os.lseek(fd, 0, os.SEEK_SET)
        msvcrt.locking(fd, msvcrt.LK_NBLCK if hold else msvcrt.LK_UNLCK, 1)
    else: fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB if hold else fcntl.LOCK_UN)
def _lock_fd(fd):
    try: _os_lock(fd, True)
    except OSError as exc:
        if isinstance(exc, (BlockingIOError, PermissionError)) or exc.errno in (errno.EACCES, errno.EDEADLK): raise BusyError("write.lock đang có chủ") from exc
        raise

class ProtectedWriteGate:
    def __init__(self, gate_dir, clock):
        self.dir, self.clock = Path(gate_dir), clock
        self.dir.mkdir(parents=True, exist_ok=True)
        self._fd, self._issued = None, {}
    def _lock(self):  # --- Khoá OS và tệp bền ---
        if self._fd is not None: raise GateError("cổng này đang giữ khoá")
        fd = os.open(self.dir / "write.lock", os.O_CREAT | os.O_RDWR, 0o600)
        os.set_inheritable(fd, False)
        try: _lock_fd(fd)
        except BaseException:
            os.close(fd)
            raise
        self._fd = fd
    def release(self):
        if self._fd is not None:
            fd, self._fd = self._fd, None
            self._issued.clear()
            try: _os_lock(fd, False)
            except OSError: pass
            finally: os.close(fd)
    def _require_lock(self):
        if self._fd is None: raise StaleFenceError("không giữ write.lock")
    def _replace(self, name, obj):
        self._require_lock()
        self._store(f"{name}.tmp", "wb", obj)
        os.replace(self.dir / f"{name}.tmp", self.dir / name)
        self._sync_dir()
    def _store(self, name, mode, obj):
        with open(self.dir / name, mode) as handle:
            handle.write(S.canonical_json(obj).encode("utf-8") + b"\n")
            handle.flush()
            os.fsync(handle.fileno())
    def _sync_dir(self):
        if os.name != "nt":
            fd = os.open(self.dir, os.O_RDONLY)
            try: os.fsync(fd)
            finally: os.close(fd)
    def _load(self, name):
        self._require_lock()
        try: return S.loads_strict((self.dir / name).read_text(encoding="utf-8"))
        except FileNotFoundError: return None
        except (S.SchemaError, UnicodeDecodeError) as exc: raise GateError(f"{name} hỏng: {exc}") from exc
    def _rows(self, name):
        """Đọc JSONL; đuôi không có newline là bản ghi bị ngắt giữa chừng, chưa từng được fsync xong nên cắt bỏ."""
        self._require_lock()
        path = self.dir / name
        data = path.read_bytes() if path.exists() else b""
        whole = data[:data.rfind(b"\n") + 1]
        if whole != data:
            with open(path, "r+b") as handle:
                handle.truncate(len(whole))
                os.fsync(handle.fileno())
        try: return [S.loads_strict(line) for line in whole.decode("utf-8").split("\n") if line]
        except (S.SchemaError, UnicodeDecodeError) as exc: raise GateError(f"{name} hỏng: {exc}") from exc
    def _append(self, name, obj):
        self._rows(name)
        self._store(name, "ab", obj)
        self._sync_dir()
    def read_fence(self):  # --- Fence ---
        fence = self._load("fence.json")
        if fence is None:
            if any((self.dir / name).exists() for name in ("intents.jsonl", "witness.json")): raise GateError("mất fence.json trong khi còn lịch sử ghi")
            return None
        try: return S.check_closed(fence, S.FENCE, "fence")
        except S.SchemaError as exc: raise GateError(str(exc)) from exc
    def _save_fence(self, **changes): self._replace("fence.json", S.check_closed({**(self.read_fence() or {}), **changes}, S.FENCE, "fence"))
    def _rotate(self, holder_id):
        fence = self.read_fence()
        if fence is None:
            self._save_fence(schema="mission_write_fence.v1", fence_epoch=1, holder_id=holder_id, acquired_at_utc=self.clock(), revoked_epochs=[],
                             revoked_holders=[], dispatch_locked=False, writes_closed=False, in_flight_intent_id=None, ambiguous_block=None)
        else: self._save_fence(fence_epoch=fence["fence_epoch"] + 1, holder_id=holder_id, acquired_at_utc=self.clock())
    def acquire(self, holder_id):
        """Lấy khoá OS rồi nhận epoch mới. Còn lần ghi chưa kết toán thì giữ nguyên chủ cũ: chỉ được đối chiếu."""
        self._lock()
        try:
            fence = self.read_fence()
            if fence is not None and holder_id in fence["revoked_holders"]: raise StaleFenceError(f"holder {holder_id} đã bị thu hồi")
            for intent in self.intents().values():
                if intent["status"] == "prepared": self.abort(intent)
            fence = self.read_fence()
            unresolved = fence is not None and (fence["in_flight_intent_id"] or fence["ambiguous_block"])
            if not unresolved: self._rotate(holder_id)
        except BaseException:
            self.release()
            raise
    @contextmanager
    def session(self, holder_id):
        self.acquire(holder_id)
        try: yield self
        finally: self.release()
    def adopt(self, holder_id):
        """Nhận epoch mới sau khi lần ghi dở đã được đối chiếu xong với nguồn bền."""
        fence, intent = self.read_fence(), self.in_flight()
        if fence["ambiguous_block"] is not None: raise AmbiguousError("còn ambiguous_block")
        if intent is not None and intent["kind"] != "state_projection" and intent["status"] != "committed_verified": raise AmbiguousError("còn intent chưa rõ kết quả")
        self._rotate(holder_id)
    def lock_dispatch(self): self._save_fence(dispatch_locked=True)
    def revoke(self, holder_id):
        """Thu hồi writer: đóng cả khoá phát việc lẫn cổng ghi; dấu vết ghi dở được giữ nguyên."""
        self._lock()
        try:
            if self.read_fence() is None: self._rotate(holder_id)
            fence = self.read_fence()
            self._save_fence(revoked_holders=sorted({*fence["revoked_holders"], holder_id}), revoked_epochs=sorted({*fence["revoked_epochs"], fence["fence_epoch"]}),
                             fence_epoch=fence["fence_epoch"] + 1, dispatch_locked=True, writes_closed=True)
        finally: self.release()
    def _check_writer(self, holder_id, fence_epoch):  # --- Capability ---
        self._require_lock()
        fence = self.read_fence()
        if fence["writes_closed"]: raise WritesClosedError("cổng ghi đã đóng")
        if holder_id != fence["holder_id"]: raise StaleFenceError("không phải holder hiện hành")
        if holder_id in fence["revoked_holders"]: raise StaleFenceError("holder đã bị thu hồi")
        if fence_epoch != fence["fence_epoch"]: raise StaleFenceError("fence_epoch cũ")
        if fence_epoch in fence["revoked_epochs"]: raise StaleFenceError("fence_epoch đã bị thu hồi")
    def authorize_write(self, holder_id, fence_epoch, kind):
        if kind not in KINDS: raise GateError(f"kind lạ: {kind}")
        self._check_writer(holder_id, fence_epoch)
        token = secrets.token_hex(16)
        self._issued[token] = (kind, holder_id, fence_epoch)
        return WriteCapability(kind, holder_id, fence_epoch, token)
    def consume(self, cap, kind):
        """Transport gọi ngay trước I/O: vé phải do cổng này cấp, đúng kind, chưa dùng, và writer vẫn còn quyền."""
        issued = self._issued.pop(cap._token, None) if type(cap) is WriteCapability else None
        if issued is None or issued != (kind, cap.holder_id, cap.fence_epoch): raise StaleFenceError("capability không do cổng cấp hoặc đã dùng")
        self._check_writer(cap.holder_id, cap.fence_epoch)
    def intents(self):  # --- Vòng đời intent ---
        latest = {}
        for row in self._rows("intents.jsonl"):
            if set(row) != INTENT_KEYS or row["kind"] not in KINDS or row["status"] not in STATUSES: raise GateError("intents.jsonl có bản ghi sai schema")
            latest[row["intent_id"]] = row
        return latest
    def in_flight(self):
        intent_id = (self.read_fence() or {}).get("in_flight_intent_id")
        if intent_id is None: return None
        try: return self.intents()[intent_id]
        except KeyError as exc: raise GateError("in_flight_intent_id không có trong intents.jsonl") from exc
    def _record(self, intent, status):
        intent["status"] = status
        self._append("intents.jsonl", intent)
    def prepare(self, kind, expected_object_sha256, target_key, parent_event_id=None):
        fence = self.read_fence()
        if (kind == "state_projection") != (parent_event_id is not None): raise GateError("parent_event_id chỉ dành cho state_projection")
        if kind != "state_projection" and fence["in_flight_intent_id"] is not None: raise AmbiguousError("còn intent chưa kết toán")
        intent = {"intent_id": f"intent-{len(self.intents()) + 1:06d}", "kind": kind, "parent_event_id": parent_event_id, "fence_epoch": fence["fence_epoch"],
                  "holder_id": fence["holder_id"], "expected_object_sha256": expected_object_sha256, "target_key": target_key, "status": "prepared"}
        self._append("intents.jsonl", intent)
        if kind == "state_projection": self._save_fence(in_flight_intent_id=intent["intent_id"])
        return intent
    def dispatch(self, intent):
        """Fence trước, sổ sau: hỏng ở giữa thì sổ vẫn ghi "prepared", tức chứng minh được là chưa gửi."""
        self._save_fence(in_flight_intent_id=intent["intent_id"])
        self._record(intent, "dispatched")
    def abort(self, intent):
        if intent["status"] != "prepared": raise GateError("chỉ huỷ được intent chắc chắn chưa gửi")
        self._record(intent, "aborted_before_send")
        fence = self.read_fence()
        if fence is not None and fence["in_flight_intent_id"] == intent["intent_id"]: self._save_fence(in_flight_intent_id=None)
    def commit(self, intent):
        """Đã đọc lại thấy đúng băm trên nguồn bền. Projection sửa được nên không bao giờ là witness."""
        if intent["status"] not in ("committed_verified", "settled"): self._record(intent, "committed_verified")
        column = "events" if intent["kind"] in EVENT_KINDS else "rejected" if intent["kind"] == "audit" else None
        witness = self.witness()
        if column is not None and intent["expected_object_sha256"] not in witness[column]:
            witness[column].append(intent["expected_object_sha256"])
            self._replace("witness.json", witness)
        block = self.read_fence()["ambiguous_block"]
        if block is not None and block["intent_id"] == intent["intent_id"]: self._save_fence(ambiguous_block=None)
    def settle(self, intent):
        """Kết toán audit, hoặc projection cùng event cha; projection của paused đóng luôn cổng ghi.
        Sổ trước, fence sau: hỏng ở giữa thì in_flight_intent_id vẫn còn để lượt sau kết toán lại, idempotent."""
        changes, rows = {"in_flight_intent_id": None}, [intent]
        if intent["kind"] == "state_projection":
            parent = intent["parent_event_id"]
            family = [row for row in self.intents().values() if row["intent_id"] != intent["intent_id"] and parent in (row["target_key"], row["parent_event_id"])]
            if not any(row["kind"] in EVENT_KINDS for row in family): raise GateError("projection không có event cha")
            if any(row["kind"] == "paused_event" for row in family): changes["writes_closed"] = True
            rows += [row for row in family if row["status"] in OPEN_STATUSES]
        elif intent["kind"] != "audit": raise GateError("event chỉ được kết toán cùng projection của nó")
        for row in rows:
            if row["status"] != "settled": self._record(row, "settled")
        self._save_fence(**changes)
    def mark_ambiguous(self, intent):
        if self.read_fence()["ambiguous_block"] is None:
            self._save_fence(ambiguous_block={"intent_id": intent["intent_id"], "kind": intent["kind"], "detected_at_utc": self.clock()})
        self.incident("ambiguous_write", f"{intent['intent_id']} {intent['kind']} {intent['expected_object_sha256']}")
    def clear_ambiguous_projection(self, intent):
        """Đã đọc thấy đúng một comment projection: PATCH lại nó là idempotent nên không còn bất định."""
        if intent["kind"] != "state_projection": raise GateError("chỉ projection mới được PATCH lại")
        self._save_fence(ambiguous_block=None)
    def witness(self):  # --- Witness, sự cố và chặn ngoài ---
        found = self._load("witness.json")
        if found is None: return {"events": [], "rejected": []}
        if type(found) is not dict or set(found) != {"events", "rejected"} or not all(type(column) is list for column in found.values()):
            raise GateError("witness.json sai schema")
        return found
    def incident(self, code, detail):
        """Ghi sổ sự cố ngoài chuỗi; cùng một lỗi lặp lại không sinh thêm dòng."""
        seen = [(row["code"], row["detail"]) for row in self._rows("incident_audit.jsonl")]
        if (code, detail) not in seen: self._append("incident_audit.jsonl", {"code": code, "detail": detail, "detected_at_utc": self.clock()})
    def block(self, receipt):
        S.check_closed(receipt, S.BLOCK_RECEIPT, "external_block_receipt")
        current = self.active_block()
        if current is None or current["block_id"] != receipt["block_id"]: self._append("external_blocks.jsonl", receipt)
    def active_block(self):
        rows = self._rows("external_blocks.jsonl")
        return rows[-1] if rows and rows[-1]["schema"] == "external_block_receipt.v1" else None
    def clear_block(self, block_id, audit_sha256, budget_used):
        current = self.active_block()
        if current is None or current["block_id"] != block_id: raise GateError("block_id không hiện hành")
        self._append("external_blocks.jsonl", {"schema": "external_block_cleared.v1", "block_id": block_id, "audit_sha256": audit_sha256, "budget_used": budget_used})
    def carried_budget(self):
        """Ngân sách đã dùng theo biên nhận gần nhất; chặn rồi gỡ không được làm mất số đã đếm."""
        rows = self._rows("external_blocks.jsonl")
        return rows[-1]["budget_used"] if rows else None
