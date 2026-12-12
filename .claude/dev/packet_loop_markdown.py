"""Source positions for the packet-loop Markdown declarations (Comrak and Parse5)."""

from array import array
from bisect import bisect_right
from collections import namedtuple
from contextlib import ExitStack
import hashlib
import html
import json
import os
from pathlib import Path
from queue import Empty, Queue
import re
import subprocess
from threading import Thread
import time
import xml.etree.ElementTree as ET

LIMIT = 1024**2
COMRAK = ("--config-file", "none", "--to", "xml", "--sourcepos", "--syntax-highlighting", "none")
NODE = ("--no-global-search-paths", "--preserve-symlinks", "--preserve-symlinks-main")  # Keep held names, no realpath.
XML_HEADER = b'<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE document SYSTEM "CommonMark.dtd">\n'
XML_NS = "{http://commonmark.org/xml/1.0}"
FENCE = re.compile(rb" {0,3}(`{3,}|~{3,})(.*)")
POSITION = re.compile(r"([0-9]{1,7}):([0-9]{1,7})-([0-9]{1,7}):([0-9]{1,7})")
TEXT_TRANSFORM = re.compile(r"\\[!-/:-@\[-`{-~]|&(?:#[xX][0-9A-Fa-f]{1,6}|#[0-9]{1,7}|[A-Za-z][A-Za-z0-9]*);")
HTML_TAGS = {"paragraph": "p", "block_quote": "blockquote", "item": "li", "emph": "em", "strong": "strong",
             "link": "a", "thematic_break": "hr", "code_block": "pre", "code": "code", "image": "img"}
LINE_END = re.compile(rb"\r\n|\r|\n")
HTML_NS = "http://www.w3.org/1999/xhtml"
Node = namedtuple("Node", "kind span text attrs parent children")
Part = namedtuple("Part", "kind span text exact")
Piece = namedtuple("Piece", "start end kind span text")


class MarkdownSetup(ValueError):
    pass


class MarkdownParser(ValueError):
    pass


class MarkdownSource(ValueError):
    pass


def invoke(argv, raw, cwd, *, timeout=10, fds=()):
    """Limit both output streams while draining, and reap on every outcome."""
    deadline = time.monotonic() + timeout
    # Windows needs the system directory for Node's native crypto provider.
    env = {}
    if os.name == "nt":
        if not (system_root := os.environ.get("SystemRoot")):
            raise MarkdownSetup("Markdown setup: Windows SystemRoot unavailable")
        env["SystemRoot"] = system_root
    try:
        child = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE, cwd=cwd, env=env, pass_fds=fds)
    except OSError as exc:
        raise MarkdownSetup("Markdown setup: could not start pinned parser") from exc
    done = Queue()

    def read(pipe, limit, label):
        try:
            data = bytearray()
            while chunk := pipe.read1(min(65536, limit - len(data) + 1)):
                if len(data) + len(chunk) > limit:
                    done.put((label, None))
                    return
                data.extend(chunk)
            done.put((label, data))
        except OSError:
            done.put((label, None))

    def write():
        try:
            with child.stdin:
                child.stdin.write(raw)
            done.put(("stdin", b""))
        except OSError:
            done.put(("stdin", None))

    workers = [Thread(target=write),
               Thread(target=read, args=(child.stdout, 16 * LIMIT, "stdout")),
               Thread(target=read, args=(child.stderr, 64 * 1024, "stderr"))]
    try:
        for worker in workers:
            worker.start()
        streams = {}
        for _ in workers:
            label, payload = done.get(timeout=max(0, deadline - time.monotonic()))
            if payload is None:
                raise MarkdownParser(f"Markdown parser: {label} limit or I/O error")
            streams[label] = payload
        if child.wait(timeout=max(0, deadline - time.monotonic())) or streams["stderr"]:
            raise MarkdownParser("Markdown parser: child error")
        return bytes(streams["stdout"])
    except (Empty, subprocess.TimeoutExpired) as exc:
        raise MarkdownParser("Markdown parser: timeout") from exc
    finally:
        if child.poll() is None:
            child.kill()
        child.wait()
        for worker in workers:
            if worker.ident is not None:
                worker.join()
        child.stdin.close()
        child.stdout.close()
        child.stderr.close()


