/* ============================================================================
   SAT Freshman -- card.js: a question as a branded card image (feature-ideas C3,
   meeting 2026-12-07 task 6)

   Drawn in the browser on a canvas and saved as a PNG: no server route, nothing
   new on the server. question.js loads this file on demand from the action row's
   Card button, which shows only once a question is answered or in review, never
   in a timed test (the runner passes no actions in exam mode), never while a
   contest or challenge is open (ctx.live, ctx.challengeOpen) and never with
   answers hidden in review (no "With answer" there).

   The card: the brand band and lockup (card-logo.png, cut from brand/logo-horizontal.png),
   the subject and skill (never the template or type name), the passage, figure, table,
   stem and options, and a footer with the site name. The key is on it only when the
   student ticks "With answer".

   UI.card.open(q, {fb, hidden, skill})  the sheet: preview, With answer, Save image
   UI.card.blob(q, {key, skill}) -> Promise<Blob>   the PNG
   UI.card.layout(q, {key, skill, figure}, measure(text, size, weight)) -> {w, h, ops}
       pure: the same layout runs in node for an offline render (no DOM)
   ========================================================================== */

(function (root) {
  'use strict';

  const C = {
    orange: '#F18508', graphite: '#3F3F3F', deep: '#1E1E1E', soft: '#6F6A62', line: '#E4E1DC',
    tile: '#F6F4F0', wash: '#FEF4E7', faint: '#B7B1A8', paper: '#FFFFFF',
  };
  const W = 600, PAD = 40, INNER = W - 2 * PAD, SCALE = 2;
  const LOGO = { w: 848, h: 144 };          // card-logo.png
  const LETTERS = 'ABCDE';
  const FONT = 'Geist, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif';
  const font = (size, weight) => `${weight || 400} ${size}px ${FONT}`;

  /* ------------------------------------------------------------ text */
  // x^2 -> x², x^(n+1) -> xⁿ⁺¹ where every character has a raised form; the rest stays as typed
  const SUP = { 0: '⁰', 1: '¹', 2: '²', 3: '³', 4: '⁴', 5: '⁵', 6: '⁶', 7: '⁷', 8: '⁸', 9: '⁹', '+': '⁺', '−': '⁻', '-': '⁻', '=': '⁼', '(': '⁽', ')': '⁾', n: 'ⁿ', x: 'ˣ', i: 'ⁱ' };
  const raise = t => ([...t].every(ch => SUP[ch]) ? [...t].map(ch => SUP[ch]).join('') : null);
  function plain(s, prose) {
    s = String(s ?? '');
    if (prose) return s;
    return s.replace(/\^\(([^()]{1,12})\)/g, (m, t) => raise(t) || m)
      .replace(/([A-Za-z0-9)π])\^([−-]?[0-9]{1,3}|[a-z])(?![0-9a-z])/g, (m, b, t) => { const r = raise(t); return r ? b + r : m; });
  }
  // a line of words: {s, sp (a space before), u (underlined), blank, b (bold)}
  function tokens(text, base = {}) {
    const out = [];
    let space = false;
    String(text ?? '').split(/(<u>.*?<\/u>|_{3,})/).forEach(seg => {
      if (!seg) return;
      if (/^_{3,}$/.test(seg)) { out.push(Object.assign({}, base, { s: '', blank: true, sp: space })); space = false; return; }
      const u = seg.startsWith('<u>') && seg.endsWith('</u>');
      (u ? seg.slice(3, -4) : seg).split(/(\s+)/).forEach(p => {
        if (!p) return;
        if (/^\s+$/.test(p)) { space = true; return; }
        out.push(Object.assign({}, base, { s: p, u, sp: space }));
        space = false;
      });
    });
    return out;
  }
  // wrap tokens to maxW; a word wider than a line breaks by characters
  function wrap(toks, maxW, size, measure) {
    const lines = [];
    let line = [], x = 0;
    const weight = t => (t.b ? 700 : t.w || 400);
    const width = t => (t.blank ? size * 3.4 : measure(t.s, size, weight(t)));
    const spaces = {};
    const space = t => { const w = weight(t); if (spaces[w] === undefined) spaces[w] = measure(' ', size, w); return spaces[w]; };   // as wide as its word's weight
    const push = () => { lines.push(line); line = []; x = 0; };
    toks.forEach(t0 => {
      let pieces = [t0];
      if (!t0.blank && width(t0) > maxW) {
        pieces = [];
        let cur = '';
        for (const ch of t0.s) {
          if (cur && width(Object.assign({}, t0, { s: cur + ch })) > maxW) { pieces.push(Object.assign({}, t0, { s: cur })); cur = ''; }
          cur += ch;
        }
        if (cur) pieces.push(Object.assign({}, t0, { s: cur }));
        pieces.forEach((p, i) => { if (i) p.sp = false; });
      }
      pieces.forEach((t, i) => {
        const tw = width(t);
        const gap = line.length && t.sp ? space(t) : 0;
        if (line.length && (x + gap + tw > maxW || i > 0)) push();
        const at = line.length ? x + (t.sp ? space(t) : 0) : 0;
        line.push(Object.assign({}, t, { x: at, wd: tw }));
        x = at + tw;
      });
    });
    if (line.length) push();
    return lines;
  }
  function fit(s, maxW, size, weight, measure) {
    s = String(s || '');
    if (measure(s, size, weight) <= maxW) return s;
    while (s.length > 1 && measure(s + '…', size, weight) > maxW) s = s.slice(0, -1);
    return s.replace(/\s+$/, '') + '…';
  }
  function viewBox(svg) {
    const s = String(svg || '');
    const vb = s.match(/viewBox="\s*([-\d.]+)[\s,]+([-\d.]+)[\s,]+([\d.]+)[\s,]+([\d.]+)\s*"/);
    if (vb) return { x: +vb[1], y: +vb[2], w: +vb[3], h: +vb[4] };
    const w = s.match(/\bwidth="([\d.]+)"/), h = s.match(/\bheight="([\d.]+)"/);
    return { x: 0, y: 0, w: w ? +w[1] : 360, h: h ? +h[1] : 240 };
  }
  const FIG_PAD = 6;   // a chart's last axis label can run a few units past its viewBox (runner.css lets it overflow)

  /* ------------------------------------------------------------ layout (pure) */
  function layout(q, o = {}, measure) {
    const ops = [];
    const prose = !!q.text;
    const bg = { k: 'rect', x: 0, y: 0, w: W, h: 0, fill: C.paper };
    ops.push(bg, { k: 'rect', x: 0, y: 0, w: W, h: 8, fill: C.orange });
    const text = (s, x, y, size, weight, color, align) => ops.push({ k: 'text', s, x, y, size, weight: weight || 400, color: color || C.deep, align: align || 'left' });
    const base = (top, lh, size) => top + lh / 2 + size * 0.34;
    // lines of tokens from (x, top); returns the height used
    const drawLines = (lines, x, top, size, lh, color) => {
      lines.forEach((ln, i) => {
        const y = base(top + i * lh, lh, size);
        ln.forEach(t => {
          if (t.blank) { ops.push({ k: 'line', x1: x + t.x, y1: y + 2, x2: x + t.x + t.wd, y2: y + 2, color: C.graphite, lw: 1.2 }); return; }
          text(t.s, x + t.x, y, size, t.b ? 700 : t.w || 400, color);
          if (t.u) ops.push({ k: 'line', x1: x + t.x, y1: y + 2.5, x2: x + t.x + t.wd, y2: y + 2.5, color, lw: 1 });
        });
        // an underline runs on through the space between two underlined words
        ln.forEach((t, j) => { const n = ln[j + 1]; if (t.u && n && n.u && n.sp) ops.push({ k: 'line', x1: x + t.x + t.wd, y1: y + 2.5, x2: x + n.x, y2: y + 2.5, color, lw: 1 }); });
      });
      return lines.length * lh;
    };

    // the header: the lockup, then subject and skill on the right
    let y = 8 + 26;
    const lh0 = 30, lw0 = Math.round(lh0 * LOGO.w / LOGO.h);
    ops.push({ k: 'img', src: 'logo', x: PAD, y, w: lw0, h: lh0 });
    const room = INNER - lw0 - 24;
    const diff = { easy: 'Easy', medium: 'Medium', hard: 'Hard' }[String(q.difficulty || '').toLowerCase()];
    const kicker = [prose ? 'Reading and Writing' : 'Math', diff].filter(Boolean).join(' · ');
    const skill = o.skill !== undefined ? o.skill : q.topic_name;
    text(fit(kicker, room, 12, 600, measure), W - PAD, y + 12, 12, 600, C.soft, 'right');
    if (skill) text(fit(skill, room, 13, 400, measure), W - PAD, y + 29, 13, 400, C.graphite, 'right');
    y += lh0 + 20;
    ops.push({ k: 'line', x1: PAD, y1: y, x2: W - PAD, y2: y, color: C.line, lw: 1 });
    y += 24;

    // the figure (math), centred
    if (q.figure && o.figure !== false) {
      const vb = viewBox(q.figure);
      const bw = vb.w + 2 * FIG_PAD, bh = vb.h + 2 * FIG_PAD;
      let dw = Math.min(bw * 1.3, INNER), dh = dw * bh / bw;
      if (dh > 320) { dh = 320; dw = dh * bw / bh; }
      ops.push({ k: 'img', src: 'figure', x: Math.round(PAD + (INNER - dw) / 2), y, w: Math.round(dw), h: Math.round(dh), vb: [vb.x - FIG_PAD, vb.y - FIG_PAD, bw, bh] });
      y += Math.round(dh) + 20;
    }

    // the table: header row on a tile, cells wrapped when the columns are wider than the card
    if (Array.isArray(q.table) && q.table.length && Array.isArray(q.table[0])) {
      const size = 13.5, lh = 20, px = 10, py = 7;
      if (q.table_title) { y += drawLines(wrap(tokens(q.table_title, { b: true }), INNER, size, measure), PAD, y, size, lh, C.deep) + 6; }
      const cols = Math.max(...q.table.map(r => r.length));
      const nat = Array.from({ length: cols }, (_, j) => Math.max(40, ...q.table.map((r, i) => measure(plain(r[j], prose), size, i ? 400 : 700) + 2 * px + 2)));
      const sum = nat.reduce((a, b) => a + b, 0);
      const cw = sum > INNER ? nat.map(n => n * INNER / sum) : nat;
      const tw = cw.reduce((a, b) => a + b, 0);
      const x0 = PAD;
      const top = y;
      q.table.forEach((r, i) => {
        const cells = cw.map((w, j) => wrap(tokens(plain(r[j], prose), { b: i === 0 }), w - 2 * px, size, measure));
        const rh = Math.max(1, ...cells.map(c => c.length)) * lh + 2 * py;
        if (i === 0) ops.push({ k: 'rect', x: x0, y, w: tw, h: rh, fill: C.tile });
        let cx = x0;
        cells.forEach((c, j) => { drawLines(c, cx + px, y + py, size, lh, C.deep); cx += cw[j]; });
        y += rh;
        ops.push({ k: 'line', x1: x0, y1: y, x2: x0 + tw, y2: y, color: C.line, lw: 1 });
      });
      ops.push({ k: 'rect', x: x0, y: top, w: tw, h: y - top, stroke: C.faint, lw: 1 });
      let cx = x0;
      cw.slice(0, -1).forEach(w => { cx += w; ops.push({ k: 'line', x1: cx, y1: top, x2: cx, y2: y, color: C.line, lw: 1 }); });
      y += 20;
    }

    // the passage (R&W): paragraphs on blank lines, "Text 1" labels bold, <u> underlined, ______ a blank
    if (prose) {
      const size = 15, lh = 23, pad = 18;
      const boxTop = y;
      const box = { k: 'rect', x: PAD, y: boxTop, w: INNER, h: 0, r: 10, fill: C.tile };
      ops.push(box);
      y += pad;
      String(q.text).split(/\n{2,}/).forEach((par, pi) => {
        if (pi) y += 10;
        const label = /^Text \d$/.test(par.trim());
        par.split('\n').forEach(line => {
          y += drawLines(wrap(tokens(line, { b: label }), INNER - 2 * pad, size, measure), PAD + pad, y, size, lh, C.deep);
        });
      });
      y += pad;
      box.h = y - boxTop;
      y += 22;
    }

    // the stem
    {
      const size = 17, lh = 26;
      y += drawLines(wrap(tokens(plain(q.stem, prose), { w: 500 }), INNER, size, measure), PAD, y, size, lh, C.deep);
      y += 18;
    }

    // the options, or the grid-in box
    const key = o.key ?? null;
    if (q.type !== 'spr' && Array.isArray(q.choices) && q.choices.length) {
      const size = 15.5, lh = 23, bub = 13, tx = 40, py = 9;
      q.choices.forEach((c, i) => {
        const lines = wrap(tokens(plain(c, prose)), INNER - tx - 12, size, measure);
        const rh = Math.max(2 * bub + 2, lines.length * lh) + 2 * py;
        const on = key === i;
        if (on) ops.push({ k: 'rect', x: PAD - 8, y, w: INNER + 16, h: rh, r: 10, fill: C.wash });
        const cy = y + py + (lines.length > 1 ? lh / 2 : Math.max(2 * bub + 2, lh) / 2);
        ops.push({ k: 'circle', cx: PAD + bub + 1, cy, r: bub, fill: on ? C.orange : C.paper, stroke: on ? C.orange : C.faint, lw: 1.5 });
        text(LETTERS[i], PAD + bub + 1, cy + 13 * 0.36, 13, 700, on ? C.deep : C.graphite, 'center');
        const top = y + py + (lines.length > 1 ? 0 : (Math.max(2 * bub + 2, lh) - lh) / 2);
        drawLines(lines, PAD + tx, top, size, lh, C.deep);
        y += rh + 4;
      });
    } else {
      const bw = 240, bh = 46, on = key !== null && key !== undefined && key !== '';
      ops.push({ k: 'rect', x: PAD, y, w: bw, h: bh, r: 8, fill: on ? C.wash : C.paper, stroke: on ? C.orange : C.faint, lw: 1.5 });
      if (on) text(fit(`Answer: ${String(key).replace(/-/g, '−')}`, bw - 28, 16, 700, measure), PAD + 14, y + bh / 2 + 16 * 0.34, 16, 700, C.deep);
      else text('Enter your answer', PAD + 14, y + bh / 2 + 14 * 0.34, 14, 400, C.soft);
      y += bh + 4;
    }

    // the footer: the site name (brand/BRAND.md), and the answer when it was asked for
    y += 24;
    ops.push({ k: 'line', x1: PAD, y1: y, x2: W - PAD, y2: y, color: C.line, lw: 1 });
    y += 16;
    ops.push({ k: 'rect', x: PAD, y: y + 3, w: 10, h: 10, r: 2.5, fill: C.orange });
    text('SAT Freshman', PAD + 18, y + 12.5, 13, 700, C.graphite);
    const right = key === null || key === undefined || key === '' ? 'Practice question'
      : `Answer: ${typeof key === 'number' ? LETTERS[key] : String(key).replace(/-/g, '−')}`;
    text(fit(right, INNER / 2, 13, key === null || key === undefined ? 400 : 700, measure), W - PAD, y + 12.5, 13, key === null || key === undefined ? 400 : 700, C.soft, 'right');
    y += 16 + 26;
    bg.h = y;
    return { w: W, h: y, scale: SCALE, ops };
  }

  // the key as the card shows it: an option's index, or a grid-in's value; null when it is not known
  function keyOf(q, fb) {
    fb = fb || {};
    if (q.type === 'spr') {
      const v = fb.answer ?? q.answer;
      return v === undefined || v === null || v === '' ? null : String(v);
    }
    if (Number.isInteger(fb.answer_index)) return fb.answer_index;
    const a = fb.answer ?? q.answer;
    return typeof a === 'string' && /^[A-E]$/.test(a) ? LETTERS.indexOf(a) : null;
  }

  const api = { layout, keyOf, plain, W, SCALE };
  if (typeof module === 'object' && module.exports) module.exports = api;
  if (!root.document) return;

  /* ------------------------------------------------------------ the browser */
  const doc = root.document;
  const UI = root.UI = root.UI || {};
  const me = doc.currentScript && doc.currentScript.src;
  const asset = p => (me ? new URL(p, me).href : '/assets/' + p);
  let mctx = null;
  const measure = (s, size, weight) => {
    mctx = mctx || doc.createElement('canvas').getContext('2d');
    mctx.font = font(size, weight);
    return mctx.measureText(s).width;
  };
  const load = src => new Promise((res, rej) => {
    const im = new Image();
    im.onload = () => res(im);
    im.onerror = () => rej(new Error('image did not load'));
    im.src = src;
  });
  // the figure as an image: drawn in graphite (it uses currentColor), its box padded so edge labels show
  function figureSrc(svg, p) {
    let s = String(svg || '');
    if (!/<svg[\s>]/.test(s)) return null;
    if (!/xmlns="http:\/\/www\.w3\.org\/2000\/svg"/.test(s)) s = s.replace('<svg', '<svg xmlns="http://www.w3.org/2000/svg"');
    const d = new DOMParser().parseFromString(s, 'image/svg+xml');
    const el = d.documentElement;
    if (!el || el.localName !== 'svg' || d.getElementsByTagName('parsererror').length) return null;
    el.setAttribute('viewBox', p.vb.join(' '));
    el.setAttribute('width', String(p.w * SCALE));
    el.setAttribute('height', String(p.h * SCALE));
    el.setAttribute('color', C.graphite);
    el.setAttribute('style', `color:${C.graphite}`);
    return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(new XMLSerializer().serializeToString(el));
  }
  function rr(ctx, x, y, w, h, r) {
    r = Math.min(r || 0, w / 2, h / 2);
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r);
    ctx.closePath();
  }
  function paint(ctx, ops, imgs) {
    ops.forEach(p => {
      if (p.k === 'rect' || p.k === 'circle') {
        if (p.k === 'rect') rr(ctx, p.x, p.y, p.w, p.h, p.r);
        else { ctx.beginPath(); ctx.arc(p.cx, p.cy, p.r, 0, Math.PI * 2); }
        if (p.fill) { ctx.fillStyle = p.fill; ctx.fill(); }
        if (p.stroke) { ctx.lineWidth = p.lw || 1; ctx.strokeStyle = p.stroke; ctx.stroke(); }
      } else if (p.k === 'line') {
        ctx.beginPath(); ctx.moveTo(p.x1, p.y1); ctx.lineTo(p.x2, p.y2);
        ctx.lineWidth = p.lw || 1; ctx.strokeStyle = p.color; ctx.stroke();
      } else if (p.k === 'text') {
        ctx.font = font(p.size, p.weight); ctx.fillStyle = p.color; ctx.textAlign = p.align; ctx.textBaseline = 'alphabetic';
        ctx.fillText(p.s, p.x, p.y);
      } else if (p.k === 'img' && imgs[p.src]) ctx.drawImage(imgs[p.src], p.x, p.y, p.w, p.h);
    });
  }
  async function canvas(q, o) {
    if (doc.fonts && doc.fonts.load) {
      try { await Promise.all([400, 500, 600, 700].map(w => doc.fonts.load(font(16, w), 'SAT Freshman'))); } catch (_) {}
    }
    let L = layout(q, o, measure);
    const imgs = {};
    try { imgs.logo = await load(asset('card-logo.png')); } catch (_) {}
    const fig = L.ops.find(p => p.k === 'img' && p.src === 'figure');
    if (fig) {
      const src = figureSrc(q.figure, fig);
      try { if (!src) throw new Error('figure'); imgs.figure = await load(src); }
      catch (_) { L = layout(q, Object.assign({}, o, { figure: false }), measure); }
    }
    const c = doc.createElement('canvas');
    c.width = Math.round(L.w * SCALE);
    c.height = Math.round(L.h * SCALE);
    const ctx = c.getContext('2d');
    ctx.scale(SCALE, SCALE);
    paint(ctx, L.ops, imgs);
    return c;
  }
  const toBlob = c => new Promise((res, rej) => {
    try { c.toBlob(b => (b ? res(b) : rej(new Error('The card could not be drawn.'))), 'image/png'); } catch (e) { rej(e); }
  });
  async function blob(q, o = {}) {
    try { return await toBlob(await canvas(q, o)); }
    // a browser that will not export a canvas holding an SVG image: the card without its figure
    catch (e) { if (q.figure && o.figure !== false) return toBlob(await canvas(q, Object.assign({}, o, { figure: false }))); throw e; }
  }
  function save(b, q) {
    const a = doc.createElement('a');
    a.href = URL.createObjectURL(b);
    a.download = `sat-freshman-question${q && q.number ? '-' + q.number : ''}.png`;
    doc.body.append(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
  }

  // the sheet: a preview, "With answer" (off; only where the answer is already on screen), Save image
  function open(q, ctx = {}) {
    const h = UI.h || ((tag, attrs = {}, ...kids) => { const e = doc.createElement(tag); Object.entries(attrs).forEach(([k, v]) => { if (k === 'class') e.className = v; else if (k === 'text') e.textContent = v; else if (v !== null && v !== undefined && v !== false) e.setAttribute(k, v === true ? '' : v); }); kids.flat().forEach(k => k && e.append(k)); return e; });
    const key = ctx.hidden ? null : keyOf(q, ctx.fb);
    const skill = ctx.skill !== undefined ? ctx.skill : ((UI.TOPIC && UI.TOPIC[q.topic]) || {}).short || q.topic_name || '';
    let withKey = false, cur = null, url = null, n = 0;
    const img = h('img', { class: 'card-prev', alt: 'Preview of the question card' });
    const status = h('p', { class: 'meta card-status', role: 'status', 'data-nofold': '', text: 'Drawing the card' });
    let box = null;
    if (key !== null) {
      box = h('input', { type: 'checkbox', id: 'card-key' });
      box.addEventListener('change', () => { withKey = box.checked; draw(); });
    }
    async function draw() {
      const my = ++n;
      cur = null;
      status.textContent = 'Drawing the card';
      try {
        const b = await blob(q, { key: withKey ? key : null, skill });
        if (my !== n) return;
        cur = b;
        if (url) URL.revokeObjectURL(url);
        url = URL.createObjectURL(b);
        img.src = url;
        status.textContent = withKey ? 'The answer is on this card.' : 'The answer is not on this card.';
      } catch (e) { if (my === n) status.textContent = 'The card could not be drawn here. Try another browser.'; }
    }
    const body = [img, box ? h('label', { class: 'check-inline card-key', for: 'card-key' }, box, ' With answer') : null, status].filter(Boolean);
    const sh = UI.sheet({
      title: 'Save as card', body,
      actions: [{ label: 'Cancel', quiet: true }, { label: 'Save image', onClick: () => { if (!cur) return false; save(cur, q); return undefined; } }],
      onClose: () => { n++; if (url) URL.revokeObjectURL(url); },
    });
    draw();
    return sh;
  }

  Object.assign(api, { blob, open, save });
  UI.card = api;
})(typeof window !== 'undefined' ? window : globalThis);
