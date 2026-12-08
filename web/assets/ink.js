/* ============================================================================
   SAT Freshman -- HandInk: marker ink for the Explain hand (beta)

   Writes text and a LaTeX subset as pen strokes from a single-stroke font
   (ink-font.js, EMS Tech) and animates them stroke by stroke. Loads ink-font.js
   from its own folder when window.HandInkFont is missing.

   HandInk.ready                                Promise, resolves once the font is in
   HandInk.text(str, {size, maxWidth, seed})    -> layout, word-wrapped at maxWidth
   HandInk.math(latex, {size, maxWidth, seed})  -> layout, one line, scaled down to maxWidth
   HandInk.shape(kind, rect, {seed})            -> layout in the rect's own coordinates
                                                   kind: underline circle box cross tick arrow
   HandInk.highlight(rects, {seed})             -> layout, one fat stroke per rect
   HandInk.draw(parent, layout, opts)           -> Promise, its .el is the <g> drawn into
     opts {x, y, color, width, speed, lift, onPen(x, y, down), instant, signal}

   layout {w, h, strokes, gaps, lines, size, seed, baseline}
     strokes   polylines [[x, y], ...] in writing order, origin top-left
     gaps      per stroke, the pause before it: 0 same glyph, 1 next glyph, 2 next word, 3 next line
     lines     [{x, y, w, h, baseline}] per written line
     size      the size it was made at; draw takes the default width (size/8) and speed (25*size px/s) from it
     shape and highlight layouts are in absolute coordinates (draw them at x=0, y=0); w, h and x, y
     are their ink bounds. A highlight layout carries width, the stroke width it was made for.
   size: the x-height is 0.58 * size px, capitals and digits about 0.88 * size.
   Never throws on input: unknown symbols leave a gap, unknown \commands are written as their name.
   ========================================================================== */