def ast_xml(data):
    # The only DTD allowed is a fixed serialization prefix. ElementTree never
    # receives a declaration, a processing instruction, or an external entity.
    if not data.startswith(XML_HEADER):
        raise MarkdownSetup("Markdown setup: unexpected Comrak XML declaration")
    body = data[len(XML_HEADER):]
    if b"<!" in body or b"<?" in body:
        raise MarkdownParser("Markdown parser: unexpected XML markup")
    try:
        return ET.fromstring(body.decode("utf-8", "strict"))
    except (UnicodeError, ET.ParseError) as exc:
        raise MarkdownParser("Markdown parser: invalid AST XML") from exc


class Source:
    def __init__(self, raw):
        if len(raw) > LIMIT:
            raise MarkdownSource("Markdown source: 1 MiB input limit")
        try:
            raw.decode("utf-8", "strict")
        except UnicodeError as exc:
            raise MarkdownSource("Markdown source: invalid UTF-8") from exc
        self.raw = raw
        self.starts, self.ends = array("I", [0]), array("I")
        for ending in LINE_END.finditer(raw):
            self.starts.append(ending.end())
            self.ends.append(ending.start())
        self.ends.append(len(raw))

    def row(self, offset):
        return bisect_right(self.starts, offset) - 1

    def line(self, row):
        return self.raw[self.starts[row]:self.ends[row]]

    def position(self, value, kind):
        # Comrak uses one-based byte columns and inclusive end columns. The
        # zero end column denotes an empty line. Break nodes include line endings.
        if not value or not (match := POSITION.fullmatch(value)):
            raise MarkdownParser("Markdown parser: missing or invalid AST position")
        first, left, last, right = map(int, match.groups())
        if not 1 <= first <= last <= len(self.starts):
            if kind == "document" and (first, left, last, right) == (1, 1, 0, 0) and not self.raw:
                return (0, 0)
            return None
        start, end = self.starts[first - 1] + left - 1, self.starts[last - 1] + right
        end_limit = self.ends[last - 1]
        if kind in ("linebreak", "softbreak") and last < len(self.starts):
            end_limit = self.starts[last]
        if not (left >= 1 and start <= self.ends[first - 1] and start <= end <= end_limit):
            return None
        if any(off < len(self.raw) and self.raw[off] & 0xC0 == 0x80 for off in (start, end)):
            return None
        return start, end


class Markdown:
    def __init__(self, source, xml):
        self.source = source
        if xml.tag != XML_NS + "document":
            raise MarkdownParser("Markdown parser: invalid AST root")
        self.nodes = []
        self.tree = self._node(xml, None, 0)
        self.rows = []
        self.manifests = []
        self.headings = []

    def _node(self, element, parent, depth):
        kind = element.tag.removeprefix(XML_NS)
        if depth > 220 or kind == element.tag:
            raise MarkdownParser("Markdown parser: invalid AST depth or namespace")
        span = self.source.position(element.get("sourcepos"), kind)
        index = len(self.nodes)
        children = []
        node = Node(kind, span, (element.text or "") if not len(element) else "", element.attrib, parent, children)
        self.nodes.append(node)
        previous = span[0] if span else 0
        for child in element:
            child_index = len(self.nodes)
            nested = self._node(child, index, depth + 1)
            if nested.span and span and not previous <= nested.span[0] <= nested.span[1] <= span[1]:
                # Some normalized AST nodes cannot be positioned as reported.
                # Keep their display text, withhold their source authority.
                nested = nested._replace(span=None)
                self.nodes[child_index] = nested
            if nested.span:
                previous = nested.span[1]
            children.append(nested)
        return node

    def spelling(self, span):
        return self.source.raw[slice(*span)] if span is not None else b""

    def closed_fence(self, node):
        if node.parent != 0 or node.span is None:
            return None
        first = self.source.row(node.span[0])
        last = self.source.row(max(node.span[0], node.span[1] - 1))
        opening = FENCE.fullmatch(self.source.line(first))
        if not opening:
            return None
        closing = FENCE.fullmatch(self.source.line(last)) if last > first else None
        if not (closing and closing[1].startswith(opening[1]) and not closing[2].strip(b" \t")):
            raise MarkdownSource("Markdown unclosed fence/comment")
        if opening[2].strip(b" \t") == b"windows_manifest" and node.attrs.get("info") == "windows_manifest":
            return self.source.raw[self.source.starts[first + 1]:self.source.starts[last]].strip(b" \t\r\n")
        return None


