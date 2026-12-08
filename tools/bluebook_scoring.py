"""College Board's official raw-to-scale conversions for the SAT practice tests, read out of the scoring guides.

    PYTHONPATH=. python3 tools/bluebook_scoring.py            reads material/bluebook/scoring-sat-practice-test-*-digital.pdf,
                                                            checks every table (complete, on the scale, middles never falling), writes material/bluebook/scoring.json
    PYTHONPATH=. python3 tools/bluebook_scoring.py --check    re-reads the PDFs and fails if scoring.json or
                                                            server/data/cb_conversion.json differs

server/data/cb_conversion.json is the curve server/scoring.py converts with: per section, at each raw score of the
paper form (as a share of the form), the middle of College Board's printed range averaged over the eight tests;
full marks is 800, the top every guide prints for a perfect section.

The guides were downloaded on 2026-12-07 from https://satsuite.collegeboard.org/practice/practice-tests/paper
(the links https://satsuite.collegeboard.org/media/pdf/scoring-sat-practice-test-<n>-digital.pdf, n = 4 to 11).
They score the paper (linear) version of each digital practice test: 33 + 33 Reading and Writing questions,
27 + 27 Math, and each section's raw score (questions right, both modules) maps to a lower and an upper section
score. Nothing here is typed in by hand: every number comes out of the PDF, so the table is College Board's or the
script fails. The box has no PDF library, so a small reader (Flate streams, object streams, ToUnicode maps, form
XObjects) is built in.
"""
from __future__ import annotations

import json
import pathlib
import re
import sys
import zlib

DIR = pathlib.Path("material/bluebook")
OUT = DIR / "scoring.json"
SERVER = pathlib.Path("server/data/cb_conversion.json")     # what server/scoring.py reads (material/ is not deployed)
URL = "https://satsuite.collegeboard.org/media/pdf/scoring-sat-practice-test-{n}-digital.pdf"
TESTS = range(4, 12)
RAW_MAX = {"rw": 66, "math": 54}


