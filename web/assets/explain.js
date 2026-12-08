/* ============================================================================
   SAT Freshman -- Explain (beta, 2026-11-03): a hand solves a math question on the page.

   UI.explain.play(wsEl, q, request, {voice})   wsEl is the question's .ws; request() -> Promise of
                                       {steps: [{why, work, mark}], result: {say, work, choice}, traps}
                                       (server/api_explain.py). On a wide screen the question slides
                                       left and the hand writes in the free space on its right (no
                                       board); on a narrow one it writes under the question. It marks
                                       the question itself as it goes (underline, circle, highlight),
                                       then crosses the traps and ticks the key.
   UI.explain.stop()                   closes the one on screen (Esc, or the question going away)
   HandInk (ink.js) draws the strokes, InkHand (hand.js) is the hand; both load on first use.
   Reduced motion: everything drawn at once, no hand.
   ========================================================================== */
(() => {
  'use strict';
  const UI = window.UI = window.UI || {};
  const doc = document;
  const NS = 'http://www.w3.org/2000/svg';
  const here = ((doc.currentScript && doc.currentScript.src) || '/assets/explain.js').replace(/[^/]*$/, '');
  const load = src => new Promise((ok, no) => {
    const s = doc.createElement('script'); s.src = here + src; s.onload = ok; s.onerror = () => no(new Error(`${src} did not load`));
    doc.head.append(s);
  });
  let libs = null;
  const ready = () => libs || (libs = Promise.all([window.HandInk ? 0 : load('ink.js'), window.InkHand ? 0 : load('hand.js')])
    .then(() => Promise.all([window.HandInk.ready, window.InkHand.ready])).catch(e => { libs = null; throw e; }));
  const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches || doc.documentElement.dataset.motion === 'reduce';
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const NORM = { '\u2212': '-', '\u2013': '-', '\u2014': '-', '\u00a0': ' ', '\u2019': "'", '\u2018': "'", '\u201c': '"', '\u201d': '"' };
  const norm = s => String(s || '').replace(/[\u2212\u2013\u2014\u00a0\u2018\u2019\u201c\u201d]/g, c => NORM[c]);

  const CSS = `
:root { --xp-ink: #24408E; --xp-key: #D97705; --xp-hi: rgb(241 133 8 / .28); }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { --xp-ink: #A9BEF5; --xp-key: #F5A142; --xp-hi: rgb(241 133 8 / .30); } }
:root[data-theme="dark"] { --xp-ink: #A9BEF5; --xp-key: #F5A142; --xp-hi: rgb(241 133 8 / .30); }
.xp-ink { position: absolute; left: 0; top: 0; width: 1px; height: 1px; overflow: visible; pointer-events: none; z-index: 4; }
.xp-ink .xp-w { color: var(--xp-ink); }
.xp-ink .xp-k { color: var(--xp-key); }
.xp-ink .xp-h { color: var(--xp-hi); mix-blend-mode: multiply; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) .xp-ink .xp-h { mix-blend-mode: normal; } }
:root[data-theme="dark"] .xp-ink .xp-h { mix-blend-mode: normal; }
.xp-ink, .xp-room { transition: opacity .25s ease; }
.xp-ink.out { opacity: 0; }
.xp-hand { position: fixed; inset: 0; overflow: hidden; pointer-events: none; z-index: 70; }
.xp-hand > img { position: absolute; left: 0; top: 0; max-width: none; will-change: transform; transition: opacity .3s ease;
  filter: drop-shadow(-8px 14px 12px rgb(60 52 44 / .2)); user-select: none; }
.xp-lane { transition: left .5s cubic-bezier(.2, .7, .2, 1); }
.xp-bar { position: fixed; right: 24px; bottom: 92px; z-index: 71; display: flex; gap: 8px; align-items: center;
  padding: 6px; border-radius: 12px; background: var(--float, #fff); box-shadow: var(--shadow-3); }
.xp-bar .xp-say { font: 500 13px var(--font, system-ui); color: var(--soft, #6F6A62); padding: 0 6px; }
@media (max-width: 759px) { .xp-bar { right: 50%; transform: translateX(50%); bottom: 84px; } }
.xp-bar.done { position: absolute; right: auto; bottom: auto; transform: none; padding: 0; background: none; box-shadow: none; z-index: 5; }
`;
  let styled = false;
  function style() {
    if (styled) return;
    styled = true;
    doc.head.append(Object.assign(doc.createElement('style'), { textContent: CSS }));
  }
  function el(tag, attrs, parent) {
    const e = doc.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs || {})) e.setAttribute(k, v);
    if (parent) parent.append(e);
    return e;
  }
  function button(cls, text, onclick) {
    const b = doc.createElement('button');
    b.type = 'button'; b.className = cls; b.textContent = text; b.onclick = onclick;
    return b;
  }
  const hash = s => { let x = 2166136261; for (const c of String(s)) x = Math.imul(x ^ c.charCodeAt(0), 16777619); return x >>> 0; };

  let cur = null;
  const stop = () => { if (cur) cur.close(); };

  async function play(wsEl, q, request, opts = {}) {
    const voice = opts.voice || null;              // {steps: [mp3], result, choices}: a few demo questions have one
    stop();
    style();
    const calm = still();
    const abort = new AbortController();
    let closed = false, finished = false;
    const me = { close };
    cur = me;

    // ---- the space: slide the question's lane left until the right side has room to write
    const lane = wsEl.closest('.rn-col') || wsEl.closest('.rn-q') || wsEl;
    const vw = doc.documentElement.clientWidth;
    // measured where the lane rests: a Close a moment ago may still be sliding it back (Replay, a quick re-tap)
    clearTimeout(lane._xpRestore);
    const off = parseFloat(getComputedStyle(lane).left) || 0;
    const at = e => { const r = e.getBoundingClientRect(); return { left: r.left - off, right: r.right - off, top: r.top, width: r.width, height: r.height }; };
    const lr = at(lane), wsR = at(wsEl);
    const floor = Math.max(16, (lane.parentElement ? lane.parentElement.getBoundingClientRect().left : 0) + 16);
    const freeNow = vw - lr.right - 32;
    let shift = freeNow < 600 ? Math.max(0, Math.min(lr.left - floor, 600 - freeNow)) : 0;
    const wide = freeNow + shift >= 320;
    if (!wide) shift = 0;
    const kept = lane._xpKept || (lane._xpKept = { position: lane.style.position, left: lane.style.left });
    if (shift) {
      if (getComputedStyle(lane).position === 'static') lane.style.position = 'relative';
      lane.classList.add('xp-lane');
      lane.style.left = `${-Math.round(shift)}px`;
    }

    // ---- layers: ink inside the question (it moves with it), the hand over the viewport
    const svg = el('svg', { class: 'xp-ink', 'aria-hidden': 'true' });
    const gHi = el('g', { class: 'xp-h' }, svg), gInk = el('g', { class: 'xp-w' }, svg), gKey = el('g', { class: 'xp-k' }, svg);
    wsEl.append(svg);
    const room = wide ? null : doc.createElement('div');
    if (room) { room.className = 'xp-room'; wsEl.after(room); }
    const handLayer = doc.createElement('div');
    handLayer.className = 'xp-hand';
    doc.body.append(handLayer);
    const bar = doc.createElement('div');
    bar.className = 'xp-bar';
    bar.setAttribute('role', 'group');
    bar.setAttribute('aria-label', 'Explanation');
    const say = Object.assign(doc.createElement('span'), { className: 'xp-say', textContent: 'Thinking…' });
    const skipB = button('quiet', 'Skip to the end', () => abort.abort());
    const replayB = button('btn sm', 'Replay', () => { const r = request; close(); play(wsEl, q, () => r(), opts); });
    const closeB = button('btn sm', 'Close', () => close());
    bar.append(say, closeB);
    // the voice: one line per step, started with the step; the hand goes on when both are done. Sound off sticks.
    let clip = null, release = null;
    let soundOn = (() => { try { return localStorage.getItem('satf.xpsound') !== 'off'; } catch (_) { return true; } })();
    const hush = () => { if (clip) clip.pause(); clip = null; if (release) { const r = release; release = null; r(); } };
    function speak(src) {
      hush();
      if (!src || !soundOn || closed || abort.signal.aborted) return Promise.resolve();
      const a = clip = new Audio(src);
      return new Promise(done => {
        release = done;
        const end = () => { if (clip === a) { clip = null; release = null; } done(); };
        a.onended = a.onerror = end;
        a.play().catch(end);
      });
    }
    abort.signal.addEventListener('abort', hush);
    const soundB = voice ? button('quiet', soundOn ? 'Sound off' : 'Sound on', () => {
      soundOn = !soundOn;
      soundB.textContent = soundOn ? 'Sound off' : 'Sound on';
      try { localStorage.setItem('satf.xpsound', soundOn ? 'on' : 'off'); } catch (_) {}
      if (!soundOn) hush();
    }) : null;
    doc.body.append(bar);
    const onKey = e => { if (e.key === 'Escape') close(); };
    doc.addEventListener('keydown', onKey);
    const watch = setInterval(() => { if (!wsEl.isConnected) close(); }, 400);

    function close() {
      if (closed) return;
      closed = true;
      abort.abort();
      clearInterval(watch);
      doc.removeEventListener('keydown', onKey);
      if (cur === me) cur = null;
      bar.remove();
      handLayer.remove();
      svg.classList.add('out');
      setTimeout(() => { svg.remove(); if (room) room.remove(); }, 260);
      if (shift) {
        lane.style.left = kept.left;
        lane._xpRestore = setTimeout(() => {
          lane.classList.remove('xp-lane'); lane.style.position = kept.position; delete lane._xpKept;
        }, 520);
      }
    }

    // ---- the explanation and the ink, side by side (the hand idles while the model thinks)
    let data, hand = null;
    const box = () => wsEl.getBoundingClientRect();
    const local = r => { const b = box(); return { x: r.left - b.left, y: r.top - b.top, w: r.width, h: r.height }; };   // ws-local
    const stem = wsEl.querySelector('.q-stem');
    const y0 = 0;                                     // level with the top of the question (a figure or table included)
    const x0 = wide ? lr.right - wsR.left + 40 : 0;
    const W = wide ? Math.min(620, freeNow + shift - 48) : wsR.width;
    let y = wide ? y0 + 4 : wsR.height + 28;
    let pen = { x: x0 + W * 0.6, y: y + 260 };

    function place(x, y2, down) {
      pen = { x, y: y2 };
      if (!hand) return;
      const b = box();
      hand.style.transform = `translate(${b.left + x - hand.tip.x}px, ${b.top + y2 - hand.tip.y - (down ? 0 : 5)}px)`;
      const vy = b.top + y2;                       // keep the pen in view while it writes down the page
      if (down && vy > innerHeight - 150) scrollBy(0, Math.min(14, vy - (innerHeight - 150)));
    }
    async function show(x, y2) {                   // the target on screen before the hand goes there
      const vy = box().top + y2;
      if (vy < 72 || vy > innerHeight - 150) {
        scrollBy({ top: vy - innerHeight * 0.4, behavior: abort.signal.aborted ? 'auto' : 'smooth' });
        if (!abort.signal.aborted) await wait(380);
      }
    }
    let trip = 0;                                  // a newer trip cancels an older one
    async function travel(x, y2) {
      const my = ++trip;
      if (!hand || abort.signal.aborted) { place(x, y2, false); return; }
      await show(x, y2);
      const from = { ...pen }, d = Math.hypot(x - from.x, y2 - from.y), ms = Math.min(650, 160 + d * 0.4);
      const t0 = performance.now();
      await new Promise(done => {
        const tick = now => {
          if (closed || my !== trip) return done();
          const t = Math.min(1, (now - t0) / ms), e = t < .5 ? 2 * t * t : 1 - (-2 * t + 2) ** 2 / 2;
          place(from.x + (x - from.x) * e, from.y + (y2 - from.y) * e - Math.sin(Math.PI * t) * Math.min(40, d * 0.08), false);
          if (t < 1 && !abort.signal.aborted) requestAnimationFrame(tick); else { place(x, y2, false); done(); }
        };
        requestAnimationFrame(tick);
      });
    }
    async function draw(layout, x, y2, g, extra) {
      if (closed || !layout || !layout.strokes || !layout.strokes.length) return;
      const s0 = layout.strokes[0][0];
      await travel(x + s0[0], y2 + s0[1]);
      if (closed) return;
      await window.HandInk.draw(g, layout, Object.assign({ x, y: y2, color: 'currentColor', onPen: place, signal: abort.signal,
        speed: (layout.size || 20) * 40, lift: 16, instant: calm || abort.signal.aborted }, extra));   // a brisk tutor, about 1.6x ink.js's pace
      if (room) room.style.height = `${Math.max(0, y - wsR.height + 24)}px`;
    }

    try {
      [data] = await Promise.all([request(), ready().then(() => {
        if (closed || calm) return;
        hand = window.InkHand.make({ size: wide ? 300 : 230 });   // width
        handLayer.append(hand);
        place(pen.x, pen.y, false);
        travel(x0 + 60, y + 40).then(() => {          // comes in and hovers by the writing space while the steps come
          const at = { ...pen }, t0 = performance.now();
          const bob = now => {
            if (closed || data || trip > 1) return;
            const t = (now - t0) / 1000;
            place(at.x + Math.sin(t * 1.3) * 6, at.y + Math.sin(t * 2.1) * 4, false);
            requestAnimationFrame(bob);
          };
          requestAnimationFrame(bob);
        });
      })]);
    } catch (e) {
      if (!closed) {
        close();
        const msg = (e && e.message) || 'The explanation did not load. Try again.';
        if (UI.toast) UI.toast(msg); else console.warn(msg);
      }
      return;
    }
    if (closed) return;
    say.textContent = '';
    bar.replaceChildren(...[soundB, skipB, closeB].filter(Boolean));
    const I = window.HandInk, seed = n => hash(`${q.template || q.id}:${q.seed || 0}:${n}`);

    // ---- marks on the question: quotes found in the stem and table, one char for one char
    function quoteRects(quote) {
      const want = norm(quote).trim();
      if (!want) return [];
      const roots = [stem, wsEl.querySelector('.q-table')].filter(Boolean);
      for (const root of roots) {
        const walker = doc.createTreeWalker(root, NodeFilter.SHOW_TEXT);
        const nodes = []; let text = '';
        for (let n = walker.nextNode(); n; n = walker.nextNode()) { nodes.push([n, text.length]); text += norm(n.nodeValue); }
        const at = text.indexOf(want);
        if (at < 0) continue;
        const pos = i => { let k = nodes.length - 1; while (k > 0 && nodes[k][1] > i) k--; return [nodes[k][0], i - nodes[k][1]]; };
        const range = doc.createRange();
        range.setStart(...pos(at));
        range.setEnd(...pos(at + want.length - 1)); range.setEnd(range.endContainer, range.endOffset + 1);
        return [...range.getClientRects()].filter(r => r.width > 2 && r.height > 2).map(local)
          .reduce((rows, r) => {                      // one rect per line
            const row = rows.find(o => Math.abs(o.y - r.y) < r.h * 0.5);
            if (row) { const x2 = Math.max(row.x + row.w, r.x + r.w); row.x = Math.min(row.x, r.x); row.w = x2 - row.x; row.h = Math.max(row.h, r.h); }
            else rows.push({ ...r });
            return rows;
          }, []);
      }
      return [];
    }
    async function mark(m, n) {
      const rects = quoteRects(m.quote);
      if (!rects.length) return;
      if (m.do === 'highlight') {
        await draw(I.highlight(rects, { seed: seed(n) }), 0, 0, gHi, { width: Math.round(rects[0].h * 0.82), speed: 900 });
        return;
      }
      for (const r of (m.do === 'circle' ? [rects.reduce((a, b) => ({ x: Math.min(a.x, b.x), y: Math.min(a.y, b.y),
        w: Math.max(a.x + a.w, b.x + b.w) - Math.min(a.x, b.x), h: Math.max(a.y + a.h, b.y + b.h) - Math.min(a.y, b.y) }))] : rects)) {
        await draw(I.shape(m.do === 'circle' ? 'circle' : 'underline', r, { seed: seed(n) }), 0, 0, gInk, { width: 2.4 });
      }
    }

    // ---- the steps, written in the free space
    const indent = 30;
    for (const [i, s] of data.steps.entries()) {
      if (closed) return;
      const spoken = speak(voice && voice.steps[i]);
      if (s.mark) await mark(s.mark, `m${i}`);
      const num = I.text(`${i + 1}.`, { size: 19, seed: seed(`n${i}`) });
      await draw(num, x0, y, gInk);
      const why = I.text(s.why, { size: 17, maxWidth: W - indent, seed: seed(`w${i}`) });
      await draw(why, x0 + indent, y + 1, gInk);
      y += Math.max(num.h, why.h) + 8;
      const work = I.math(s.work, { size: 24, maxWidth: W - indent, seed: seed(`k${i}`) });
      await draw(work, x0 + indent, y, gInk);
      y += work.h + 24;
      await spoken;
    }
    if (closed) return;

    // ---- the result, boxed in the key's colour
    const r = data.result || {};
    const spokenR = speak(voice && voice.result);
    if (r.say) {
      const line = I.text(r.say, { size: 17, maxWidth: W, seed: seed('rs') });
      await draw(line, x0, y, gInk);
      y += line.h + 10;
    }
    if (r.work) {
      const ans = I.math(r.work, { size: 28, maxWidth: W - 40, seed: seed('rw') });
      await draw(ans, x0 + 14, y + 8, gKey);
      await draw(I.shape('box', { x: x0 + 2, y: y, w: ans.w + 24, h: ans.h + 16 }, { seed: seed('rb') }), 0, 0, gKey, { width: 2.6 });
      y += ans.h + 40;
    }
    await spokenR;

    // ---- the choices: cross each trap with its note, tick the key
    const rows = [...wsEl.querySelectorAll('.opt-row')];
    if (rows.length && r.choice) {
      const key = 'ABCD'.indexOf(r.choice);
      const spokenC = speak(voice && voice.choices);
      const textRect = row => {
        const b = row.querySelector('.opt');
        if (!b) return null;
        // the ink of the choice's text, not its box (a span stretches to the button's width)
        const tight = n => { const rg = doc.createRange(); rg.selectNodeContents(n); return [...rg.getClientRects()]; };
        const all = [...b.childNodes].filter(c => c.nodeType === 3 ? c.nodeValue.trim() : !c.matches('.l, .opt-cap, .mk'))
          .flatMap(c => c.nodeType === 3 ? (() => { const rg = doc.createRange(); rg.selectNode(c); return [...rg.getClientRects()]; })() : tight(c))
          .filter(c => c.width > 1 && c.height > 1);
        if (!all.length) return null;
        const left = Math.min(...all.map(a => a.left)), right = Math.max(...all.map(a => a.right));
        const top = Math.min(...all.map(a => a.top)), bottom = Math.max(...all.map(a => a.bottom));
        return { text: local({ left, top, width: right - left, height: bottom - top }), btn: local(b.getBoundingClientRect()),
          letter: b.querySelector('.l') ? local(b.querySelector('.l').getBoundingClientRect()) : null };
      };
      for (const [i, row] of rows.entries()) {
        if (closed) return;
        if (i === key) continue;
        const g = textRect(row);
        if (!g) continue;
        await draw(I.shape('cross', g.text, { seed: seed(`x${i}`) }), 0, 0, gInk, { width: 2.2 });
        const note = data.traps && data.traps['ABCD'[i]];
        if (note) {
          const t = I.text(note, { size: 14, seed: seed(`t${i}`) });
          const nx = g.text.x + g.text.w + 18;
          if (nx + t.w < g.btn.x + g.btn.w - 10) await draw(t, nx, g.text.y + (g.text.h - t.h) / 2, gInk);
        }
      }
      const g = rows[key] && textRect(rows[key]);
      if (g) {
        if (g.letter) {
          const l = g.letter;
          await draw(I.shape('circle', { x: l.x - 3, y: l.y - 3, w: l.w + 6, h: l.h + 6 }, { seed: seed('kc') }), 0, 0, gKey, { width: 2.6 });
        }
        await draw(I.shape('tick', { x: g.text.x, y: g.text.y, w: g.text.w + 18, h: g.text.h }, { seed: seed('kt') }), 0, 0, gKey, { width: 3 });
      }
      await spokenC;
    }
    if (closed) return;

    // ---- done: the hand leaves, the writing stays until Close
    finished = true;
    if (hand && !abort.signal.aborted) await travel(pen.x + 260, pen.y + innerHeight);
    if (hand) hand.style.opacity = '0';
    bar.replaceChildren(replayB, closeB);
    hush();
    bar.classList.add('done');                     // from the corner to just under the answer: it never covers the ink
    Object.assign(bar.style, { left: `${x0}px`, top: `${y - 6}px` });
    wsEl.append(bar);
    if (room) room.style.height = `${Math.max(0, y + 60 - wsEl.offsetHeight)}px`;
    return finished;
  }

  UI.explain = { play, stop, active: () => !!cur };
})();