def lf(raw):
    return LINE_END.sub(b"\n", raw).decode("utf-8")


def html_offsets(raw, offset):
    offsets = array("I", [offset])
    previous = ""
    for char in raw.decode("utf-8"):
        if char == "\n" and previous == "\r":
            offsets[-1] += 1
        else:
            offsets.append(offsets[-1] + len(char.encode("utf-8")))
        previous = char
    return offsets


class Layout:
    """Map rendered HTML chunks back to original bytes or synthetic boundaries."""

    def __init__(self, markdown):
        self.markdown = markdown
        self.pieces = []
        self.length = 0
        self.fences = {}
        self.headings = {}
        self.html_origins = {}
        self.repaired = set()

    def add(self, text, kind="markup", span=None):
        if text:
            end = self.length + len(text)
            self.pieces.append(Piece(self.length, end, kind, span, text))
            self.length = end
            if end > 12 * LIMIT:
                raise MarkdownSource("Markdown source: HTML stream limit")

    def render(self, node, role="text"):
        kind, span = node.kind, node.span
        if kind == "block_quote":
            role = "example"
        if kind in ("html_inline", "html_block"):
            raw = self.markdown.spelling(span)
            normalized = lf(raw)
            known = node.text == normalized or (kind == "html_block" and node.text == normalized + "\n")
            if known and span is not None and role != "example" and normalized:
                self.html_origins[self.length] = html_offsets(raw, span[0])
            self.add(normalized if known else node.text, "html" if known and role != "example" else
                     "example_html" if role == "example" else "unmapped_html", span if known else None)
            if known and node.text != normalized:
                self.add("\n", "boundary")
            return
        if kind in ("linebreak", "softbreak"):
            self.add("<br>" if kind == "linebreak" else "\n", "boundary", span)
            return
        tag = HTML_TAGS.get(kind)
        if kind == "heading":
            level = node.attrs.get("level")
            if level not in ("1", "2", "3", "4", "5", "6"):
                raise MarkdownParser("Markdown parser: unexpected heading level")
            tag = "h" + level
            if level == "1" and span and role != "example":
                self.headings[self.length] = node
        elif kind == "list":
            tag = "ol" if node.attrs.get("type") == "ordered" else "ul"
        elif kind == "link" and role != "example":
            # The pinned Comrak build resolves reference labels, including NBSP.
            # Use its result, then check the original source spans as for inline links.
            raw = self.markdown.spelling(span)
            label = node.children[-1].span if node.children else None
            tail = self.markdown.spelling((label[1], span[1])) if span and label else b""
            role = "autolink" if raw.startswith(b"<") else "link" if tail.startswith(b"](") else "reference"
            if span is None:
                role = "uncertain"
        if kind == "code_block":
            payload = self.markdown.closed_fence(node)
            if payload is not None:
                self.fences[self.length] = payload
        if tag:
            self.add(f"<{tag}>", "markup", span)
        if kind == "text":
            self.render_text(node, role)
        elif kind in ("code", "code_block"):
            leaf = "example" if kind == "code_block" or role == "example" else "literal"
            self.add(html.escape(node.text, quote=False), leaf, span)
        elif kind not in ("image", "thematic_break"):
            for child in node.children:
                self.render(child, role)
        if tag and kind not in ("thematic_break", "image"):
            self.add(f"</{tag}>")

    def render_text(self, node, role):
        # This checks an AST text node's spelling. Comrak decides whether an
        # escape or entity was consumed. A round trip is required before slicing.
        span = node.span
        raw = lf(self.markdown.spelling(span))
        ranges = []
        if span and "\n" not in raw and raw != node.text:
            previous = 0
            for match in TEXT_TRANSFORM.finditer(raw):
                literal = raw[previous:match.start()]
                ranges.append((literal, literal))
                token = match[0]
                shown = token[1:] if token.startswith("\\") else html.unescape(token)
                ranges.append((token, shown))
                previous = match.end()
            ranges.append((raw[previous:], raw[previous:]))
        if ranges and "".join(shown for _, shown in ranges) == node.text:
            offset = span[0]
            for original, shown in ranges:
                end = offset + len(original.encode("utf-8"))
                self.add(html.escape(shown, quote=False), role, (offset, end))
                offset = end
        else:
            self.add(html.escape(node.text, quote=False), role, span)

    def reconcile(self, output):
        layout = "".join(piece.text for piece in self.pieces)
        utf16 = array("i", [0])
        for i, ch in enumerate(layout, 1):
            if ord(ch) >= 0x10000:
                utf16.append(-1)  # The middle of a surrogate pair is no boundary.
            utf16.append(i)
        starts = [piece.start for piece in self.pieces]
        try:
            events = json.loads(output.decode("utf-8"))
        except (UnicodeError, ValueError, RecursionError) as exc:
            raise MarkdownParser("Markdown parser: invalid Parse5 JSON") from exc
        if type(events) is not list:
            raise MarkdownParser("Markdown parser: invalid Parse5 events")

        row, rows, manifests, headings = [], [], [], []
        comment_ends = set()

        def cut():
            if row:
                rows.append(tuple(row))
                row.clear()

        for event in events:
            if type(event) is not list or len(event) != 6:
                raise MarkdownParser("Markdown parser: invalid Parse5 event")
            kind, start, end, value, ns, hidden = event
            if (kind not in ("open", "close", "element", "comment", "text") or type(value) is not str
                    or type(ns) is not str or type(hidden) is not bool):
                raise MarkdownParser("Markdown parser: invalid Parse5 event type")
            parts = []
            eof_comment = kind == "comment" and end == len(utf16)
            if eof_comment:
                end -= 1  # Parse5 includes one EOF position in unfinished comments.
            if start is not None or end is not None:
                if not (type(start) is type(end) is int and 0 <= start < end < len(utf16)
                        and utf16[start] >= 0 and utf16[end] >= 0):
                    raise MarkdownParser("Markdown parser: invalid Parse5 UTF-16 location")
                left, right = utf16[start], utf16[end]
                for i in range(bisect_right(starts, left) - 1, len(starts)):
                    piece = self.pieces[i]
                    if piece.start >= right:
                        break
                    parts.append(piece)
            if kind == "comment" and parts and layout.startswith("<!--", left):
                piece = parts[0]
                raw_row = layout.count("\n", piece.start, left)
                origin = (piece.start, raw_row)
                proven_close = any(p.start in self.repaired and right == p.start + 3 for p in parts)
                if any(p.kind == "markup" for p in parts) and not proven_close:
                    if origin in comment_ends and (repair := self.reopened(parts, piece, left)) is not None:
                        self.repaired.add(self.pieces[repair].start)
                        self.pieces[repair] = self.pieces[repair]._replace(text="-->   ", kind="boundary", span=None)
                        return False
                    raise MarkdownSource("HTML comment crosses block boundary")
                if eof_comment or not layout[left:right].endswith("-->"):
                    if "</pre>" in layout[left:right].lower():
                        raise MarkdownSource("HTML comment crosses block boundary")
                    raise MarkdownSource("Markdown unclosed fence/comment")
                if len(parts) == 1 and piece.kind == "html":
                    comment_ends.add((piece.start, layout.count("\n", piece.start, right)))
            if hidden:
                continue
            if (kind in ("open", "element") and parts and parts[0].kind in ("html", "unmapped_html")
                    and any(p.kind == "markup" for p in parts)):
                uncertain = tuple(Part("uncertain", p.span, html.unescape(p.text), False)
                                  for p in parts if p.kind in ("text", "link", "reference", "uncertain")
                                  and p.start < right and p.end > left)
                if uncertain:
                    rows.append(uncertain)
            if kind in ("open", "close") and ns == HTML_NS and parts:
                cut()
                whole_tag = len(parts) == 1 and parts[0].start == left and parts[0].end == right
                if whole_tag and kind == "open" and value == "pre" and left in self.fences:
                    manifests.append(self.fences[left])
                if whole_tag and kind == "open" and value == "h1" and left in self.headings:
                    headings.append(self.headings[left])
            if kind == "text" and value:
                if not parts:
                    self.split(Part("uncertain", None, value, False), row, cut)
                    continue
                fragments = self.text(parts, left, right, value)
                for part in fragments:
                    self.split(part, row, cut)
        cut()
        self.markdown.rows = rows
        self.markdown.manifests = manifests
        self.markdown.headings = headings
        return True

    def reopened(self, parts, opening, left):
        # A raw comment can close and reopen on one CommonMark block's last
        # line. Parse5 reports the reopened comment crossing synthetic markup.
        # Preserve an original, standalone closer that Comrak escaped as text
        # in the following block. Let Parse5 decide the extent again.
        if opening.kind != "html":
            return None
        raw = self.markdown.source
        offset = self.html_origins[opening.start][left - opening.start]
        closing = raw.raw.find(b"-->", offset + 4)
        for part in parts[1:]:
            if part.kind == "text" and part.span == (closing, closing + 3) and part.text == "--&gt;":
                row = raw.row(closing)
                if raw.line(row).strip(b" \t") == b"-->":
                    return bisect_right(self.pieces, part.start, key=lambda piece: piece.start) - 1
        return None

    def text(self, parts, left, right, value):
        result = []
        for piece in parts:
            begin, end = max(left, piece.start), min(right, piece.end)
            raw = piece.text[begin - piece.start:end - piece.start]
            if piece.kind in ("markup", "example_html") and len(parts) > 1:
                continue
            span = piece.span
            role = piece.kind if span is not None or piece.kind == "boundary" else "uncertain"
            if piece.kind == "html" and span is not None:
                offsets = self.html_origins[piece.start]
                span = (offsets[begin - piece.start], offsets[end - piece.start])
            elif begin != piece.start or end != piece.end:
                span = None
                if role != "boundary":
                    role = "uncertain"
            decoded = value if len(parts) == 1 and piece.kind in ("html", "unmapped_html", "example_html") else html.unescape(raw)
            exact = span is not None and lf(self.markdown.spelling(span)) == decoded
            result.append(Part(role, span, decoded, exact))
        if "".join(p.text for p in result) == value:
            return result
        return [Part("uncertain", None, value, False)]

    def split(self, part, row, cut):
        span = part.span
        chunks = part.text.split("\n")
        if len(chunks) == 1:
            if part.kind not in ("example", "example_html"):
                row.append(part)
            return
        offset = span[0] if part.exact else None
        for i, chunk in enumerate(chunks):
            if i:
                cut()
            end = offset + len(chunk.encode("utf-8")) if offset is not None else None
            if chunk and part.kind not in ("example", "example_html"):
                row.append(part._replace(span=(offset, end) if offset is not None else span, text=chunk))
            if end is not None and i + 1 < len(chunks):
                offset = self.markdown.source.starts[self.markdown.source.row(end) + 1]