(() => {
  'use strict';
  const NS = 'http://www.w3.org/2000/svg';
  const HERE = (document.currentScript && document.currentScript.src) || (document.querySelector('script[src$="ink.js"]') || {}).src || location.href;
  const XH = 0.58;        // x-height as a share of size
  const LH = 1.75;        // line pitch as a share of size
  const DEG = Math.PI / 180;

  const ready = window.HandInkFont ? Promise.resolve() : new Promise((res, rej) => {
    const s = document.createElement('script');
    s.src = new URL('ink-font.js', HERE).href;
    s.onload = () => res();
    s.onerror = () => rej(new Error('HandInk: ink-font.js did not load'));
    document.head.appendChild(s);
  });
  ready.catch(() => {});

  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  const num = (v, d) => (Number.isFinite(+v) && +v > 0 ? +v : d);
  const r2 = v => Math.round(v * 100) / 100;

  // ---- font ------------------------------------------------------------------
  const ALIAS = { '’': "'", '‘': "'", '′': "'", '“': '"', '”': '"', '\u2013': '-', '\u2014': '-',
    '⋅': '·', '∕': '/', '∣': '|', '‖': '∥', '∶': ':', '∗': '*', '‐': '-', '‑': '-' };
  const SUP = { '¹': '1', '²': '2', '³': '3', '⁰': '0', '⁴': '4', '⁵': '5', '⁶': '6',
    '⁷': '7', '⁸': '8', '⁹': '9', '⁺': '+', '⁻': '−', 'ⁿ': 'n' };
  const cache = new Map();
  function glyph(ch) {
    if (cache.has(ch)) return cache.get(ch);
    const G = window.HandInkFont && window.HandInkFont.glyphs;
    if (!G) return null;
    let raw = G[ch] || G[ALIAS[ch]];
    if (!raw) {
      const b = ch.normalize('NFKD')[0];     // accented letters fall back to their base letter
      if (b && b !== ch) raw = G[b];
    }
    const g = raw ? {
      adv: raw[0],
      strokes: raw[1] ? raw[1].split(';').map(s => {
        const v = s.split(' ').map(Number), p = [];
        for (let i = 0; i + 1 < v.length; i += 2) p.push([v[i], v[i + 1]]);
        return p;
      }) : [],
    } : null;
    cache.set(ch, g);
    return g;
  }

  // ---- seeded randomness ---------------------------------------------------------
  function rng(seed, key) {
    const s = String(seed == null ? 0 : seed) + '|' + key;
    let h = 2166136261;
    for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619);
    let a = h >>> 0;
    const r = () => {
      a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
    r.n = amp => (r() * 2 - 1) * amp;
    return r;
  }

  // The writer's state along a line: slant and baseline drift slowly, never jump.
  function newHand(seed, key, size) {
    const r = rng(seed, key);
    const slant = r.n(0.04);
    return { r, size, slant0: slant, slant, drift: 0 };
  }

  // Catmull-Rom through the points, kept sharp at real corners so a 'v' stays a 'v'.
  function smooth(p, step) {
    const n = p.length;
    if (n < 3) return p;
    const corner = i => {
      if (i <= 0 || i >= n - 1) return true;
      const ax = p[i][0] - p[i - 1][0], ay = p[i][1] - p[i - 1][1], bx = p[i + 1][0] - p[i][0], by = p[i + 1][1] - p[i][1];
      const la = Math.hypot(ax, ay), lb = Math.hypot(bx, by);
      return !la || !lb || (ax * bx + ay * by) / (la * lb) < 0.5;
    };
    const dir = (a, b, len) => {
      const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1;
      return [dx / l * len, dy / l * len];
    };
    const out = [p[0]];
    for (let i = 0; i < n - 1; i++) {
      const a = p[i], b = p[i + 1], len = Math.hypot(b[0] - a[0], b[1] - a[1]);
      const k = Math.min(8, Math.ceil(len / step));
      if (k < 2) { out.push(b); continue; }
      const ta = corner(i) ? [b[0] - a[0], b[1] - a[1]] : dir(p[i - 1], b, len);
      const tb = corner(i + 1) ? [b[0] - a[0], b[1] - a[1]] : dir(a, p[i + 2], len);
      for (let j = 1; j <= k; j++) {
        const t = j / k, t2 = t * t, t3 = t2 * t;
        const h00 = 2 * t3 - 3 * t2 + 1, h10 = t3 - 2 * t2 + t, h01 = -2 * t3 + 3 * t2, h11 = t3 - t2;
        out.push([h00 * a[0] + h10 * ta[0] + h01 * b[0] + h11 * tb[0], h00 * a[1] + h10 * ta[1] + h01 * b[1] + h11 * tb[1]]);
      }
    }
    return out;
  }

  // One glyph written at (x, baseline y), fs px: strokes go into out, returns the advance.
  function put(out, ch, x, y, fs, hand) {
    if (SUP[ch]) return put(out, SUP[ch], x, y - 0.42 * fs, fs * 0.62, hand) + 0.04 * fs;
    const g = glyph(ch);
    if (!g) return ch === ' ' ? 0.36 * fs : 0.3 * fs;
    const r = hand.r;
    const k = fs * XH / 450 * (1 + r.n(0.03));
    const rot = r.n(2) * DEG, cos = Math.cos(rot), sin = Math.sin(rot);
    hand.slant = clamp(hand.slant * 0.85 + hand.slant0 * 0.15 + r.n(0.02), -0.09, 0.09);
    hand.drift = clamp(hand.drift * 0.8 + r.n(0.02), -0.03, 0.03);
    const dy = (hand.drift + r.n(0.012)) * hand.size, sh = hand.slant, cx = g.adv / 2, cy = 300;
    g.strokes.forEach((st, i) => {
      // each stroke lands a little off and a little bigger or smaller, each point wanders a little
      const ox = r.n(10), oy = r.n(10), ks = 1 + r.n(0.04), [u0, v0] = st[0];
      const pts = st.map(([u, v]) => {
        u = u0 + (u - u0) * ks + ox + r.n(13) + sh * v;
        v = v0 + (v - v0) * ks + oy + r.n(13);
        const du = u - cx, dv = v - cy;
        return [x + (cx + du * cos - dv * sin) * k, y + dy - (cy + du * sin + dv * cos) * k];
      });
      out.strokes.push(smooth(pts, Math.max(1.5, fs * 0.06)));
      out.gaps.push(i ? 0 : 1);
    });
    return g.adv * k * (1 + r.n(0.05)) + 0.03 * fs;
  }

  // ---- layouts -----------------------------------------------------------------
  const empty = (size, seed) => ({ w: 0, h: 0, strokes: [], gaps: [], lines: [], size, seed, baseline: 0 });

  function bounds(strokes, a = 0, b = strokes.length) {
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    for (let i = a; i < b; i++) for (const [x, y] of strokes[i]) {
      if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y;
    }
    return x0 === Infinity ? null : { x0, y0, x1, y1 };
  }

  // Translate so the ink starts half a stroke in from (0, 0); groups: [[from, to, baseline]] per line.
  function finish(o, size, seed, groups) {
    const B = bounds(o.strokes);
    if (!B) return empty(size, seed);
    const pad = size / 16 + 1, dx = pad - B.x0, dy = pad - B.y0;
    const strokes = o.strokes.map(st => st.map(([x, y]) => [r2(x + dx), r2(y + dy)]));
    const lines = (groups || [[0, strokes.length, 0]]).filter(([a, b]) => b > a).map(([a, b, base]) => {
      const L = bounds(strokes, a, b);
      return { x: r2(L.x0), y: r2(L.y0), w: r2(L.x1 - L.x0), h: r2(L.y1 - L.y0), baseline: r2(base + dy) };
    });
    const gaps = o.gaps.slice(0, strokes.length);
    gaps[0] = 0;
    return { w: r2(B.x1 - B.x0 + 2 * pad), h: r2(B.y1 - B.y0 + 2 * pad), strokes, gaps, lines, size, seed,
      baseline: lines.length ? lines[0].baseline : 0 };
  }

  function scaled(L, k) {
    const s = v => r2(v * k);
    return Object.assign({}, L, {
      w: s(L.w), h: s(L.h), size: L.size * k, baseline: s(L.baseline),
      strokes: L.strokes.map(st => st.map(([x, y]) => [s(x), s(y)])),
      lines: L.lines.map(l => ({ x: s(l.x), y: s(l.y), w: s(l.w), h: s(l.h), baseline: s(l.baseline) })),
    });
  }

  function word(str, fs, hand) {
    const b = { strokes: [], gaps: [] };
    let x = 0;
    for (const ch of str) x += put(b, ch, x, 0, fs, hand);
    b.w = x;
    return b;
  }

  function text(str, o) {
    o = o || {};
    const size = num(o.size, 20), seed = o.seed == null ? 0 : o.seed;
    try {
      str = String(str == null ? '' : str);
      const maxW = num(o.maxWidth, Infinity), hand = newHand(seed, 'text|' + str, size);
      const lines = [];
      for (const para of str.split('\n')) {
        let line = { items: [], w: 0 };
        lines.push(line);
        for (const wd of para.split(/\s+/).filter(Boolean)) {
          const b = word(wd, size, hand), sp = size * (0.38 + hand.r.n(0.06));
          if (line.items.length && line.w + sp + b.w > maxW) { line = { items: [], w: 0 }; lines.push(line); }
          const x = line.items.length ? line.w + sp : 0;
          line.items.push({ b, x });
          line.w = x + b.w;
        }
      }
      const out = { strokes: [], gaps: [] }, groups = [];
      lines.forEach((ln, li) => {
        const base = li * size * LH, slope = hand.r.n(0.008), from = out.strokes.length;
        ln.items.forEach((it, wi) => it.b.strokes.forEach((st, k) => {
          out.strokes.push(st.map(([x, y]) => [x + it.x, y + base + slope * (x + it.x)]));
          out.gaps.push(k ? it.b.gaps[k] : wi ? 2 : 3);
        }));
        groups.push([from, out.strokes.length, base]);
      });
      return finish(out, size, seed, groups);
    } catch (e) {
      return empty(size, seed);
    }
  }

  // ---- math: parse a LaTeX subset into nodes ---------------------------------------
  const SYM = { pi: 'π', theta: 'θ', alpha: 'α', beta: 'β', Delta: 'Δ', triangle: '△',
    angle: '∠', measuredangle: '∠', times: '×', cdot: '·', div: '÷', pm: '±',
    le: '≤', leq: '≤', ge: '≥', geq: '≥', ne: '≠', neq: '≠', approx: '≈',
    sim: '∼', cong: '≅', parallel: '∥', perp: '⊥', infty: '∞', circ: '∘', degree: '°',
    to: '→', rightarrow: '→', Rightarrow: '⇒', implies: '⇒', lt: '<', gt: '>', mid: '|', vert: '|',
    lvert: '|', rvert: '|', '|': '∥', Vert: '∥', ldots: '…', dots: '…', cdots: '⋯', colon: ':',
    lbrace: '{', rbrace: '}', '{': '{', '}': '}', '%': '%', '$': '$', '#': '#', '&': '&', '_': '_', prime: "'",
    ell: 'l', langle: '<', rangle: '>', lbrack: '[', rbrack: ']', minus: '−', ast: '*', star: '*' };
  const SPACE = { ',': 0.17, thinspace: 0.17, ':': 0.22, '>': 0.22, medspace: 0.22, ';': 0.28, thickspace: 0.28,
    ' ': 0.3, quad: 1, qquad: 2, enspace: 0.5, '!': -0.17, negthinspace: -0.17, '\\': 0.6, newline: 0.6 };
  const FN = /^(sin|cos|tan|sec|csc|cot|arcsin|arccos|arctan|sinh|cosh|tanh|log|ln|exp|lim|max|min|det|gcd|lcm|mod|deg)$/;
  const TEXT = /^(text|textrm|textit|textbf|textsf|texttt|textnormal|mbox|hbox|operatorname)$/;
  const GROUP = /^(mathrm|mathbf|mathit|mathsf|mathtt|mathbb|mathcal|mathnormal|boldsymbol|bm|vec|hat|widehat|tilde|widetilde|dot|ddot|underline|mathring|boxed|fbox)$/;
  const SKIP = /^(displaystyle|textstyle|scriptstyle|limits|nolimits|big|Big|bigg|Bigg|bigl|bigr|Bigl|Bigr|biggl|biggr|Biggl|Biggr|middle|not|mathstrut|strut|nonumber|notag|bf|rm|it|left|right)$/;
  const REL = '=<>≤≥≠≈∼≅→⇒∥⊥:', BIN = '+−±×÷·';
  const sym = c => ({ t: 'g', c, op: REL.includes(c) ? 'rel' : BIN.includes(c) ? 'bin' : c === ',' || c === ';' ? 'punct' : '' });

  function parse(src) {
    let i = 0;
    const n = src.length;
    const ws = () => { while (i < n && /\s/.test(src[i])) i++; };
    const name = () => {
      let j = i;
      while (j < n && /[a-zA-Z]/.test(src[j])) j++;
      if (j === i) return src[i++] || '';
      const s = src.slice(i, j);
      i = j;
      return s;
    };
    const raw = () => {                                   // \text{...}: the words as written
      ws();
      if (src[i] !== '{') return i < n ? src[i++] : '';
      let d = 1, j = ++i;
      for (; j < n && d; j++) {
        if (src[j] === '\\') { j++; continue; }
        if (src[j] === '{') d++; else if (src[j] === '}') d--;
      }
      const s = src.slice(i, d ? j : j - 1);
      i = j;
      return s.replace(/\\([%$&#_{}])/g, '$1').replace(/\\[,;:! ]|~/g, ' ').replace(/\\([a-zA-Z]+)/g, (m, c) => SYM[c] || c);
    };
    const arg = () => {
      ws();
      if (i >= n) return [];
      if (src[i] === '{') { i++; return list('}'); }
      const out = [];
      atom(out);
      return out;
    };
    const delim = () => {
      ws();
      if (i >= n) return '.';
      if (src[i] === '\\') { i++; return SYM[name()] || '.'; }
      return src[i++];
    };
    function script(out, c, a) {
      const k = c === '^' ? 'sup' : 'sub', last = out[out.length - 1];
      if (last && last.t === 'sup' && !last[k]) { last[k] = a; return; }
      out.push({ t: 'sup', base: last && last.t !== 'sp' ? out.pop() : null, [k]: a });
    }
    function command(out, c) {
      if (/^[dtc]?frac$/.test(c)) { const a = arg(); out.push({ t: 'frac', n: a, d: arg() }); return; }
      if (c === 'sqrt') {
        ws();
        let idx = null;
        if (src[i] === '[') { i++; idx = list(']'); }
        out.push({ t: 'sqrt', b: arg(), idx });
        return;
      }
      if (c === 'overline' || c === 'bar' || c === 'overrightarrow' || c === 'overleftrightarrow') { out.push({ t: 'over', b: arg() }); return; }
      if (c === 'left') { const l = delim(), b = list('right'); out.push({ t: 'fence', l, r: delim(), b }); return; }
      if (TEXT.test(c)) { out.push({ t: 'text', s: raw(), op: c === 'operatorname' ? 'fn' : '' }); return; }
      if (GROUP.test(c)) { out.push({ t: 'row', list: arg() }); return; }
      if (c === 'phantom' || c === 'label' || c === 'tag') { arg(); return; }
      if (c in SPACE) { out.push({ t: 'sp', w: SPACE[c] }); return; }
      if (SYM[c]) { const s = sym(SYM[c]); if (c === 'mid') s.op = 'rel'; out.push(s); return; }
      if (SKIP.test(c)) return;
      if (c) out.push({ t: 'text', s: c, op: FN.test(c) ? 'fn' : '' });
    }
    function atom(out) {
      const c = src[i];
      if (c === '{') { i++; out.push({ t: 'row', list: list('}') }); return; }
      if (c === '\\') { i++; command(out, name()); return; }
      i++;
      if (c === '√') {                                // a raw root sign takes the group or number after it
        ws();
        if (src[i] === '{') { out.push({ t: 'sqrt', b: arg() }); return; }
        const m = /^(\d+(\.\d+)?|[a-zA-Z])/.exec(src.slice(i));
        if (m) { i += m[0].length; out.push({ t: 'sqrt', b: [...m[0]].map(sym) }); return; }
        out.push(sym(c));
        return;
      }
      if (c === '~') { out.push({ t: 'sp', w: 0.3 }); return; }
      if (c === '&' || c === '$') return;
      if (c === '-') { out.push(sym('−')); return; }
      if (c === '*') { out.push(sym('·')); return; }
      out.push(sym(c));
    }
    function list(stop) {
      const out = [], opens = [];
      while (i < n) {
        ws();
        if (i >= n) break;
        const c = src[i];
        if (c === '}') { i++; if (stop === '}') return out; continue; }
        if (stop === ']' && c === ']') { i++; return out; }
        if (stop === 'right' && src.startsWith('\\right', i) && !/[a-zA-Z]/.test(src[i + 6] || '')) { i += 6; return out; }
        if (c === '^' || c === '_') { i++; script(out, c, arg()); continue; }
        const before = out.length;
        atom(out);
        const last = out[out.length - 1];
        if (out.length !== before + 1 || last.t !== 'g') continue;
        // pair plain ( ) and [ ] so tall content gets tall brackets
        if (last.c === '(' || last.c === '[') opens.push(out.length - 1);
        else if ((last.c === ')' || last.c === ']') && opens.length) {
          const k = opens[opens.length - 1];
          if (out[k].c !== (last.c === ')' ? '(' : '[')) continue;
          opens.pop();
          const body = out.splice(k);
          out.push({ t: 'fence', l: body.shift().c, r: body.pop().c, b: body });
        }
      }
      return out;
    }
    return list(null);
  }

  // ---- math: boxes {w, a, d, strokes, gaps}, baseline at y = 0, y down ---------------------
  const box = () => ({ w: 0, a: 0, d: 0, strokes: [], gaps: [] });
  function add(dst, src, dx, dy) {
    src.strokes.forEach((st, i) => {
      dst.strokes.push(st.map(([x, y]) => [x + dx, y + dy]));
      dst.gaps.push(src.gaps[i]);
    });
  }
  function ink(b) {
    let a = 0, d = 0;
    for (const st of b.strokes) for (const [, y] of st) { if (-y > a) a = -y; if (y > d) d = y; }
    b.a = a;
    b.d = d;
    return b;
  }
  const xr = b => { const B = bounds(b.strokes); return B ? [B.x0, B.x1] : [0, 0]; };
  function line(b, pts, hand, fs) {
    b.strokes.push(smooth(pts.map(([x, y]) => [x + hand.r.n(0.012 * fs), y + hand.r.n(0.012 * fs)]), Math.max(1.5, fs * 0.06)));
    b.gaps.push(1);
  }

  function glyphBox(c, fs, hand) {
    const b = box();
    b.w = put(b, c, 0, 0, fs, hand);
    return ink(b);
  }

  function textBox(s, fs, hand) {
    const b = box();
    let x = 0, inWord = false;
    for (const ch of s) {
      if (/\s/.test(ch)) { x += 0.38 * fs; inWord = false; continue; }
      const k = b.strokes.length;
      x += put(b, ch, x, 0, fs, hand);
      if (!inWord && b.gaps.length > k) b.gaps[k] = 2;
      inWord = true;
    }
    b.w = x;
    return ink(b);
  }

  function row(list, fs, hand, script) {
    const b = box();
    let x = 0, prev = null;
    const m = script ? 0.4 : 1;
    list.forEach((nd, i) => {
      if (nd.t === 'sp') { x += nd.w * fs; prev = nd; return; }
      let op = nd.op || '';
      if (op === 'bin' && (!prev || prev.t === 'sp' || (prev.op && prev.op !== 'fn') || (prev.t === 'g' && '(['.includes(prev.c)))) op = '';
      const space = (op === 'rel' ? 0.3 : op === 'bin' ? 0.24 : op === 'fn' ? 0.2 : 0) * fs * m;
      const c = node(nd, fs, hand, script);
      if ((space && i) || (prev && prev.op && prev.op !== 'punct') || (prev && prev.t === 'sp')) c.gaps[0] = Math.max(c.gaps[0] || 0, 2);
      if (i) x += space;
      add(b, c, x, 0);
      x += c.w;
      if (i < list.length - 1) x += op === 'punct' ? 0.18 * fs * m : space;
      prev = nd;
    });
    b.w = Math.max(0, x);
    return ink(b);
  }

  function node(nd, fs, hand, script) {
    switch (nd.t) {
      case 'g': return glyphBox(nd.c, fs, hand);
      case 'text': return textBox(nd.s, fs, hand);
      case 'row': return row(nd.list, fs, hand, script);
      case 'frac': return frac(nd, fs, hand, script);
      case 'sqrt': return root(nd, fs, hand, script);
      case 'sup': return scripts(nd, fs, hand, script);
      case 'fence': return fence(nd, fs, hand, script);
      case 'over': return over(nd, fs, hand, script);
      default: return box();
    }
  }

  // Numerator, then the bar, then the denominator, centred on their ink.
  function frac(nd, fs, hand, script) {
    const f = Math.max(fs * 0.84, hand.size * 0.45);
    const N = row(nd.n, f, hand, script), D = row(nd.d, f, hand, script);
    const [n0, n1] = xr(N), [d0, d1] = xr(D);
    const W = Math.max(n1 - n0, d1 - d0, 0.4 * fs) + 0.3 * fs, pad = 0.1 * fs, axis = 0.3 * fs, gap = 0.2 * fs;
    const b = box(), mid = pad + W / 2;
    add(b, N, mid - (n0 + n1) / 2, -axis - gap - N.d);
    const r = hand.r, ya = -axis + r.n(0.02 * fs);
    line(b, [[pad, ya], [mid, ya + r.n(0.02 * fs) + 0.01 * fs], [pad + W, -axis + r.n(0.03 * fs)]], hand, fs);
    const k = b.strokes.length;
    add(b, D, mid - (d0 + d1) / 2, -axis + gap + D.a);
    if (b.gaps.length > k) b.gaps[k] = Math.max(b.gaps[k], 1);
    b.w = W + 2 * pad;
    return ink(b);
  }

  // Index, then the radical (tick, down, long up stroke, bar over the content), then the content.
  function root(nd, fs, hand, script) {
    const C = row(nd.b, fs, hand, script);
    const [c0, c1] = C.strokes.length ? xr(C) : [0, 0.4 * fs];
    const top = -(Math.max(C.a, 0.5 * fs) + 0.16 * fs), bot = Math.max(C.d, 0) + 0.06 * fs, hh = bot - top;
    const t = Math.min(hh, 1.2 * fs), r = hand.r;
    const p0 = [0.1 * fs, bot - 0.45 * t], p1 = [0.22 * fs, bot - 0.5 * t], p2 = [0.4 * fs, bot], p3 = [0.42 * fs + 0.2 * hh, top];
    const cx = p3[0] + 0.1 * fs - c0;
    const p4 = [cx + c1 + 0.08 * fs, top + r.n(0.02 * fs)];
    const b = box();
    let shift = 0;
    if (nd.idx && nd.idx.length) {
      const I = row(nd.idx, Math.max(fs * 0.5, hand.size * 0.4), hand, true), [i0, i1] = xr(I);
      const ix = p2[0] - 0.04 * fs - i1;
      shift = Math.max(0, -ix - i0 + 0.04 * fs);
      add(b, I, ix + shift, p1[1] - 0.08 * fs - I.d);
    }
    line(b, [p0, p1, p2, p3, p4].map(([x, y]) => [x + shift, y]), hand, fs);
    add(b, C, cx + shift, 0);
    b.w = p4[0] + shift + 0.1 * fs;
    return ink(b);
  }

  function scripts(nd, fs, hand, script) {
    const B = nd.base ? node(nd.base, fs, hand, script) : box();
    const sf = Math.max(fs * 0.62, hand.size * 0.42), b = box();
    add(b, B, 0, 0);
    let w = B.w;
    const x = B.w + 0.02 * fs;
    if (nd.sup) {
      const S = row(nd.sup, sf, hand, true);
      add(b, S, x, -Math.max(0.38 * fs, 0.62 * B.a));
      w = Math.max(w, x + S.w);
    }
    if (nd.sub) {
      const S = row(nd.sub, sf, hand, true);
      add(b, S, x - 0.02 * fs, Math.max(0.22 * fs, 0.5 * B.d + 0.12 * fs));
      w = Math.max(w, x + S.w);
    }
    b.w = w + 0.05 * fs;
    return ink(b);
  }

  // Delimiters around tall content are their glyphs stretched to its height.
  function fence(nd, fs, hand, script) {
    const C = row(nd.b, fs, hand, script);
    const tall = C.a > 1.0 * fs || C.d > 0.4 * fs;
    const b = box();
    let x = 0;
    const delim = c => {
      if (!c || c === '.') return;
      const g = glyphBox(c, fs, hand);
      if (tall && g.strokes.length) {
        const top = -(C.a + 0.08 * fs), bot = C.d + 0.08 * fs, k = (bot - top) / Math.max(1, g.a + g.d);
        const [g0, g1] = xr(g), cxm = (g0 + g1) / 2, kx = Math.min(1.5, 1 + 0.12 * (k - 1));
        g.strokes = g.strokes.map(st => st.map(([px, py]) => [cxm + (px - cxm) * kx, top + (py + g.a) * k]));
        g.w *= kx;
      }
      add(b, g, x, 0);
      x += g.w;
    };
    delim(nd.l);
    add(b, C, x, 0);
    x += C.w;
    delim(nd.r);
    b.w = x;
    return ink(b);
  }

  function over(nd, fs, hand, script) {
    const C = row(nd.b, fs, hand, script), [c0, c1] = C.strokes.length ? xr(C) : [0, 0.4 * fs];
    const b = box(), y = -(Math.max(C.a, 0.5 * fs) + 0.12 * fs);
    add(b, C, 0, 0);
    line(b, [[c0 - 0.04 * fs, y], [c1 + 0.04 * fs, y + hand.r.n(0.02 * fs)]], hand, fs);
    b.w = C.w;
    return ink(b);
  }

  function math(src, o) {
    o = o || {};
    const size = num(o.size, 20), seed = o.seed == null ? 0 : o.seed;
    try {
      src = String(src == null ? '' : src);
      const hand = newHand(seed, 'math|' + src, size);
      const b = row(parse(src), size, hand, false);
      let L = finish(b, size, seed, [[0, b.strokes.length, 0]]);
      const mw = num(o.maxWidth, 0);
      if (mw && L.w > mw) L = scaled(L, mw / L.w);
      return L;
    } catch (e) {
      return text(String(src).replace(/\\([a-zA-Z]+)/g, '$1').replace(/[{}\\^_]/g, ''), o);
    }
  }

  // ---- annotations -------------------------------------------------------------------
  const rectOf = R => {
    R = R || {};
    return { x: +R.x || +R.left || 0, y: +R.y || +R.top || 0, w: Math.max(0, +R.w || +R.width || 0), h: Math.max(0, +R.h || +R.height || 0) };
  };
  // A straight line with a slight bow, as a hand draws one.
  function bowed(a, b, bow) {
    const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1;
    return [a, [(a[0] + b[0]) / 2 - dy / l * bow, (a[1] + b[1]) / 2 + dx / l * bow], b];
  }
  function absolute(strokes, size, seed, extra) {
    strokes = strokes.map(st => smooth(st, 3).map(([x, y]) => [r2(x), r2(y)]));
    const B = bounds(strokes) || { x0: 0, y0: 0, x1: 0, y1: 0 };
    return Object.assign({ x: r2(B.x0), y: r2(B.y0), w: r2(B.x1 - B.x0), h: r2(B.y1 - B.y0), strokes,
      gaps: strokes.map((s, i) => (i ? 1 : 0)), lines: [], size, seed, baseline: 0 }, extra);
  }

  function shape(kind, rect, o) {
    o = o || {};
    const R = rectOf(rect), seed = o.seed == null ? 0 : o.seed;
    const size = clamp(R.h || 20, 14, 32);
    try {
      const r = rng(seed, ['shape', kind, R.x, R.y, R.w, R.h].join('|')), j = a => r.n(a), S = [];
      const cy = R.y + R.h / 2;
      if (kind === 'underline') {
        const y0 = R.y + R.h + Math.max(2, R.h * 0.12), xa = R.x - R.w * 0.02 + j(3), xb = R.x + R.w * 1.02 + j(3);
        const n = Math.max(3, Math.round((xb - xa) / 16)), tilt = j(0.012), amp = clamp(R.h * 0.05, 0.6, 2), ph = r() * 6, fq = 2 * Math.PI / (90 + r() * 90);
        const pts = [];
        for (let k = 0; k <= n; k++) { const x = xa + (xb - xa) * k / n; pts.push([x, y0 + tilt * (x - xa) + amp * Math.sin(ph + x * fq)]); }
        S.push(pts);
      } else if (kind === 'circle') {
        const cx = R.x + R.w / 2, rx = R.w / 2 + Math.max(9, R.h * 0.45), ry = R.h / 2 + Math.max(5, R.h * 0.28);
        const tilt = j(3) * DEG, a0 = (205 + j(15)) * DEG, sweep = (395 + r() * 25) * DEG, ph = r() * 6, pts = [];
        for (let k = 0; k <= 60; k++) {
          const u = k / 60, a = a0 - sweep * u;                 // counterclockwise on screen, from the upper left
          const m = 0.96 + 0.025 * Math.sin(ph + 2 * a) + 0.09 * u;  // widening a little so the end passes outside the start
          const ex = Math.cos(a) * rx * m, ey = Math.sin(a) * ry * m;
          pts.push([cx + ex * Math.cos(tilt) - ey * Math.sin(tilt), cy + ex * Math.sin(tilt) + ey * Math.cos(tilt)]);
        }
        S.push(pts);
      } else if (kind === 'box') {
        const p = Math.max(4, R.h * 0.22), x0 = R.x - p, x1 = R.x + R.w + p, y0 = R.y - p, y1 = R.y + R.h + p, ov = () => 2 + r() * 4;
        S.push(bowed([x0 - ov(), y0 + j(1.5)], [x1 + ov(), y0 + j(1.5)], j(1.5)));
        S.push(bowed([x1 + j(1.5), y0 - ov()], [x1 + j(1.5), y1 + ov()], j(1.5)));
        S.push(bowed([x0 + j(1.5), y0 - ov()], [x0 + j(1.5), y1 + ov()], j(1.5)));
        S.push(bowed([x0 - ov(), y1 + j(1.5)], [x1 + ov(), y1 + j(1.5)], j(1.5)));
      } else if (kind === 'cross') {
        if (R.w > 2.5 * R.h) {
          S.push(bowed([R.x - 4 + j(2), R.y + R.h * 0.8 + j(2)], [R.x + R.w + 4 + j(2), R.y + R.h * 0.2 + j(2)], j(2)));
        } else {
          const p = Math.max(2, R.h * 0.1);
          S.push(bowed([R.x - p + j(1.5), R.y - p + j(1.5)], [R.x + R.w + p + j(1.5), R.y + R.h + p + j(1.5)], j(1.5)));
          S.push(bowed([R.x + R.w + p + j(1.5), R.y - p + j(1.5)], [R.x - p + j(1.5), R.y + R.h + p + j(1.5)], j(1.5)));
        }
      } else if (kind === 'tick') {
        const t = clamp(R.h * 0.9, 14, 40), x = R.x + R.w + t * 0.35, y = cy;
        const a = [x + j(1), y - 0.05 * t + j(1)], b = [x + 0.32 * t + j(1), y + 0.38 * t + j(1)], c = [x + 0.95 * t + j(2), y - 0.62 * t + j(2)];
        S.push([a, b].concat(bowed(b, c, 0.04 * t + j(0.03 * t)).slice(1)));
      } else if (kind === 'arrow') {
        const len = clamp(R.h * 2, 30, 64), x0 = R.x - 6, tip = [x0 - len, cy + j(1.5)];
        S.push(bowed([x0, cy + j(1.5)], tip, j(1.2)));
        const hx = len * 0.28, hy = len * 0.2;
        S.push([[tip[0] + hx + j(1.5), tip[1] - hy + j(1.5)], [tip[0] - 1, tip[1]], [tip[0] + hx + j(1.5), tip[1] + hy + j(1.5)]]);
      }
      return absolute(S, size, seed);
    } catch (e) {
      return absolute([], size, seed);
    }
  }

  // One highlighter pass per rect along its middle, ends a little uneven; draw with a wide translucent stroke.
  function highlight(rects, o) {
    o = o || {};
    const seed = o.seed == null ? 0 : o.seed;
    try {
      const list = (Array.isArray(rects) ? rects : [rects]).map(rectOf).filter(R => R.w > 0 && R.h > 0);
      if (!list.length) return absolute([], 20, seed, { width: 16 });
      const r = rng(seed, 'hl|' + list.map(R => [R.x, R.y, R.w, R.h].join(',')).join(';'));
      const h = list.reduce((s, R) => s + R.h, 0) / list.length, S = [];
      for (const R of list) {
        const e = R.h * 0.3, y = R.y + R.h / 2;
        let xa = R.x + e - r() * R.h * 0.18, xb = R.x + R.w - e + r() * R.h * 0.18;
        if (xb < xa) xa = xb = R.x + R.w / 2;
        const ya = y + r.n(R.h * 0.06), yb = y + r.n(R.h * 0.06), n = Math.max(2, Math.round((xb - xa) / 40)), pts = [];
        for (let k = 0; k <= n; k++) { const u = k / n; pts.push([xa + (xb - xa) * u, ya + (yb - ya) * u + (k && k < n ? r.n(R.h * 0.03) : 0)]); }
        S.push(pts);
      }
      return absolute(S, h, seed, { width: r2(h * 0.85) });
    } catch (e) {
      return absolute([], 20, seed, { width: 16 });
    }
  }

  // ---- drawing ---------------------------------------------------------------------
  // Per-point times along a stroke: quicker on long straight runs, slower in tight turns and at both ends.
  function timing(st, V, size) {
    const n = st.length, cum = [0], times = [0];
    for (let k = 1; k < n; k++) cum.push(cum[k - 1] + Math.hypot(st[k][0] - st[k - 1][0], st[k][1] - st[k - 1][1]));
    const total = cum[n - 1];
    const turn = j => {
      if (j <= 0 || j >= n - 1) return 0;
      const a = Math.atan2(st[j][1] - st[j - 1][1], st[j][0] - st[j - 1][0]), b = Math.atan2(st[j + 1][1] - st[j][1], st[j + 1][0] - st[j][0]);
      let d = Math.abs(b - a);
      return d > Math.PI ? 2 * Math.PI - d : d;
    };
    for (let k = 1; k < n; k++) {
      const l = cum[k] - cum[k - 1];
      const kap = (turn(k - 1) + turn(k)) / 2 / Math.max(l, 0.5) * size;
      const f = 0.65 + 0.6 / (1 + 0.4 * kap);
      const e = Math.min(1, 0.5 + 0.5 * Math.min(cum[k], total - cum[k - 1]) / (0.25 * size));
      times.push(times[k - 1] + l / (V * f * e));
    }
    const minT = 45;                                    // even a dot takes a moment of contact
    if (times[n - 1] < minT) { const k = times[n - 1] ? minT / times[n - 1] : 0; for (let i = 1; i < n; i++) times[i] = k ? times[i] * k : minT * i / (n - 1); }
    return { cum, times };
  }

  function draw(parent, L, o) {
    o = o || {};
    L = L || empty(20, 0);
    let done;
    const p = new Promise(res => (done = res));
    const strokes = (L.strokes || []).filter(st => st && st.length), gaps = L.gaps && L.gaps.length === strokes.length ? L.gaps : null;
    const size = num(L.size, 20), ox = +o.x || 0, oy = +o.y || 0;
    const g = document.createElementNS(NS, 'g');
    g.setAttribute('class', 'hand-ink');
    if (ox || oy) g.setAttribute('transform', `translate(${ox} ${oy})`);
    g.setAttribute('fill', 'none');
    g.setAttribute('stroke', o.color || 'currentColor');
    g.setAttribute('stroke-width', num(o.width, num(L.width, Math.max(1, size / 8))));
    g.setAttribute('stroke-linecap', 'round');
    g.setAttribute('stroke-linejoin', 'round');
    p.el = g;
    if (parent && parent.appendChild) parent.appendChild(g);
    const pen = typeof o.onPen === 'function' ? o.onPen : null;
    const els = [];
    const path = i => {
      const e = document.createElementNS(NS, 'path');
      e.setAttribute('d', 'M' + strokes[i].map(q => q[0] + ' ' + q[1]).join('L'));
      g.appendChild(e);
      return (els[i] = e);
    };
    let finished = false, raf = 0;
    const finish = () => {
      if (finished) return;
      finished = true;
      cancelAnimationFrame(raf);
      strokes.forEach((st, i) => {
        const e = els[i] || path(i);
        e.style.strokeDasharray = '';
        e.style.strokeDashoffset = '';
      });
      const last = strokes[strokes.length - 1], q = last && last[last.length - 1];
      if (pen && q) pen(ox + q[0], oy + q[1], false);
      if (o.signal) o.signal.removeEventListener('abort', finish);
      done();
    };
    if (o.instant || !strokes.length || (o.signal && o.signal.aborted)) { finish(); return p; }
    if (o.signal) o.signal.addEventListener('abort', finish);

    const V = num(o.speed, 25 * size) / 1000, lift = o.lift != null && +o.lift >= 0 ? +o.lift : 40;
    const r = rng(L.seed, 'draw'), plan = [];
    let t = 0, prev = null;
    strokes.forEach((st, i) => {
      if (prev) {
        const gp = clamp(gaps ? gaps[i] : 1, 0, 3), d = Math.hypot(st[0][0] - prev[0], st[0][1] - prev[1]);
        const dur = lift * (0.6 + 0.8 * r()) * (gp ? 1 : 0.6) + [0, 15, 110, 220][gp] + d / (V * 2.4);
        plan.push({ t0: t, t1: t + dur, from: prev, to: st[0] });
        t += dur;
      }
      const tm = timing(st, V, size), T = tm.times[tm.times.length - 1];
      plan.push({ t0: t, t1: t + T, i, st, cum: tm.cum, times: tm.times, len: tm.cum[tm.cum.length - 1], k: 0 });
      t += T;
      prev = st[st.length - 1];
    });
    let start = null, idx = 0;
    const step = now => {
      if (finished) return;
      if (start == null) start = now;
      const el = now - start;
      for (; idx < plan.length && plan[idx].t1 <= el; idx++) {
        const ph = plan[idx];
        if (ph.st) { const e = els[ph.i] || path(ph.i); e.style.strokeDasharray = ''; e.style.strokeDashoffset = ''; }
      }
      if (idx >= plan.length) { finish(); return; }
      const ph = plan[idx];
      if (!ph.st) {
        const u0 = clamp((el - ph.t0) / (ph.t1 - ph.t0), 0, 1), u = u0 * u0 * (3 - 2 * u0);
        const dx = ph.to[0] - ph.from[0], dy = ph.to[1] - ph.from[1], arc = Math.sin(Math.PI * u) * 0.06;
        if (pen) pen(ox + ph.from[0] + dx * u + dy * arc, oy + ph.from[1] + dy * u - dx * arc, false);
      } else {
        let e = els[ph.i];
        if (!e) {
          e = path(ph.i);
          e.style.strokeDasharray = `${ph.len + 1} ${ph.len + 2}`;
        }
        const tt = el - ph.t0, T = ph.times;
        while (ph.k < T.length - 2 && T[ph.k + 1] <= tt) ph.k++;
        const k = ph.k, f = clamp((tt - T[k]) / ((T[k + 1] - T[k]) || 1), 0, 1);
        const s = ph.cum[k] + f * (ph.cum[k + 1] - ph.cum[k]);
        e.style.strokeDashoffset = ph.len + 1 - s;
        if (pen) {
          const a = ph.st[k], b = ph.st[k + 1] || a;
          pen(ox + a[0] + (b[0] - a[0]) * f, oy + a[1] + (b[1] - a[1]) * f, true);
        }
      }
      raf = requestAnimationFrame(step);
    };
    raf = requestAnimationFrame(step);
    return p;
  }

  window.HandInk = { ready, text, math, draw, shape, highlight };
})();