def text_runs(path) -> list[tuple[int, float, float, str]]:
    """(page, y, x, text) for every text-showing operator, pages in reading order."""
    data = pathlib.Path(path).read_bytes()
    objs, streams = {}, {}
    objs, streams = {}, {}

    def body_stream(raw):
        m = re.search(rb"stream\r?\n", raw)
        if not m:
            return raw, None
        head = raw[:m.start()]
        lm = re.search(rb"/Length\s+(\d+)(\s+\d+\s+R)?", head)
        s = raw[m.end():]
        if lm and not lm.group(2):
            s = s[:int(lm.group(1))]
        else:
            s = s[:s.rfind(b"endstream")]
        if b"FlateDecode" in head:
            try:
                s = zlib.decompress(s)
            except Exception:
                try:
                    s = zlib.decompressobj().decompress(s)
                except Exception:
                    s = b""
        return head, s

    for m in re.finditer(rb"(\d+)\s+(\d+)\s+obj\b(.*?)endobj", data, re.S):
        head, s = body_stream(m.group(3))
        objs[int(m.group(1))] = head
        if s is not None:
            streams[int(m.group(1))] = s
    for n, head in list(objs.items()):
        if b"/ObjStm" in head:
            s = streams[n]
            N = int(re.search(rb"/N\s+(\d+)", head).group(1)); F = int(re.search(rb"/First\s+(\d+)", head).group(1))
            nums = list(map(int, s[:F].split()))
            pairs = [(nums[2 * i], nums[2 * i + 1]) for i in range(N)]
            for i, (on, off) in enumerate(pairs):
                end = pairs[i + 1][1] if i + 1 < N else len(s) - F
                objs.setdefault(on, s[F + off:F + end])

    def ref(head, key):
        m = re.search(rb"/" + key + rb"\s*(\d+)\s+\d+\s+R", head)
        return int(m.group(1)) if m else None

    def dict_entries(blob):
        return {k.decode(): int(v) for k, v in re.findall(rb"/([\w.+-]+)\s*(\d+)\s+\d+\s+R", blob)}

    def subdict(head, key):
        m = re.search(rb"/" + key + rb"\s*(\d+\s+\d+\s+R|<<)", head)
        if not m:
            return b""
        if m.group(1) != b"<<":
            return objs.get(int(m.group(1).split()[0]), b"")
        i, depth = m.end() - 2, 0
        for j in range(i, len(head)):
            if head[j:j + 2] == b"<<": depth += 1
            if head[j:j + 2] == b">>":
                depth -= 1
                if depth == 0: return head[i:j + 2]
        return head[i:]

    cmaps = {}
    def cmap_for(fontnum):
        if fontnum in cmaps: return cmaps[fontnum]
        head = objs.get(fontnum, b""); tu = ref(head, b"ToUnicode"); mp = {}; width = 1
        if tu and tu in streams:
            c = streams[tu]
            for blk in re.findall(rb"beginbfchar(.*?)endbfchar", c, re.S):
                for a, b in re.findall(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", blk):
                    mp[int(a, 16)] = bytes.fromhex(b.decode()).decode("utf-16-be", "replace"); width = len(a) // 2
            for blk in re.findall(rb"beginbfrange(.*?)endbfrange", c, re.S):
                for a, b, d in re.findall(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*(<[0-9A-Fa-f]+>|\[[^\]]*\])", blk):
                    lo, hi = int(a, 16), int(b, 16); width = len(a) // 2
                    if d.startswith(b"<"):
                        base = int(d[1:-1], 16)
                        for k in range(lo, hi + 1): mp[k] = chr(base + k - lo)
                    else:
                        for k, h in zip(range(lo, hi + 1), re.findall(rb"<([0-9A-Fa-f]+)>", d)):
                            mp[k] = bytes.fromhex(h.decode()).decode("utf-16-be", "replace")
        cmaps[fontnum] = (mp, width)
        return cmaps[fontnum]

    def decode(raw, fontnum):
        mp, w = cmap_for(fontnum) if fontnum else ({}, 1)
        if not mp: return raw.decode("latin1")
        out = []
        for i in range(0, len(raw) - w + 1, w):
            code = int.from_bytes(raw[i:i + w], "big"); out.append(mp.get(code, "?"))
        return "".join(out)

    def lit(s):
        s = re.sub(rb"\\([nrtbf()\\]|[0-7]{1,3})", lambda m: {b"n": b"\n", b"r": b"\r", b"t": b"\t", b"b": b"\b", b"f": b"\f", b"(": b"(", b")": b")", b"\\": b"\\"}.get(m.group(1), bytes([int(m.group(1), 8) & 255]) if m.group(1)[:1].isdigit() else m.group(1)), s)
        return s

    TOK = re.compile(rb"\((?:\\.|[^\\)])*\)|<[0-9A-Fa-f\s]*>|\[|\]|/[^\s/\[\]()<>]+|[-+]?\d*\.?\d+|[A-Za-z'\"*]+\d?\*?|<<|>>", re.S)

    def run(content, fonts, xobjs, page, out, ctm=(1, 0, 0, 1, 0, 0)):
        stack, font, tm, tl, arr = [], None, [1, 0, 0, 1, 0, 0], 0, None
        lx = [0, 0]
        for t in TOK.findall(content):
            if t == b"[": arr = []; continue
            if t == b"]": stack.append(arr); arr = None; continue
            if arr is not None:
                arr.append(t); continue
            if t[:1] in b"(<" and t[:2] != b"<<":
                stack.append(t); continue
            if t[:1] == b"/" or re.fullmatch(rb"[-+]?\d*\.?\d+", t):
                stack.append(t); continue
            op = t
            def num(x):
                try: return float(x)
                except: return 0.0
            if op == b"BT": tm = [1, 0, 0, 1, 0, 0]; lx = [0, 0]
            elif op == b"Tf" and len(stack) >= 2: font = fonts.get(stack[-2][1:].decode(), None)
            elif op == b"Tm" and len(stack) >= 6: tm = [num(x) for x in stack[-6:]]; lx = [tm[4], tm[5]]
            elif op in (b"Td", b"TD") and len(stack) >= 2:
                dx, dy = num(stack[-2]), num(stack[-1]); lx = [lx[0] + dx * tm[0] + dy * tm[2], lx[1] + dx * tm[1] + dy * tm[3]]
                if op == b"TD": tl = -dy
            elif op == b"TL" and stack: tl = num(stack[-1])
            elif op == b"T*": lx = [lx[0] - tl * tm[2], lx[1] - tl * tm[3]]
            elif op in (b"Tj", b"TJ", b"'", b'"') and stack:
                if op in (b"'", b'"'): lx = [lx[0] - tl * tm[2], lx[1] - tl * tm[3]]
                v = stack[-1]; parts = v if isinstance(v, list) else [v]
                s = ""
                for p in parts:
                    if p[:1] == b"(": s += decode(lit(p[1:-1]), font)
                    elif p[:1] == b"<": s += decode(bytes.fromhex(re.sub(rb"\s", b"", p[1:-1]).decode() + ("0" if len(re.sub(rb"\s", b"", p[1:-1])) % 2 else "")), font)
                    elif re.fullmatch(rb"[-+]?\d*\.?\d+", p) and float(p) < -200: s += " "
                x = ctm[0] * lx[0] + ctm[2] * lx[1] + ctm[4]; y = ctm[1] * lx[0] + ctm[3] * lx[1] + ctm[5]
                out.append((page, round(y, 1), round(x, 1), s))
            elif op == b"cm" and len(stack) >= 6:
                a, b, c, d, e, f = [num(x) for x in stack[-6:]]; A, B, C, D, E, F = ctm
                ctm = (a * A + b * C, a * B + b * D, c * A + d * C, c * B + d * D, e * A + f * C + E, e * B + f * D + F)
            elif op == b"Do" and stack:
                n = xobjs.get(stack[-1][1:].decode())
                if n in streams and b"/Form" in objs.get(n, b""):
                    h = objs[n]; res = subdict(h, b"Resources")
                    run(streams[n], {**fonts, **dict_entries(subdict(res, b"Font"))}, {**xobjs, **dict_entries(subdict(res, b"XObject"))}, page, out, ctm)
            stack = [] if op not in (b"[", b"]") else stack

    pages = [n for n, h in objs.items() if re.search(rb"/Type\s*/Page\b", h)]
    # page order via the Pages tree Kids
    order = []
    def walk(n):
        h = objs.get(n, b"")
        if re.search(rb"/Type\s*/Page\b", h): order.append(n); return
        km = re.search(rb"/Kids\s*\[(.*?)\]", h, re.S)
        for k in re.findall(rb"(\d+)\s+\d+\s+R", km.group(1)) if km else []: walk(int(k))
    root = [n for n, h in objs.items() if re.search(rb"/Type\s*/Pages\b", h) and b"/Parent" not in h]
    for r in root: walk(r)
    out = []
    for i, n in enumerate(order or pages, 1):
        h = objs[n]; res = subdict(h, b"Resources")
        fonts = dict_entries(subdict(res, b"Font")); xo = dict_entries(subdict(res, b"XObject"))
        cm = re.search(rb"/Contents\s*(\[(.*?)\]|(\d+)\s+\d+\s+R)", h, re.S)
        ids = [int(x) for x in re.findall(rb"(\d+)\s+\d+\s+R", cm.group(1))] if cm else []
        content = b"\n".join(streams.get(k, b"") for k in ids)
        run(content, fonts, xo, i, out)
    return sorted(out, key=lambda r: (r[0], -r[1], r[2]))

def table(path) -> dict:
    """The 'Raw Score Conversion Table: Section Scores' of one guide: {section: {raw: [lower, upper]}}."""
    runs = text_runs(path)
    page = next(p for p, _, _, s in runs if "Raw Score Conversion Table" in s and p > 3)
    rows: dict[float, list[tuple[float, str]]] = {}
    for p, y, x, s in runs:
        if p == page and s.strip():
            rows.setdefault(y, []).append((x, s.strip()))
    out = {"rw": {}, "math": {}}
    for y, cells in rows.items():
        vals = [s for _, s in sorted(cells)]
        if not vals or not all(re.fullmatch(r"\d{1,3}", v) for v in vals):
            continue
        nums = list(map(int, vals))
        # one printed row: raw, R&W lower, R&W upper, Math lower, Math upper, then the second column's raw,
        # R&W lower, R&W upper and (while raw <= 54) Math lower, Math upper
        for chunk in (nums[:5], nums[5:]):
            if len(chunk) not in (3, 5):
                continue
            raw = chunk[0]
            out["rw"][raw] = chunk[1:3]
            if len(chunk) == 5:
                out["math"][raw] = chunk[3:5]
    return {sec: {str(k): out[sec][k] for k in sorted(out[sec])} for sec in out}


def problems(t: dict) -> list[str]:
    bad = []
    for sec, top in RAW_MAX.items():
        got = t[sec]
        if sorted(map(int, got)) != list(range(top + 1)):
            bad.append(f"{sec}: raw scores {sorted(map(int, got))[:3]}... not exactly 0 to {top}")
            continue
        prev = (0, 0)
        for raw in range(top + 1):
            lo, hi = got[str(raw)]
            if not (200 <= lo <= hi <= 800 and lo % 10 == 0 and hi % 10 == 0):
                bad.append(f"{sec} raw {raw}: {lo}-{hi} is not a range on the 200-800 scale")
            if lo + hi < sum(prev):
                bad.append(f"{sec} raw {raw}: {lo}-{hi} has a lower middle than raw {raw - 1}'s {prev[0]}-{prev[1]}")
            prev = (lo, hi)
        if got["0"][0] != 200 or got[str(top)][1] != 800:
            bad.append(f"{sec}: the scale does not run from 200 to 800")
    return bad


def dips(t: dict) -> list[str]:
    """Places where one end of a range steps down while the middle does not: printed that way by College Board
    (test 6, R&W raw 41: 530-590 after raw 40's 540-580), kept as printed and listed in scoring.json."""
    out = []
    for sec, top in RAW_MAX.items():
        for raw in range(1, top + 1):
            (a, b), (c, d) = t[sec][str(raw - 1)], t[sec][str(raw)]
            if c < a or d < b:
                out.append(f"{sec} raw {raw}: {c}-{d} after raw {raw - 1}'s {a}-{b}")
    return out


def build() -> dict:
    out = {"source": "College Board, Scoring Your Paper SAT Practice Test #n (digital SAT, paper version)",
           "downloaded": "2026-12-07", "raw_max": RAW_MAX, "tests": {}}
    for n in TESTS:
        pdf = DIR / f"scoring-sat-practice-test-{n}-digital.pdf"
        t = table(pdf)
        bad = problems(t)
        if bad:
            raise SystemExit(f"{pdf}: " + "; ".join(bad))
        out["tests"][str(n)] = {"url": URL.format(n=n), "file": pdf.name, "printed_dips": dips(t), **t}
    return out


def curves(got: dict) -> dict:
    out = {"source": got["source"], "tests": sorted(got["tests"], key=int), "downloaded": got["downloaded"],
           "made_by": "tools/bluebook_scoring.py", "curves": {}}
    for sec, top in RAW_MAX.items():
        pts = []
        for raw in range(top + 1):
            mids = [sum(t[sec][str(raw)]) / 2 for t in got["tests"].values()]
            pts.append([round(raw / top, 6), 800.0 if raw == top else round(sum(mids) / len(mids), 2)])
        out["curves"][sec] = pts
    return out


if __name__ == "__main__":
    got = build()
    if "--check" in sys.argv:
        same = OUT.exists() and json.loads(OUT.read_text()) == got and SERVER.exists() \
            and json.loads(SERVER.read_text()) == curves(got)
        print("scoring.json and cb_conversion.json match the PDFs" if same else "they differ from the PDFs")
        sys.exit(0 if same else 1)
    OUT.write_text(json.dumps(got, indent=1) + "\n")
    SERVER.write_text(json.dumps(curves(got)) + "\n")
    print(f"wrote {OUT} and {SERVER}: tests {', '.join(got['tests'])}, R&W raw 0-66 and Math raw 0-54 each")