def analyze(raw, *, stage_tools, oid=None, cache=None):
    source = Source(raw)
    if oid is not None:
        computed = hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()
        if computed != oid:
            raise MarkdownSource("Markdown source: verified Git blob identity mismatch")
        if cache is not None and oid in cache:
            return cache[oid]
    with ExitStack() as hold:
        try:  # One held stage object serves inventory verification and every parser start, POSIX children included. The wrapper's binding is passed explicitly: object, path and sealed custody record.
            root, comrak, node, driver, fds = hold.enter_context(stage_tools.session(Path(os.environ.get(stage_tools.STAGE_ENV, "")), os.environ.get(stage_tools.STAGE_ID_ENV)))
        except (KeyError, OSError, ValueError) as exc:
            raise MarkdownSetup(f"Markdown setup: {exc}") from exc
        markdown = Markdown(source, ast_xml(invoke([comrak, *COMRAK], raw, root, fds=fds)))
        layout = Layout(markdown)
        layout.render(markdown.tree)
        for _ in range(8):
            payload = json.dumps("".join(piece.text for piece in layout.pieces), ensure_ascii=False).encode("utf-8")
            if len(payload) > 12 * LIMIT:
                raise MarkdownSource("Markdown source: serialized HTML stream limit")
            if layout.reconcile(invoke([node, *NODE, driver], payload, root, fds=fds)):
                break
        else:
            raise MarkdownSource("Markdown source: repeated HTML comment boundary")
    if oid is not None and cache is not None:
        cache[oid] = markdown
    return markdown
