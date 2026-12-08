/* ============================================================================
   SAT Freshman -- the runner: one shell for the practice session and the test window
   (spec/rebuild-v2.md R21, the runner.js row of 2.4, 2.8's runner keys; QBank 2.1-2.4,
   2.7-2.10, 2.14-2.15; Tests 1, 4.3-4.12; v2-upgrades R43 R50 G9, P7 P16 P20 P23 P24 P25,
   X1 X3 X4 X5 X6 X8 X9, tests.md item 74)

   Loaded after ui.js, kit.js and question.js on the two runner pages. Adds to window.UI.
   Pure client components driven by props and callbacks: no page logic, no fetches.
   Styles are runner.css (question.js links it).

   UI.runner(host, opts) -> run                                   the shell (see runner() below)
   UI.timer(el, {secondsLeft, elapsed, hideKey, hidden, paused, onEnd, onHide, onWarn, unhide})
       -> {el, left, elapsed, paused, hidden, set({secondsLeft, elapsed}), pause(), resume(),
           hide(on), delta(text), add(sec, why), destroy()}
   UI.saveQueue(sid, send(item, stamps) -> Promise, {el(), onStatus, onConflict, onDrop})
       -> {pid, answer(qid, value, made_left), state(qid, patch), flush(), retry(), wait(),
           size, answers, status, stamps(), onStatus(fn), destroy()}
       answers mirror to localStorage satf.pending.{sid} as {qid: {value, made_left}}; state
       patches to satf.pendstate.{sid}; sent in order, dropped only on a 2xx (a 409 goes to
       onConflict), retried at 1, 2, 5, 10 s and on 'online'. stamps: {pid, el, hid, off} (X1)
   UI.navigator(host, cells, {mode, views, view, title, current, confidence, pace_ms,
       onPick(i), onFinish, finishLabel, onReview, onGo(list), onTwins(cells), onFix(label, cells)})
       -> {el, update(cells, current), view, focus()}
   UI.checkYourWork(host, cells, {mode, title, meta, lead, left, timed, pace_ms, confidence,
       training, order, saving, onPick(i), onGo(list), onFinish, finishLabel, onBack, backLabel})
       -> {el, foot, update(cells, patch), queue()}
   UI.annotate(host, marks, {editable, readonly, onChange(marks)}) -> {marks(), notes(), set, render,
       editable, closeBar, destroy()}      marks {addr: 's' | 't:r:c' | 'o:i', start, end, style, note}
   UI.scratch(host, {data, editable, onChange(data), onDone}) -> {el, bar, typed, data(), editable, set, destroy()}
   UI.refDock(host, {highlight}) -> {el, highlight(id), filter(q), focus()}     ids ref-circle ... ref-180
   UI.directions(first) -> sheet       UI.between(host, opts)       UI.predictSheet(cells, opts)
   UI.review(host, items, {mode: dialog | pane | second | walk | pair, at, filter, hidden, on, ...}) -> player
       R23: the report's player, the Review pane, Second look, Then vs now, the walk (see review() below)
   UI.history({template} | {session, question_id}, {load, onOpen}) -> sheet   R23: the attempt history
   cells: [{n, status, flag, note, saved, tier, level, topic, topic_name, ms, budget_ms, conf,
            trap, voided, current}]   status is a UI.STATES key (answered, unanswered, correct, ...)
   ========================================================================== */

(() => {
  'use strict';
  const UI = window.UI = window.UI || {};
  const doc = document;

  /* ------------------------------------------------------------ helpers */
  function h(tag, attrs = {}, ...kids) {
    const e = doc.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (v === null || v === undefined || v === false) continue;
      if (k === 'class') e.className = v;
      else if (k === 'text') e.textContent = v;
      else if (k === 'html') e.innerHTML = v;
      else if (k === 'style') e.style.cssText = v;
      else if (k.startsWith('on') && typeof v === 'function') e.addEventListener(k.slice(2), v);
      else e.setAttribute(k, v === true ? '' : v);
    }
    for (const k of kids.flat(3)) if (k !== null && k !== undefined && k !== false) e.append(k instanceof Node ? k : String(k));
    return e;
  }
  const media = q => { try { return matchMedia(q).matches; } catch (_) { return false; } };
  const phone = () => media('(max-width: 759px)');
  const coarse = () => media('(pointer: coarse)');
  const still = () => media('(prefers-reduced-motion: reduce)') || doc.documentElement.dataset.motion === 'reduce';
  const ls = {
    get(k, d) { try { const v = localStorage.getItem(k); return v === null ? d : JSON.parse(v); } catch (_) { return d; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch (_) { return false; } },
    del(k) { try { localStorage.removeItem(k); } catch (_) {} },
  };
  const mmss = s => { s = Math.max(0, Math.round(s || 0)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; };
  const msx = ms => mmss((ms || 0) / 1000);
  // time left reads as the clock shows it, rounded up: a clock on 16:00 never pauses on 15:59
  const mmssLeft = s => mmss(Math.ceil((s || 0) - 1e-6));
  const toast = (t, o) => (UI.toast ? UI.toast(t, o) : null);
  const plural = (n, one, many) => `${n} ${n === 1 ? one : (many || one + 's')}`;
  const fmtN = n => (UI.num ? UI.num(n) : String(n));
  let seq = 0;
  const uid = p => `r${p}${++seq}`;
  // a read-only field (a grid-in once it is checked) takes no typing, so the keys move on from it
  const typing = el => !!el && (el.isContentEditable || el.tagName === 'SELECT' || (/^(INPUT|TEXTAREA)$/.test(el.tagName) && !el.readOnly && !el.disabled));

  /* icons: the shared set (UI.icon, ui.js: Phosphor at one stroke, filled twins for pressed toggles) */
  const icon = (name, size = 18) => (UI.icon ? UI.icon(name, size) : '');

  /* one key registry (F2's UI.keys, R22, R43); a small stand-in until ui.js has it */
  const NAMED = { esc: 'Escape', escape: 'Escape', enter: 'Enter', left: 'ArrowLeft', right: 'ArrowRight', up: 'ArrowUp', down: 'ArrowDown' };
  function combo(s) {
    const parts = String(s).split('+');
    let key = parts.pop() || '+';
    key = NAMED[key.toLowerCase()] || (key.length === 1 ? key.toUpperCase() : key);
    return (parts.includes('Shift') ? 'Shift+' : '') + key;
  }
  function eventCombo(e) {
    let k = e.key;
    if (!k || ['Shift', 'Control', 'Alt', 'Meta'].includes(k)) return null;
    if (e.metaKey || e.ctrlKey || e.altKey) return null;
    if (k === ' ') k = 'Space';
    const plain = k.length === 1 && /[a-z0-9]/i.test(k);
    if (k.length === 1) k = k.toUpperCase();
    return (e.shiftKey && (plain || k.length > 1) ? 'Shift+' : '') + k;
  }
  function keyScope(scope, map, o = {}) {
    if (UI.keys && UI.keys.register) return UI.keys.register(scope, map, o);
    const m = new Map(Object.entries(map).map(([k, v]) => [combo(k), typeof v === 'function' ? { run: v } : v]));
    const fn = e => {
      if (e.defaultPrevented || e.isComposing) return;
      const c = eventCombo(e);
      if (!c) return;
      if (typing(e.target) && c !== 'Enter' && c !== 'Escape') return;
      if (e.target.closest && e.target.closest('[role=menu], [role=listbox]')) return;
      const modal = [...doc.querySelectorAll('dialog[open]')].some(d => { try { return d.matches(':modal'); } catch (_) { return true; } });
      if (modal && c !== 'Escape') return;
      const b = m.get(c);
      if (b && (!b.when || b.when()) && b.run(e) !== false) e.preventDefault();
    };
    doc.addEventListener('keydown', fn);
    return { unregister() { doc.removeEventListener('keydown', fn); } };
  }

  /* ------------------------------------------------------------ UI.timer (QBank 2.2, Tests 4.3, X3, P16) */
  function timer(el, o = {}) {
    const timed = Number.isFinite(o.secondsLeft);
    let base = timed ? +o.secondsLeft : (+o.elapsed || 0);
    let t0 = performance.now(), paused = !!o.paused, pausedAt = t0, added = 0, addedAll = 0;
    let hidden = o.hideKey ? !!ls.get(o.hideKey, !!o.hidden) : !!o.hidden;
    let ended = false, last = null, iv = 0, flashT = 0, deltaText = '';
    const warns = (o.warn || [300, 60]).slice().sort((a, b) => b - a);
    const box = el || h('div');
    box.classList.add('timer');
    box.classList.toggle('untimed', !timed);
    const digits = h('span', { class: 't-digits', role: 'timer', 'aria-live': 'off' });
    const cap = h('span', { class: 't-cap', text: timed ? 'left' : 'elapsed' });
    const hideB = h('button', { type: 'button', class: 't-hide', id: o.hideId || null, title: 'Hide or show the timer (H)' });
    const deltaEl = h('p', { class: 't-delta', hidden: true, 'aria-live': 'off' });
    const extra = h('p', { class: 't-extra', hidden: true });
    box.replaceChildren(h('div', { class: 't-row' }, h('span', { class: 't-read' }, o.label ? h('span', { class: 't-k k', text: o.label }) : null, digits, cap), hideB), deltaEl, extra);
    hideB.addEventListener('click', () => hide(!hidden));
    const secs = () => {
      const ran = ((paused ? pausedAt : performance.now()) - t0) / 1000;
      return timed ? Math.max(0, base + added - ran) : base + ran;
    };
    // thresholds already behind us when the clock loads are not announced again
    const passed = new Set(timed ? warns.filter(w => base >= 0 && base <= w) : []);
    let unhid = timed && base <= 300;
    // a jump (a resync, a test) announces only the lowest threshold it crossed
    const jumped = s => { const hit = warns.filter(w => s <= w && !passed.has(w)); hit.slice(0, -1).forEach(w => passed.add(w)); };
    function paint() {
      const raw = secs();
      const s = timed ? Math.ceil(raw - 1e-6) : Math.floor(raw);
      if (timed) {
        // the hidden clock unhides once at 5:00 (Tests 4.3)
        if (s <= 300 && !unhid && !paused) { unhid = true; if (hidden && o.unhide !== false) hide(false); }
        jumped(s);
        for (const w of warns) {
          if (s <= w && !passed.has(w)) {
            passed.add(w);
            const text = w >= 60 && w % 60 === 0 ? `${plural(w / 60, 'minute')} left` : `${w} seconds left`;
            toast(text, { ms: 6000 });
            if (o.onWarn) o.onWarn(w, text);
            if (w === 60 && !still()) { box.classList.remove('t-pulse'); void box.offsetWidth; box.classList.add('t-pulse'); }
          }
        }
        box.classList.toggle('t-low', s <= 300);
        box.classList.toggle('t-last', s <= 60);
        if (s <= 0 && !ended && !paused) { ended = true; if (o.onEnd) setTimeout(() => o.onEnd(), 0); }
      }
      const txt = hidden ? '–:––' : mmss(s);
      if (txt !== last) {
        digits.textContent = txt; last = txt;
        digits.setAttribute('aria-label', hidden ? 'Timer hidden' : `${txt} ${timed ? 'left' : 'elapsed'}`);
      }
      box.classList.toggle('t-hidden', hidden);
      box.classList.toggle('t-paused', paused);
      // the Hide button is rebuilt only when it flips, not on every 250 ms paint
      if (hideB.dataset.on !== String(hidden)) {
        hideB.dataset.on = String(hidden);
        hideB.setAttribute('aria-pressed', String(hidden));
        hideB.replaceChildren(icon(hidden ? 'eyeoff' : 'eye', 16), h('span', { class: 't-hide-l', text: hidden ? (o.showLabel || 'Show') : 'Hide' }));
        hideB.setAttribute('aria-label', hidden ? 'Show the timer' : 'Hide the timer');
      }
      deltaEl.hidden = hidden || !deltaText;
    }
    function hide(on) {
      hidden = !!on;
      if (o.hideKey) ls.set(o.hideKey, hidden);
      last = null;
      paint();
      if (o.onHide) o.onHide(hidden);
    }
    function start() { clearInterval(iv); iv = setInterval(paint, 250); paint(); }
    start();
    return {
      el: box,
      get left() { return timed ? secs() : null; },
      get elapsed() { return timed ? null : secs(); },
      get paused() { return paused; },
      get hidden() { return hidden; },
      get timed() { return timed; },
      set(p = {}) {
        if (timed && Number.isFinite(p.secondsLeft)) { base = +p.secondsLeft; added = 0; }
        if (!timed && Number.isFinite(p.elapsed)) base = +p.elapsed;
        t0 = performance.now(); pausedAt = t0;
        if (timed && secs() > 0) ended = false;
        paint();
      },
      pause() { if (paused) return; paused = true; pausedAt = performance.now(); paint(); },
      resume() { if (!paused) return; t0 += performance.now() - pausedAt; paused = false; paint(); },
      hide,
      delta(text) { deltaText = text || ''; deltaEl.textContent = deltaText; paint(); },
      // P16: every added slot adds its own budget: "+1:05 for the repair" for 3 s, then the caption keeps the total
      add(sec, why) {
        if (!timed || !sec) return;
        added += sec; addedAll += sec;
        clearTimeout(flashT);
        extra.textContent = `+${mmss(sec)}${why ? ' for ' + why : ''}`;
        extra.hidden = false;
        flashT = setTimeout(() => { extra.textContent = `incl. +${mmss(addedAll)} added`; }, 3000);
        paint();
      },
      destroy() { clearInterval(iv); clearTimeout(flashT); },
    };
  }

  /* ------------------------------------------------------------ UI.saveQueue (Tests 4.9, X1) */
  // deltas, added up while queued (time away and the integrity counts too: two leaves before a send are two);
  // a list (the integrity timeline, ig) is joined; everything else is the latest value
  const SUM = new Set(['ms', 'ref_ms', 'away_ms', 'away_n', 'blur_ms', 'blur_n', 'copy_n', 'paste_n', 'fs_n']);
  function saveQueue(sid, send, o = {}) {
    const KEY = `satf.pending.${sid}`, SKEY = `satf.pendstate.${sid}`;
    const pid = Math.random().toString(36).slice(2, 10);
    let items = [];
    Object.entries(ls.get(KEY, {}) || {}).forEach(([qid, v]) => items.push({ kind: 'answer', qid, body: { value: v.value, made_left: v.made_left } }));
    (ls.get(SKEY, []) || []).forEach(x => { if (x && x.qid) items.push({ kind: 'state', qid: x.qid, body: x.body || {} }); });
    let busy = false, fails = 0, retryT = 0, slowT = 0, state = items.length ? 'waiting' : 'saved', dead = false;
    let hidMs = 0, hidAt = doc.hidden ? performance.now() : null, offMs = 0, offAt = navigator.onLine === false ? performance.now() : null;
    const subs = new Set(o.onStatus ? [o.onStatus] : []);
    const waiters = [];
    const onVis = () => {
      if (doc.hidden) hidAt = performance.now();
      else if (hidAt !== null) { hidMs += performance.now() - hidAt; hidAt = null; }
    };
    const onOff = () => { if (offAt === null) offAt = performance.now(); status(); };
    const onOn = () => { if (offAt !== null) { offMs += performance.now() - offAt; offAt = null; } fails = 0; flush(); };
    doc.addEventListener('visibilitychange', onVis);
    addEventListener('offline', onOff);
    addEventListener('online', onOn);

    function mirror() {
      const a = {};
      items.filter(x => x.kind === 'answer').forEach(x => { a[x.qid] = { value: x.body.value, made_left: x.body.made_left }; });
      if (Object.keys(a).length) ls.set(KEY, a); else ls.del(KEY);
      const s = items.filter(x => x.kind === 'state').map(x => ({ qid: x.qid, body: x.body }));
      if (s.length) ls.set(SKEY, s.slice(-200)); else ls.del(SKEY);
    }
    function stamps() {
      const t = performance.now();
      return { pid, el: o.el ? Math.round(o.el()) : null, hid: Math.round(hidMs + (hidAt !== null ? t - hidAt : 0)), off: Math.round(offMs + (offAt !== null ? t - offAt : 0)) };
    }
    const answers = () => items.filter(x => x.kind === 'answer').length;
    function status(s) {
      if (s) state = s;
      if (!items.length && !busy) state = 'saved';
      const n = answers();
      const waitingText = n ? `${plural(n, 'answer')} waiting` : 'changes waiting';
      const offline = navigator.onLine === false || state === 'offline';
      const text = state === 'saved' ? 'Saved' : state === 'saving' ? 'Saving…'
        : offline ? `Offline · ${waitingText}` : state === 'error' ? 'Couldn’t save' : items.length ? 'Saving…' : 'Saved';
      const info = { state: offline && state !== 'saved' ? 'offline' : state, n, size: items.length, text, retry: api.retry };
      subs.forEach(f => { try { f(info); } catch (_) {} });
      return info;
    }
    function push(kind, qid, body) {
      if (dead) return;
      if (kind === 'answer') {
        items = items.filter(x => !(x.kind === 'answer' && x.qid === qid && !x.flight));
        items.push({ kind, qid, body: Object.assign({}, body) });
      } else {
        const open = [...items].reverse().find(x => x.kind === 'state' && x.qid === qid && !x.flight);
        if (open) {
          for (const [k, v] of Object.entries(body || {})) open.body[k] = SUM.has(k) && typeof v === 'number' && typeof open.body[k] === 'number' ? open.body[k] + v
            : Array.isArray(v) && Array.isArray(open.body[k]) ? open.body[k].concat(v).slice(-20) : v;
        } else items.push({ kind, qid, body: Object.assign({}, body) });
      }
      mirror();
      flush();
    }
    async function flush() {
      if (busy || dead) return;
      if (!items.length) { status('saved'); waiters.splice(0).forEach(f => f()); return; }
      busy = true;
      clearTimeout(retryT);
      clearTimeout(slowT);
      slowT = setTimeout(() => { if (busy) status('saving'); }, 400);
      while (items.length && !dead) {
        const it = items[0];
        it.flight = true;
        try {
          await send(it, stamps());
          items.shift();
          fails = 0;
          mirror();
        } catch (e) {
          it.flight = false;
          const st = e && e.status;
          if (st === 409) { items.shift(); mirror(); if (o.onConflict) o.onConflict(e, it); continue; }
          if (st >= 400 && st < 500 && st !== 408 && st !== 429) { items.shift(); mirror(); if (o.onDrop) o.onDrop(e, it); continue; }
          fails++;
          busy = false;
          clearTimeout(slowT);
          status(!st || e.offline ? 'offline' : 'error');
          retryT = setTimeout(flush, [1, 2, 5, 10][Math.min(fails - 1, 3)] * 1000);
          return;
        }
      }
      busy = false;
      clearTimeout(slowT);
      status('saved');
      waiters.splice(0).forEach(f => f());
    }
    const api = {
      pid,
      answer(qid, value, made_left) { push('answer', qid, { value, made_left: made_left ?? null }); },
      state(qid, patch) { if (patch && Object.keys(patch).length) push('state', qid, patch); },
      push,
      flush,
      retry() { fails = 0; flush(); },
      wait() { return items.length ? new Promise(r => { waiters.push(r); flush(); }) : Promise.resolve(); },
      stamps,
      get size() { return items.length; },
      get answers() { return answers(); },
      get status() { return status(); },
      pendingFor(qid) { const a = items.find(x => x.kind === 'answer' && x.qid === qid); return a ? a.body.value : undefined; },
      onStatus(f) { subs.add(f); f(status()); return () => subs.delete(f); },
      destroy() {
        dead = true;
        clearTimeout(retryT); clearTimeout(slowT);
        doc.removeEventListener('visibilitychange', onVis);
        removeEventListener('offline', onOff);
        removeEventListener('online', onOn);
      },
    };
    if (items.length) setTimeout(flush, 0);
    return api;
  }

  /* ------------------------------------------------------------ cells: counts and words */
  const answeredish = s => !['unanswered', 'skipped', 'future', 'not_reached', 'blank'].includes(s);
  const overBudget = (c, pace) => !!c.ms && c.ms > (c.budget_ms || pace || 95000);
  function tally(cells) {
    const t = { total: cells.length, answered: 0, unanswered: 0, skipped: 0, flag: 0, note: 0, guess: 0, right: 0, wrong: 0, served: 0, by: {} };
    cells.forEach(c => {
      if (c.status === 'future') return;
      t.served++;
      if (c.status === 'voided') { t.by.voided = (t.by.voided || 0) + 1; return; }     // P25: counted as neither
      if (c.status === 'skipped') t.skipped++;
      else if (answeredish(c.status)) t.answered++;
      else t.unanswered++;
      if (c.flag) t.flag++;
      if (c.note) t.note++;
      if (c.conf === 'guess') t.guess++;
      if (c.status === 'correct' || c.status === 'repaired') t.right++;
      if (c.status === 'incorrect') t.wrong++;
      t.by[c.status] = (t.by[c.status] || 0) + 1;
    });
    return t;
  }
  const CONF = { sure: 'S', unsure: 'U', guess: 'G' };
  // the running counts ("2 right · 3 in a row"), a span each, so a count that changes on screen rolls its
  // digits (UI.roll); the first paint and a count that just appeared are plain text. lead: the set's name first
  function paintCounts(el, bits, lead) {
    const was = el._cnt || new Map(), now = new Map(), rolls = [], lit = [];
    const put = (e, t) => { if (e.textContent !== t) e.textContent = t; };
    bits.forEach(([n, word, ic], i) => {
      let b = was.get(word);
      if (!b) { b = h('span', {}, h('span'), h('span', { class: 'rn-cnt-i' }), h('span', { text: String(n) }), ` ${word}`); b._num = b.children[2]; b._ic = b.children[1]; }
      else if (b._n !== n) rolls.push([b._num, String(n)]);
      // ic: [name, burst] -- the flame from 3 in a row; burst at 3, 5 and 10 (a rise, never the first paint)
      const want = ic ? ic[0] : '';
      if (b._icName !== want) { b._ic.replaceChildren(want ? icon(want, 14) : ''); b._icName = want; }
      b.classList.toggle('rn-streak', !!want);
      if (ic && ic[1] && was.has(word) && b._n !== n && n > b._n) lit.push(b);
      b._n = n;
      put(b.children[0], i || lead ? ' · ' : '');
      now.set(word, b);
    });
    const kids = [...now.values()];
    if (lead) { el._lead = el._lead || h('span'); put(el._lead, lead); kids.unshift(el._lead); }
    if (kids.length !== el.children.length || kids.some((k, i) => el.children[i] !== k)) el.replaceChildren(...kids);
    el._cnt = now;
    rolls.forEach(([f, t]) => (UI.roll ? UI.roll(f, t) : put(f, t)));
    lit.forEach(b => { if (UI.fx) { UI.fx.flame(b._ic); UI.fx.pop(b._ic); } });
  }
  function cellLabel(c, i, exam) {
    const st = (UI.STATES && UI.STATES[c.status]) || {};
    const bits = [`Question ${c.n ?? i + 1}`];
    if (exam) bits.push(c.status === 'answered' ? 'answered' : 'unanswered');
    else if (c.status === 'future') bits.push('not served yet');
    else bits.push((st.label || c.status || '').toLowerCase());
    if (c.flag) bits.push(exam ? 'marked for review' : 'marked');
    if (c.note) bits.push('has note');
    if (c.conf && CONF[c.conf]) bits.push(c.conf);
    if (c.tier) bits.push(`${c.tier}${c.level ? ' level ' + c.level : ''}`);
    return bits.join(', ');
  }
  function glyphOf(topic) {
    if (!topic || !UI.glyph) return null;
    const g = UI.glyph(topic);
    if (g instanceof Node) return g;
    if (typeof g === 'string') { const s = h('span', { html: g }); return s.firstElementChild || s; }
    return null;
  }
  const topicName = c => {
    const t = UI.TOPIC && UI.TOPIC[c.topic];
    return (t && (t.short || t.name)) || c.topic_name || (c.topic && UI.topicName ? UI.topicName(c.topic) : c.topic) || 'Other';
  };
  // arrows move across a cell grid, Home and End jump; the columns are read from the layout
  function gridKeys(grid) {
    grid.addEventListener('keydown', e => {
      const cells = [...grid.querySelectorAll('.cell:not([data-filtered]):not(:disabled)')];
      const i = cells.indexOf(doc.activeElement);
      if (i < 0) return;
      const cols = Math.max(1, getComputedStyle(grid).gridTemplateColumns.split(' ').filter(Boolean).length);
      const j = { ArrowRight: i + 1, ArrowLeft: i - 1, ArrowDown: i + cols, ArrowUp: i - cols, Home: 0, End: cells.length - 1 }[e.key];
      if (j === undefined) return;
      e.preventDefault();
      e.stopPropagation();
      const nx = cells[Math.max(0, Math.min(cells.length - 1, j))];
      cells.forEach(c => { c.tabIndex = c === nx ? 0 : -1; });
      nx.focus();
    });
  }
  function roving(grid, current) {
    const cells = [...grid.querySelectorAll('.cell:not([data-filtered]):not(:disabled)')];
    const at = cells.find(c => c.dataset.i === String(current)) || cells[0];
    grid.querySelectorAll('.cell').forEach(c => { c.tabIndex = c === at ? 0 : -1; });
  }

  /* ------------------------------------------------------------ UI.navigator (QBank 2.8, Tests 4.4, P20, X5) */
  const VIEWS = { status: 'Status', difficulty: 'Difficulty', skill: 'Skill', time: 'Time', confidence: 'Confidence', traps: 'Traps' };
  function navPanel(host, cells, o = {}) {
    const exam = o.mode === 'exam';
    const end = !!o.end;
    let list = cells.slice();
    let current = o.current ?? list.findIndex(c => c.current);
    let view = o.view || 'status';
    const pressed = new Set();
    let examFilter = 'all';
    const views = (o.views || (exam ? ['status'] : ['status', 'difficulty', 'skill', 'time', 'confidence', 'traps'])).filter(v => VIEWS[v]);
    const tid = uid('nav');
    const el = h('div', { class: 'navp' + (exam ? ' exam' : ''), role: 'group', 'aria-labelledby': tid });
    const head = h('div', { class: 'navp-head' }, h('h2', { class: 'navp-title', id: tid, text: o.title || 'Questions' }));
    if (o.onClose) head.append(h('button', { type: 'button', class: 'x', 'aria-label': 'Close', onclick: () => o.onClose() }, icon('x', 18)));
    el.append(head);
    let seg = null;
    if (views.length > 1 && UI.seg) {
      seg = UI.seg(null, views.map(v => ({ value: v, label: VIEWS[v] })), { value: view, label: 'View', onChange: v => { view = v; pressed.clear(); draw(); } });
      el.append(h('div', { class: 'navp-views' }, seg.el));
    }
    const filterRow = h('div', { class: 'navp-filters' });
    const legendRow = h('div', { class: 'navp-legend' });
    const grid = h('div', { class: 'cell-grid navp-grid', role: 'grid', 'aria-label': 'Questions' });
    const foot = h('div', { class: 'navp-foot' });
    el.append(legendRow, filterRow, grid, foot);
    grid.addEventListener('click', e => {
      const b = e.target.closest('.cell');
      if (!b || b.disabled || b.hasAttribute('data-filtered')) return;
      if (o.onPick) o.onPick(+b.dataset.i);
    });
    gridKeys(grid);

    const trapOf = c => (c.trap && (c.trap.label || c.trap)) || null;
    const preds = {
      flag: c => !!c.flag, note: c => !!c.note, over: c => overBudget(c, o.pace_ms),
      answered: c => answeredish(c.status) && c.status !== 'future',
    };
    function match(c) {
      if (c.status === 'future') return !pressed.size && examFilter === 'all';
      if (exam) {
        if (examFilter === 'unanswered' && c.status === 'answered') return false;
        if (examFilter === 'review' && !c.flag) return false;
        if (examFilter === 'guess' && c.conf !== 'guess') return false;
      }
      for (const k of pressed) {
        const [kind, val] = k.includes(':') ? k.split(/:(.+)/) : [null, k];
        if (kind === 'topic') { if (c.topic !== val) return false; }
        else if (kind === 'conf') { if ((c.conf || 'none') !== val) return false; }
        else if (kind === 'trap') { if (trapOf(c) !== val) return false; }
        else if (kind === 'tier') { if (c.tier !== val) return false; }
        else if (preds[val]) { if (!preds[val](c)) return false; }
        else if (c.status !== val) return false;
      }
      return true;
    }
    const toggle = k => { pressed.has(k) ? pressed.delete(k) : pressed.add(k); draw(); };
    function chip(key, label, n, extra) {
      const b = h('button', { type: 'button', class: 'navp-chip', 'aria-pressed': String(pressed.has(key)), disabled: n === 0 ? true : null },
        extra || null, h('span', { text: label }), n !== undefined && n !== null ? h('b', { text: fmtN(n) }) : null);
      b.addEventListener('click', () => toggle(key));
      return h('li', {}, b);
    }
    function legend() {
      legendRow.replaceChildren();
      filterRow.replaceChildren();
      const t = tally(list);
      if (exam) {
        if (UI.legend) UI.legend(legendRow, ['current', 'answered', { key: 'unanswered', label: 'Unanswered' }, { key: 'flag', label: 'For review' }],
          { answered: t.answered, unanswered: t.unanswered, flag: t.flag }, { label: 'Legend' });
        const opts = [{ value: 'all', label: 'All' }, { value: 'unanswered', label: 'Unanswered', n: t.unanswered }, { value: 'review', label: 'For review', n: t.flag }];
        if (o.confidence) opts.push({ value: 'guess', label: 'Guesses', n: t.guess });
        const ch = h('div', { class: 'choices', role: 'group', 'aria-label': 'Show' });
        opts.forEach(x => {
          const b = h('button', { type: 'button', 'aria-pressed': String(examFilter === x.value) }, x.label, x.n !== undefined ? h('span', { class: 'n', text: ` ${x.n}` }) : null);
          b.addEventListener('click', () => { examFilter = x.value; draw(); });
          ch.append(b);
        });
        filterRow.append(ch);
        if (view === 'time') legendRow.append(h('p', { class: 'meta', text: timeLine(list) }));
        return;
      }
      const row = h('ul', { class: 'legend navp-chips', 'aria-label': 'Filter' });
      const note = (cls, ...kids) => h('li', { class: cls }, ...kids);
      const sw = key => (UI.cell ? h('i', Object.assign({ class: 'sw', 'aria-hidden': 'true' }, swatchAttrs(key))) : null);
      if (view === 'status') {
        const keys = end ? ['answered', 'unanswered', 'skipped'] : ['unanswered', 'correct', 'incorrect', 'mixed', 'repaired', 'skipped', 'voided'];
        keys.forEach(k => { const n = k === 'answered' ? t.answered : t.by[k] || 0; if (n || ['unanswered', 'correct', 'incorrect', 'answered'].includes(k)) row.append(chip(k, stateLabel(k), n, sw(k))); });
        row.append(chip('flag', 'Marked', t.flag, sw('flag')), chip('note', 'Has note', t.note, sw('note')));
        row.append(note('navp-cur', sw('current'), 'Current'));
      } else if (view === 'difficulty') {
        let measured = 0;
        ['easy', 'medium', 'hard'].forEach(k => {
          const n = list.filter(c => c.tier === k && c.status !== 'future').length;
          row.append(chip('tier:' + k, stateLabel(k), n, sw(k)));
        });
        list.forEach(c => { if (c.level && c.status !== 'future') measured++; });
        row.append(note('meta', `measured ${measured}`));
      } else if (view === 'skill') {
        const by = new Map();
        list.forEach(c => { if (c.status !== 'future' && c.topic) by.set(c.topic, (by.get(c.topic) || 0) + 1); });
        by.forEach((n, tp) => row.append(chip('topic:' + tp, topicName({ topic: tp, topic_name: (list.find(c => c.topic === tp) || {}).topic_name }), n, glyphOf(tp))));
      } else if (view === 'time') {
        const n = list.filter(c => overBudget(c, o.pace_ms)).length;
        row.append(chip('over', 'Over budget', n, sw('over')), note('meta', timeLine(list)));
      } else if (view === 'confidence') {
        [['sure', 'Sure'], ['unsure', 'Unsure'], ['guess', 'Guess'], ['none', 'Unrated']].forEach(([k, lab]) =>
          row.append(chip('conf:' + k, lab, list.filter(c => c.status !== 'future' && answeredish(c.status) && (c.conf || 'none') === k).length, h('span', { class: 'navp-corner', text: CONF[k] || '·' }))));
        const sureMiss = list.filter(c => c.conf === 'sure' && c.status === 'incorrect').length;
        row.append(note('meta', plural(sureMiss, 'confident miss', 'confident misses')));
      } else if (view === 'traps') {
        const by = new Map();
        list.forEach(c => { const tr = trapOf(c); if (tr) by.set(tr, (by.get(tr) || 0) + 1); });
        if (!by.size) row.append(note('meta', 'No named mistakes in this set yet'));
        by.forEach((n, lab) => row.append(chip('trap:' + lab, lab, n, sw('open'))));
      }
      if (pressed.size) row.append(note('', h('button', { type: 'button', class: 'navp-clear', text: 'Clear', onclick: () => { pressed.clear(); draw(); } })));
      legendRow.append(row);
    }
    function draw() {
      legend();
      grid.dataset.colour = view === 'difficulty' ? 'difficulty' : '';
      if (view !== 'difficulty') grid.removeAttribute('data-colour');
      grid.classList.toggle('timed', view === 'time');
      grid.replaceChildren(...list.map((c, i) => cellEl(c, i)));
      roving(grid, current);
      footer();
    }
    function cellEl(c, i) {
      const ok = match(c);
      const opts = {
        flag: c.flag || null, note: c.note || null, saved: c.saved || null, current: i === current,
        tier: view === 'difficulty' ? c.tier : null, level: view === 'difficulty' ? c.level : null,
        over: view === 'time' && (exam ? c.ms > 2 * (c.budget_ms || o.pace_ms || 95000) : overBudget(c, o.pace_ms)) ? true : null,
        open: view === 'traps' && trapOf(c) ? true : null,
        filtered: ok ? null : true, label: cellLabel(c, i, exam),
      };
      const b = UI.cell ? UI.cell(c.status || 'unanswered', c.n ?? i + 1, opts)
        : h('button', { type: 'button', class: 'cell', 'data-status': c.status, 'aria-label': opts.label }, h('span', { class: 'n', text: c.n ?? i + 1 }));
      b.dataset.i = i;
      if (c.status === 'future') { b.disabled = true; b.title = `Comes after question ${i}`; }
      if (view === 'time' && c.ms) b.append(h('span', { class: 'c-sub', text: msx(c.ms), 'aria-hidden': 'true' }));
      if (view === 'skill' && c.topic) { const g = glyphOf(c.topic); if (g) { g.classList.add('c-glyph'); b.append(g); } }
      if (view === 'confidence' && c.conf && CONF[c.conf]) {
        b.append(h('span', { class: 'c-corner', text: CONF[c.conf], 'aria-hidden': 'true' }));
        if (c.conf === 'sure' && c.status === 'incorrect') b.dataset.over = '';
      }
      return b;
    }
    function footer() {
      foot.replaceChildren();
      const t = tally(list);
      if (exam) {
        const q = queueOf(list, ['unanswered', 'flag']);
        if (o.onGo && q.length) foot.append(h('button', { type: 'button', class: 'pill sm', onclick: () => o.onGo(q) }, `Go through ${q.length}`));
        if (o.onReview) foot.append(h('button', { type: 'button', class: 'quiet', onclick: () => o.onReview() }, 'Go to review page →'));
        return;
      }
      foot.append(h('p', { class: 'meta navp-sum', text: [`${t.answered} answered`, t.skipped ? `${t.skipped} skipped` : null, `${t.flag} marked`].filter(Boolean).join(' · ') }));
      const acts = h('div', { class: 'navp-acts' });
      const shown = list.map((c, i) => ({ c, i })).filter(x => match(x.c) && x.c.status !== 'future');
      if (pressed.size && o.onTwins && shown.length && !(end && !o.finished)) acts.append(h('button', { type: 'button', class: 'btn sm', onclick: () => o.onTwins(shown.map(x => x.i)) }, `Twins of these (${shown.length})`));
      const trapKey = [...pressed].find(k => k.startsWith('trap:'));
      if (trapKey && o.onFix) acts.append(h('button', { type: 'button', class: 'btn sm', onclick: () => o.onFix(trapKey.slice(5), shown.map(x => x.i)) }, 'Fix these'));
      if (o.onFinish) acts.append(h('button', { type: 'button', class: 'pill sm', onclick: () => o.onFinish() }, o.finishLabel || (end ? 'Review & finish' : 'Finish set')));
      foot.append(acts);
    }
    draw();
    if (host) host.append(el);
    return {
      el,
      update(c, cur) { list = c.slice(); if (cur !== undefined) current = cur; draw(); },
      get view() { return view; },
      set view(v) { if (VIEWS[v]) { view = v; if (seg) seg.set(v, true); draw(); } },
      focus() { const b = grid.querySelector('.cell[tabindex="0"]'); if (b) b.focus({ preventScroll: true }); },
    };
  }
  function stateLabel(k) { return ((UI.STATES && UI.STATES[k]) || {}).label || k[0].toUpperCase() + k.slice(1); }
  function swatchAttrs(key) {
    const s = (UI.STATES && UI.STATES[key]) || {};
    if (s.overlay) return { [s.overlay === 'current' ? 'data-current' : `data-${s.overlay}`]: '' };
    if (s.tier) return { 'data-tier': s.tier };
    return { 'data-status': key };
  }
  function timeLine(list) {
    const done = list.filter(c => c.ms && c.status !== 'future');
    const over = done.filter(c => overBudget(c)).length;
    const avg = done.length ? done.reduce((a, c) => a + c.ms, 0) / done.length : 0;
    return `Over budget: ${over} · average ${msx(avg)}`;
  }
  // X5's order: unanswered by position, then marked, then guesses
  function queueOf(list, kinds) {
    const out = [];
    const add = i => { if (!out.includes(i)) out.push(i); };
    if (kinds.includes('unanswered')) list.forEach((c, i) => { if (c.status === 'unanswered' || c.status === 'skipped') add(i); });
    if (kinds.includes('flag')) list.forEach((c, i) => { if (c.flag) add(i); });
    if (kinds.includes('guess')) list.forEach((c, i) => { if (c.conf === 'guess') add(i); });
    return out;
  }

  /* ------------------------------------------------------------ UI.checkYourWork (QBank 2.7, Tests 4.5, P20, X3, X5) */
  function checkYourWork(host, cells, o = {}) {
    const exam = o.mode === 'exam';
    let list = cells.slice();
    let show = 'status';
    let tileFilter = null;
    const qKinds = new Set(o.queue || ['unanswered', 'flag']);
    let order = o.order || 'position';
    let saving = o.saving || null;
    const el = h('section', { class: 'cyw', id: o.id || null, 'aria-labelledby': uid('cyw') });
    const h1 = h('h1', { class: 'h1 cyw-h', id: el.getAttribute('aria-labelledby'), text: o.title || 'Check your work' });
    const meta = h('p', { class: 'meta cyw-meta' });
    const lead = h('p', { class: 'cyw-lead', text: o.lead || (exam ? 'Select a question to go back to it. Once you move on, you can’t come back to this module.' : 'Select a question to go back to it. Skipped and unanswered questions can still be answered before you finish.') });
    const tiles = h('div', { class: 'stats cyw-tiles' });
    const qrow = h('div', { class: 'cyw-queue' });
    const showRow = h('div', { class: 'cyw-show' });
    const grid = h('div', { class: 'cell-grid cyw-grid', role: 'grid', 'aria-label': 'Questions' });
    const lines = h('div', { class: 'cyw-lines', 'aria-live': 'polite' });
    const foot = h('div', { class: 'cyw-foot' });
    el.append(h1, meta, lead, tiles, qrow, showRow, grid, lines);
    if (o.foot !== false) el.append(foot);
    grid.addEventListener('click', e => {
      const b = e.target.closest('.cell');
      if (b && !b.disabled && !b.hasAttribute('data-filtered') && o.onPick) o.onPick(+b.dataset.i);
    });
    gridKeys(grid);

    // Show: Status / Time
    if (UI.seg) {
      const sg = UI.seg(null, [{ value: 'status', label: 'Status' }, { value: 'time', label: 'Time' }], { value: show, label: 'Show', onChange: v => { show = v; draw(); } });
      showRow.append(h('span', { class: 'k', text: 'Show' }), sg.el);
    }
    const pace = () => o.pace_ms || 95000;
    const tileDefs = () => {
      const t = tally(list);
      const d = exam
        ? [['answered', 'Answered', t.answered], ['unanswered', 'Unanswered', t.unanswered], ['flag', 'For review', t.flag]]
        : [['answered', 'Answered', t.answered], ['unanswered', 'Unanswered', t.unanswered], ['skipped', 'Skipped', t.skipped], ['flag', 'Marked', t.flag]];
      if (o.confidence) d.push(['guess', 'Guesses', t.guess]);
      return d.filter(([k, , n]) => n > 0 || k === 'answered');
    };
    const inTile = (c, k) => k === 'answered' ? answeredish(c.status) && c.status !== 'future'
      : k === 'unanswered' ? c.status === 'unanswered' || (exam && c.status === 'skipped')
      : k === 'skipped' ? c.status === 'skipped' : k === 'flag' ? !!c.flag : k === 'guess' ? c.conf === 'guess' : true;
    function queueList() {
      const kinds = [...qKinds];
      let q = queueOf(list, kinds);
      if (order === 'value' && o.value) q = q.slice().sort((a, b) => (o.value(b) || 0) - (o.value(a) || 0));
      return q;
    }
    function draw() {
      const t = tally(list);
      // the time once: in the test window the header clock shows it (it read 34:31, 34:33 and 34:33 on one screen)
      meta.textContent = [o.meta, !exam && o.left !== null && o.left !== undefined && o.timed !== false ? `${mmssLeft(o.left)} left` : null].filter(Boolean).join(' · ');
      tiles.style.setProperty('--cols', String(tileDefs().length));
      tiles.replaceChildren(...tileDefs().map(([k, label, n]) => {
        const b = h('button', { type: 'button', class: 'stat', 'aria-pressed': String(tileFilter === k), 'data-tile': k },
          h('span', { class: 'stat-k', text: label }), h('span', { class: 'stat-v', text: fmtN(n) }));
        b.addEventListener('click', () => { tileFilter = tileFilter === k ? null : k; draw(); });
        return b;
      }));
      // X5: one queue, in the order that earns most
      qrow.replaceChildren();
      const counts = { unanswered: t.unanswered + (exam ? 0 : t.skipped), flag: t.flag, guess: t.guess };
      if (o.onGo && (counts.unanswered || counts.flag || (o.confidence && counts.guess))) {
        const kinds = [['unanswered', 'Unanswered'], ['flag', exam ? 'For review' : 'Marked']];
        if (o.confidence) kinds.push(['guess', 'Guesses']);
        const chips = h('div', { class: 'choices cyw-qchips', role: 'group', 'aria-label': 'Go through' });
        kinds.forEach(([k, label]) => {
          const b = h('button', { type: 'button', 'aria-pressed': String(qKinds.has(k)), disabled: counts[k] ? null : true }, label, h('span', { class: 'n', text: ` ${counts[k]}` }));
          b.addEventListener('click', () => { qKinds.has(k) ? qKinds.delete(k) : qKinds.add(k); draw(); });
          chips.append(b);
        });
        const q = queueList();
        const go = h('button', { type: 'button', class: 'pill cyw-go', disabled: q.length ? null : true, title: 'Enter' }, `Go through ${q.length}`);
        go.addEventListener('click', () => { const l = queueList(); if (l.length) o.onGo(l); });
        qrow.append(chips, go);
        if (o.training && o.value && UI.seg) {
          const og = UI.seg(null, [{ value: 'position', label: 'By position' }, { value: 'value', label: 'Best value first' }], { value: order, label: 'Order', onChange: v => { order = v; draw(); } });
          qrow.append(h('span', { class: 'cyw-order' }, h('span', { class: 'k', text: 'Order' }), og.el));
        }
      }
      grid.classList.toggle('timed', show === 'time');
      grid.replaceChildren(...list.map((c, i) => {
        const opts = { flag: c.flag || null, note: c.note || null, filtered: tileFilter && !inTile(c, tileFilter) ? true : null, label: cellLabel(c, i, exam),
          over: show === 'time' && c.ms > 2 * (c.budget_ms || pace()) ? true : null };
        const b = UI.cell ? UI.cell(c.status || 'unanswered', c.n ?? i + 1, opts) : h('button', { type: 'button', class: 'cell', 'aria-label': opts.label }, c.n ?? i + 1);
        b.dataset.i = i;
        if (c.status === 'future') b.disabled = true;
        if (show === 'time') b.append(h('span', { class: 'c-sub', text: c.ms ? msx(c.ms) : '0:00', 'aria-hidden': 'true' }));
        return b;
      }));
      roving(grid, list.findIndex(c => c.current));
      // the lines, each only when it applies (P20's order; Tests 4.5)
      lines.replaceChildren();
      if (show === 'time') lines.append(h('p', { class: 'meta', text: `Pace is ${msx(pace())} a question${exam ? ' · a ring is over twice that' : ''}` }));
      const blanks = list.map((c, i) => ({ c, i })).filter(x => x.c.status === 'unanswered' || x.c.status === 'skipped');
      if (blanks.length) {
        // the same counts as the tiles: practice keeps Skipped apart, the test window counts it as Unanswered
        const sk = exam ? 0 : blanks.filter(x => x.c.status === 'skipped').length, un = blanks.length - sk;
        const what = [un ? `${plural(un, 'question')} unanswered` : null, sk ? `${sk} skipped` : null].filter(Boolean).join(' and ');
        const text = exam
          ? `${what}. A blank is marked wrong, and a wrong answer costs no more than a blank, so guess before you move on.`
          : `${what}. A blank scores the same as a wrong answer: put your best guess on each.`;
        lines.append(line(text, o.triage !== false ? blanks.slice(0, 12).map(x => x.i) : []));
      }
      if (!exam && o.triage !== false) {
        const unsure = list.map((c, i) => ({ c, i })).filter(x => x.c.conf === 'unsure' && answeredish(x.c.status));
        if (o.end && unsure.length) lines.append(line(`${plural(unsure.length, 'answer')} marked Unsure: revisit them`, unsure.slice(0, 12).map(x => x.i)));
        const marked = list.map((c, i) => ({ c, i })).filter(x => x.c.flag);
        if (marked.length) lines.append(line(`${marked.length} marked for review`, marked.slice(0, 12).map(x => x.i)));
      }
      const todo = queueList().length || blanks.length;
      if (Number.isFinite(o.left) && o.timed !== false && (todo || !exam)) {
        const keep = o.training ? 180 : 0;
        const per = todo ? Math.max(0, (o.left - keep) / todo) : 0;
        lines.append(h('p', { class: 'cyw-pace', text: [`${mmssLeft(o.left)} left`, keep ? `keep ${mmss(keep)} for checking` : null, todo ? `about ${per >= 60 ? mmss(per) : Math.round(per) + ' s'} for each ${blanks.length ? 'unanswered question' : 'of these'}` : null].filter(Boolean).join(' · ') }));
      }
      if (saving && saving.size) {
        const offline = saving.state === 'offline';
        lines.append(h('p', { class: 'cyw-saving' },
          offline ? 'You’re offline. Your answers are kept on this device and sent when you reconnect.' : `${plural(saving.n || saving.size, 'answer')} ${saving.n === 1 || saving.size === 1 ? 'is' : 'are'} still saving`,
          saving.retry && !offline ? h('button', { type: 'button', class: 'quiet', text: 'Retry', onclick: () => saving.retry() }) : null));
      }
      // the footer: the save status, Back to question N, the move-on pill
      foot.replaceChildren();
      const stat = h('p', { class: 'cyw-status', text: saving ? saving.text || '' : '' });
      const acts = h('div', { class: 'cyw-acts' });
      if (o.onBack) acts.append(h('button', { type: 'button', class: 'quiet', onclick: () => o.onBack() }, o.backLabel || 'Back to questions'));
      if (o.onFinish) {
        const blocked = saving && saving.size && saving.state !== 'offline' && !o.ackSaving;
        const b = h('button', { type: 'button', class: 'pill cyw-finish', disabled: blocked ? true : null }, o.finishLabel || (exam ? 'Hand in' : 'Finish set'));
        b.addEventListener('click', () => o.onFinish());
        acts.append(b);
      }
      foot.append(stat, acts);
    }
    function line(text, goto) {
      const p = h('div', { class: 'cyw-line' }, h('p', { class: 'mistake', text }));
      if (goto && goto.length && o.onPick) p.append(h('div', { class: 'cyw-gos' }, goto.map(i => h('button', { type: 'button', class: 'btn sm', onclick: () => o.onPick(i) }, `Go to ${list[i].n ?? i + 1}`))));
      return p;
    }
    draw();
    if (host) host.append(el);
    return {
      el, foot,
      update(c, patch = {}) { if (c) list = c.slice(); Object.assign(o, patch); if ('saving' in patch) saving = patch.saving; draw(); },
      queue: queueList,
      focus() { const b = qrow.querySelector('.cyw-go:not(:disabled)') || tiles.querySelector('button'); if (b) b.focus({ preventScroll: true }); },
    };
  }

  /* ------------------------------------------------------------ UI.annotate (QBank 2.5, Tests 4.8, X9)
     Marks are {addr, start, end, style, note}: offsets into the text of the [data-addr] node
     ('s' the stem, 't:r:c' a table cell, 'o:i' an option). A node with math or a figure
     in it takes a whole-node mark (start = end = 0). The text is never rewritten, so a
     render only wraps ranges in <mark class="hl">; unwrap puts the text back. */
  const HL = [
    ['ask', 'Asked for', 'Box: what the question asks for'], ['given', 'Given', 'Highlight: what you are given'],
    ['ignore', 'Ignore', 'Strike: information that doesn’t matter'], ['strong', 'Strong', 'Strong highlight'],
    ['under', 'Underline', 'Underline'], ['dashed', 'Dashed', 'Dashed underline'], ['dotted', 'Dotted', 'Dotted underline'],
  ];
  const HL_IDS = new Set(HL.map(x => x[0]));
  function annotate(host, marks = [], o = {}) {
    const clean = m => ({ addr: String(m.addr || 's'), start: Math.max(0, +m.start || 0), end: Math.max(0, +m.end || 0),
      style: HL_IDS.has(m.style) ? m.style : 'given', note: String(m.note || '').slice(0, 500) });
    let list = (marks || []).map(clean).filter(m => m.end > m.start || (m.start === 0 && m.end === 0));
    let editable = !!o.editable, dead = false, bar = null, pop = null, selT = 0;
    const node = addr => [...host.querySelectorAll('[data-addr]')].find(e => e.dataset.addr === addr) || null;
    const whole = el => !!(el && el.querySelector('.katex, svg, img, math'));
    const addrOf = n => { const e = n && (n.nodeType === 3 ? n.parentElement : n); const a = e && e.closest && e.closest('[data-addr]'); return a && host.contains(a) ? a : null; };
    const offsetIn = (el, n, off) => { const r = doc.createRange(); r.setStart(el, 0); r.setEnd(n, off); return r.toString().length; };
    function unwrap() {
      const touched = new Set();
      host.querySelectorAll('mark.hl').forEach(m => { touched.add(m.parentNode); m.replaceWith(...m.childNodes); });
      touched.forEach(p => p && p.normalize && p.normalize());
      host.querySelectorAll('[data-hl]').forEach(e => { e.removeAttribute('data-hl'); e.removeAttribute('data-hl-note'); e.removeAttribute('data-k'); });
    }
    function wrap(el, m, k) {
      if (m.start === 0 && m.end === 0) { el.dataset.hl = m.style; el.dataset.k = k; if (m.note) el.dataset.hlNote = ''; return; }
      const w = doc.createTreeWalker(el, NodeFilter.SHOW_TEXT);
      const nodes = [];
      for (let t = w.nextNode(); t; t = w.nextNode()) nodes.push(t);
      let pos = 0;
      for (const tn of nodes) {
        const len = tn.data.length, a = pos;
        pos += len;
        if (pos <= m.start || a >= m.end) continue;
        const s0 = Math.max(0, m.start - a), e0 = Math.min(len, m.end - a);
        let t = tn;
        if (e0 < len) t.splitText(e0);
        if (s0 > 0) t = t.splitText(s0);
        const mk = h('mark', { class: `hl hl-${m.style}`, 'data-k': k, 'data-note': m.note ? '' : null, title: m.note || null });
        t.parentNode.insertBefore(mk, t);
        mk.append(t);
      }
    }
    function render() {
      if (dead) return;
      unwrap();
      list.forEach((m, k) => { const el = node(m.addr); if (el) wrap(el, m, k); });
      host.classList.toggle('annotating', editable);
    }
    // a new mark takes the characters it covers from older ones (one style per character)
    function carve(addr, s, e) {
      const out = [];
      list.forEach(m => {
        if (m.addr !== addr || m.end <= s || m.start >= e || (m.start === 0 && m.end === 0 && s !== 0)) { out.push(m); return; }
        if (m.start < s) out.push(Object.assign({}, m, { end: s }));
        if (m.end > e) out.push(Object.assign({}, m, { start: e }));
      });
      list = out;
    }
    function changed() { render(); if (o.onChange) o.onChange(list.map(m => Object.assign({}, m))); }
    function add(sel, style, note = '') {
      const m = sel.whole ? { addr: sel.addr, start: 0, end: 0, style, note } : { addr: sel.addr, start: sel.start, end: sel.end, style, note };
      if (sel.whole) list = list.filter(x => x.addr !== sel.addr); else carve(sel.addr, sel.start, sel.end);
      list.push(m);
      list.sort((a, b) => a.addr.localeCompare(b.addr) || a.start - b.start);
      changed();
      return list.indexOf(m);
    }
    function selInfo() {
      const sel = getSelection && getSelection();
      if (!sel || sel.isCollapsed || !sel.rangeCount) return null;
      const r = sel.getRangeAt(0);
      const el = addrOf(r.startContainer);
      if (!el) return null;
      if (whole(el)) return { el, addr: el.dataset.addr, start: 0, end: 0, whole: true, range: r };
      let endN = r.endContainer, endO = r.endOffset;
      if (!el.contains(endN)) { endN = el; endO = el.childNodes.length; }
      const start = offsetIn(el, r.startContainer, r.startOffset), end = offsetIn(el, endN, endO);
      if (end <= start) return null;
      return { el, addr: el.dataset.addr, start, end, range: r };
    }
    const overlaps = s => list.some(m => m.addr === s.addr && (s.whole || (m.start === 0 && m.end === 0) || (m.end > s.start && m.start < s.end)));
    function swatches(onPick, current) {
      return h('div', { class: 'hl-sw', role: 'group', 'aria-label': 'Mark style' }, HL.map(([id, label, tip]) => {
        const b = h('button', { type: 'button', class: `hl-b hl-b-${id}`, 'aria-label': label, title: tip, 'aria-pressed': current ? String(current === id) : null },
          h('span', { class: `hl-demo hl-${id}`, text: 'Ab', 'aria-hidden': 'true' }), h('span', { class: 'hl-l', text: label }));
        b.addEventListener('click', () => onPick(id));
        return b;
      }));
    }
    function closeBar() { if (bar) { const b = bar; bar = null; try { b.close(); } catch (_) {} } }
    function showBar(sel) {
      closeBar();
      if (!UI.pop) return;
      const content = h('div', { class: 'hl-bar-in' });
      content.addEventListener('pointerdown', e => { if (!e.target.closest('textarea, input')) e.preventDefault(); });   // the selection stays
      content.append(swatches(style => { add(sel, style); getSelection().removeAllRanges(); closeBar(); }));
      const acts = h('div', { class: 'hl-acts' },
        h('button', { type: 'button', class: 'btn sm', onclick: () => { const k = add(sel, 'given'); getSelection().removeAllRanges(); closeBar(); openMark(k); } }, icon('note', 16), 'Note'));
      if (overlaps(sel)) acts.append(h('button', { type: 'button', class: 'quiet sm', onclick: () => {
        if (sel.whole) list = list.filter(m => m.addr !== sel.addr); else carve(sel.addr, sel.start, sel.end);
        changed(); getSelection().removeAllRanges(); closeBar();
      } }, 'Remove'));
      content.append(acts);
      bar = UI.pop(sel.range, content, { anchored: true, focus: false, className: 'hl-bar', label: 'Highlights and notes', onClose: () => { bar = null; } });
    }
    function openMark(k, anchor) {
      const m = list[k];
      if (!m || !UI.pop) return;
      if (pop) { try { pop.close(); } catch (_) {} pop = null; }
      const at = anchor || host.querySelector(`[data-k="${k}"]`) || node(m.addr);
      const body = h('div', { class: 'hl-pop' });
      const paint = () => {
        body.replaceChildren();
        body.append(h('p', { class: m.note ? 'hl-note' : 'hl-note none', text: m.note || 'No note' }));
        if (!editable) return;
        const ta = h('textarea', { class: 'field hl-ta', rows: '3', maxlength: '500', 'aria-label': 'Note', hidden: true });
        ta.value = m.note;
        const cnt = UI.counter ? UI.counter(ta, 500) : null;
        const save = h('button', { type: 'button', class: 'btn sm', hidden: true, text: 'Save note' });
        const edit = h('button', { type: 'button', class: 'btn sm', text: m.note ? 'Edit note' : 'Add a note' });
        edit.addEventListener('click', () => { ta.hidden = false; save.hidden = false; edit.hidden = true; ta.focus(); });
        save.addEventListener('click', () => { m.note = ta.value.trim().slice(0, 500); changed(); paint(); });
        ta.addEventListener('keydown', e => { if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) save.click(); });
        body.append(ta, cnt, h('div', { class: 'hl-acts' }, edit, save));
        body.append(swatches(style => { m.style = style; changed(); paint(); }, m.style));
        body.append(h('div', { class: 'hl-acts' },
          h('button', { type: 'button', class: 'quiet sm', text: 'Remove', onclick: () => { list.splice(list.indexOf(m), 1); changed(); if (pop) pop.close(); } }),
          h('button', { type: 'button', class: 'quiet sm', text: 'Close', onclick: () => { if (pop) pop.close(); } })));
      };
      paint();
      pop = UI.pop(at, body, { label: 'Mark', className: 'hl-popover', onClose: () => { pop = null; } });
    }
    const onSel = () => {
      clearTimeout(selT);
      selT = setTimeout(() => {
        if (!editable || dead) return;
        const s = selInfo();
        if (s) showBar(s); else if (bar && !(doc.activeElement && bar.el && bar.el.contains(doc.activeElement))) closeBar();
      }, 160);
    };
    const onClick = e => {
      const mk = e.target.closest && e.target.closest('mark.hl, [data-hl]');
      if (!mk || !host.contains(mk)) return;
      if (!editable && !(o.readonly && list[+mk.dataset.k] && list[+mk.dataset.k].note)) return;
      const s = getSelection && getSelection();
      if (s && !s.isCollapsed) return;                      // a drag that made a selection is not a click on a mark
      e.preventDefault();
      e.stopPropagation();
      openMark(+mk.dataset.k, mk);
    };
    doc.addEventListener('selectionchange', onSel);
    host.addEventListener('click', onClick, true);
    render();
    return {
      el: host,
      marks: () => list.map(m => Object.assign({}, m)),
      notes: () => list.filter(m => m.note).map(m => Object.assign({}, m)),
      get count() { return list.length; },
      set(ms) { list = (ms || []).map(clean); render(); },
      render,
      get editable() { return editable; },
      set editable(v) { editable = !!v; if (!editable) closeBar(); render(); },
      closeBar,
      destroy() {
        dead = true;
        closeBar();
        if (pop) { try { pop.close(); } catch (_) {} }
        doc.removeEventListener('selectionchange', onSel);
        host.removeEventListener('click', onClick, true);
        unwrap();
        host.classList.remove('annotating');
      },
    };
  }
  annotate.STYLES = HL.map(([id, label]) => ({ id, label }));

  /* ------------------------------------------------------------ UI.scratch (X8): a pen layer and a typed box
     data {w, text, strokes: [{t: 'pen' | 'marker', p: [x, y, x, y, ...]}], typed}; w is the column
     width when drawn and text the text size, so the ink lines up again. At most 20 KB. */
  function rdp(pts, eps) {
    if (pts.length <= 4) return pts;
    const n = pts.length / 2, keep = new Uint8Array(n);
    keep[0] = keep[n - 1] = 1;
    const stack = [[0, n - 1]];
    while (stack.length) {
      const [a, b] = stack.pop();
      const ax = pts[a * 2], ay = pts[a * 2 + 1], bx = pts[b * 2], by = pts[b * 2 + 1];
      const dx = bx - ax, dy = by - ay, len = Math.hypot(dx, dy) || 1;
      let far = 0, at = -1;
      for (let i = a + 1; i < b; i++) {
        const d = Math.abs(dy * pts[i * 2] - dx * pts[i * 2 + 1] + bx * ay - by * ax) / len;
        if (d > far) { far = d; at = i; }
      }
      if (far > eps && at > 0) { keep[at] = 1; stack.push([a, at], [at, b]); }
    }
    const out = [];
    for (let i = 0; i < n; i++) if (keep[i]) out.push(Math.round(pts[i * 2] * 10) / 10, Math.round(pts[i * 2 + 1] * 10) / 10);
    return out;
  }
  rdp.__test = () => rdp([0, 0, 1, 0.2, 2, 0, 3, 0.1, 4, 0], 1).length === 4 && rdp([0, 0, 5, 5, 10, 0], 1).length === 6;
  const SCRATCH_MAX = 20000;
  function scratch(host, o = {}) {
    const d0 = o.data || {};
    let data = { w: +d0.w || 0, text: d0.text || doc.documentElement.dataset.text || 'normal', strokes: Array.isArray(d0.strokes) ? d0.strokes.slice() : [], typed: String(d0.typed || '') };
    let editable = !!o.editable, tool = 'pen', dead = false;
    const layer = h('div', { class: 'scratch', 'aria-hidden': 'true' });
    const canvas = h('canvas', { class: 'scratch-c' });
    layer.append(canvas);
    host.classList.add('has-scratch');
    host.append(layer);
    const ctx = canvas.getContext('2d');
    const bar = h('div', { class: 'scratch-bar', role: 'toolbar', 'aria-label': 'Scratch' });
    const tools = [['pen', 'Pen', 'pen'], ['marker', 'Marker', 'marker'], ['eraser', 'Eraser', 'erase']];
    const tb = tools.map(([id, label, ic]) => {
      const b = h('button', { type: 'button', class: 'tool', 'aria-pressed': String(tool === id), 'data-tool': id }, icon(ic, 18), h('span', { text: label }));
      b.addEventListener('click', () => { tool = id; tb.forEach(x => x.setAttribute('aria-pressed', String(x.dataset.tool === id))); });
      return b;
    });
    bar.append(...tb,
      h('button', { type: 'button', class: 'tool', onclick: () => { if (!data.strokes.length) return; data.strokes = []; draw(); save(); } }, icon('x', 18), h('span', { text: 'Clear' })),
      h('button', { type: 'button', class: 'tool scratch-done', onclick: () => { if (o.onDone) o.onDone(); } }, icon('check', 18), h('span', { text: 'Done' })));
    const ta = h('textarea', { class: 'field scratch-ta', rows: '3', maxlength: '1000', spellcheck: 'false', 'aria-label': 'Typed scratch' });
    ta.value = data.typed;
    const typedBox = h('div', { class: 'scratch-typed' }, h('label', { class: 'label', text: 'Typed scratch' }), ta, UI.counter ? UI.counter(ta, 1000) : null);
    let typedT = 0;
    ta.addEventListener('input', () => { clearTimeout(typedT); typedT = setTimeout(() => { data.typed = ta.value.slice(0, 1000); save(); }, 500); });
    const ink = () => getComputedStyle(host).getPropertyValue('--ink').trim() || '#3F3F3F';
    function size() {
      const w = host.clientWidth, hh = Math.max(host.scrollHeight, host.clientHeight);
      const dpr = Math.min(2, devicePixelRatio || 1);
      canvas.style.width = w + 'px'; canvas.style.height = hh + 'px';
      canvas.width = Math.round(w * dpr); canvas.height = Math.round(hh * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      draw();
    }
    function draw() {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      const k = data.w ? host.clientWidth / data.w : 1;
      const col = ink();
      data.strokes.forEach(s => {
        const p = s.p || [];
        if (p.length < 2) return;
        ctx.beginPath();
        ctx.lineCap = 'round'; ctx.lineJoin = 'round';
        ctx.strokeStyle = col;
        ctx.globalAlpha = s.t === 'marker' ? 0.28 : 1;
        ctx.lineWidth = s.t === 'marker' ? 12 : 2;
        ctx.moveTo(p[0] * k, p[1] * k);
        for (let i = 2; i < p.length; i += 2) ctx.lineTo(p[i] * k, p[i + 1] * k);
        if (p.length === 2) ctx.lineTo(p[0] * k + 0.1, p[1] * k);
        ctx.stroke();
      });
      ctx.globalAlpha = 1;
    }
    function payload() { return { w: data.w || host.clientWidth, text: data.text, strokes: data.strokes, typed: data.typed }; }
    function save() {
      let p = payload();
      let eps = 2;
      while (JSON.stringify(p).length > SCRATCH_MAX && eps <= 8) {
        data.strokes = data.strokes.map(s => Object.assign({}, s, { p: rdp(s.p, eps) }));
        p = payload();
        eps *= 2;
      }
      if (JSON.stringify(p).length > SCRATCH_MAX) { data.strokes.pop(); draw(); toast('Scratch is full for this question. Clear some to draw more.'); p = payload(); }
      if (o.onChange) o.onChange(p);
    }
    const pointers = new Map();
    let cur = null, lastY = 0;
    const at = e => { const r = host.getBoundingClientRect(); const k = data.w ? data.w / host.clientWidth : 1; return [(e.clientX - r.left) * k, (e.clientY - r.top) * k]; };
    function erase(x, y) {
      const before = data.strokes.length;
      data.strokes = data.strokes.filter(s => { for (let i = 0; i < s.p.length; i += 2) if (Math.hypot(s.p[i] - x, s.p[i + 1] - y) < 10) return false; return true; });
      if (data.strokes.length !== before) draw();
    }
    canvas.addEventListener('pointerdown', e => {
      if (!editable) return;
      pointers.set(e.pointerId, e.clientY);
      if (pointers.size > 1) { cur = null; lastY = e.clientY; return; }        // two fingers scroll
      canvas.setPointerCapture(e.pointerId);
      if (!data.w) data.w = host.clientWidth;
      const [x, y] = at(e);
      if (tool === 'eraser') { cur = { erase: true }; erase(x, y); return; }
      cur = { t: tool, p: [x, y] };
      e.preventDefault();
    });
    canvas.addEventListener('pointermove', e => {
      if (!editable) return;
      if (pointers.size > 1) { const y = e.clientY; scrollBy(0, lastY - y); lastY = y; return; }
      if (!cur) return;
      const [x, y] = at(e);
      if (cur.erase) { erase(x, y); return; }
      cur.p.push(x, y);
      const k = data.w ? host.clientWidth / data.w : 1, p = cur.p, n = p.length;
      ctx.beginPath(); ctx.strokeStyle = ink(); ctx.lineCap = 'round';
      ctx.globalAlpha = cur.t === 'marker' ? 0.28 : 1; ctx.lineWidth = cur.t === 'marker' ? 12 : 2;
      ctx.moveTo(p[n - 4] * k, p[n - 3] * k); ctx.lineTo(p[n - 2] * k, p[n - 1] * k); ctx.stroke(); ctx.globalAlpha = 1;
    });
    const up = e => {
      pointers.delete(e.pointerId);
      if (!cur) return;
      if (cur.erase) { cur = null; save(); return; }
      data.strokes.push({ t: cur.t, p: rdp(cur.p, 1) });
      cur = null;
      draw();
      save();
    };
    canvas.addEventListener('pointerup', up);
    canvas.addEventListener('pointercancel', up);
    let ro = null;
    if (window.ResizeObserver) { ro = new ResizeObserver(() => size()); ro.observe(host); }
    function setEditable(on) {
      editable = !!on;
      layer.classList.toggle('on', editable);
      host.classList.toggle('scratching', editable);
    }
    setEditable(editable);
    requestAnimationFrame(size);
    return {
      el: layer, bar, typed: typedBox,
      data: payload,
      get editable() { return editable; },
      set editable(v) { setEditable(v); },
      set(d) { data = Object.assign({ w: 0, strokes: [], typed: '' }, d || {}); ta.value = data.typed || ''; draw(); },
      redraw: size,
      destroy() { dead = true; if (ro) ro.disconnect(); layer.remove(); bar.remove(); typedBox.remove(); host.classList.remove('has-scratch', 'scratching'); clearTimeout(typedT); },
      get dead() { return dead; },
    };
  }

  /* ------------------------------------------------------------ the reference, searchable (X9, P24)
     The sheet the test gives you, with an id on each entry. ponytail: a copy of ui.js's
     drawings; when ui.js exports them (UI.REF), read those. */
  const F = 'fill="currentColor" font-family="Source Serif 4, serif" font-style="italic"';
  const REF = [
    ['Area', [
      ['ref-circle', 'Circle', 'circle area circumference radius pi πr', `<circle cx="30" cy="28" r="20" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M30 28h20" stroke="currentColor" stroke-width="1.3"/><text x="38" y="24" font-size="11" ${F}>r</text>`, '<i>A</i> = π<i>r</i>²<br><i>C</i> = 2π<i>r</i>'],
      ['ref-rectangle', 'Rectangle', 'rectangle area length width', `<rect x="8" y="12" width="44" height="30" fill="none" stroke="currentColor" stroke-width="1.5"/><text x="30" y="54" font-size="11" text-anchor="middle" ${F}>ℓ</text><text x="1" y="31" font-size="11" ${F}>w</text>`, '<i>A</i> = ℓ<i>w</i>'],
      ['ref-triangle', 'Triangle', 'triangle area base height', `<path d="M6 42 L56 42 L38 12 Z" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M38 12 L38 42" stroke="currentColor" stroke-width="1" stroke-dasharray="3 3"/><text x="42" y="30" font-size="10" ${F}>h</text><text x="28" y="54" font-size="10" ${F}>b</text>`, '<i>A</i> = ½<i>bh</i>'],
    ]],
    ['Right triangles', [
      ['ref-pythagorean', 'Pythagorean theorem', 'pythagorean theorem hypotenuse right triangle a2 b2 c2', `<path d="M10 42 L50 42 L50 12 Z" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M46 42 v-4 h4" fill="none" stroke="currentColor" stroke-width="1.1"/><text x="28" y="54" font-size="10" ${F}>b</text><text x="54" y="30" font-size="10" ${F}>a</text><text x="24" y="24" font-size="10" ${F}>c</text>`, '<i>c</i>² = <i>a</i>² + <i>b</i>²'],
      ['ref-30-60-90', 'Special right triangle 30-60-90', 'special right triangle 30-60-90 30 60 90 sqrt3', `<path d="M8 43 L52 43 L52 18 Z" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M48 43 v-4 h4" fill="none" stroke="currentColor" stroke-width="1.1"/><text x="11" y="39" font-size="8" fill="currentColor" font-family="Source Serif 4, serif">30°</text><text x="41" y="27" font-size="8" fill="currentColor" font-family="Source Serif 4, serif">60°</text>`, '<i>x</i>, <i>x</i>√3, 2<i>x</i>'],
      ['ref-45-45-90', 'Special right triangle 45-45-90', 'special right triangle 45-45-90 45 90 isosceles sqrt2', `<path d="M14 43 L50 43 L50 7 Z" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M46 43 v-4 h4" fill="none" stroke="currentColor" stroke-width="1.1"/><text x="17" y="39" font-size="8" fill="currentColor" font-family="Source Serif 4, serif">45°</text><text x="38" y="18" font-size="8" fill="currentColor" font-family="Source Serif 4, serif">45°</text>`, '<i>s</i>, <i>s</i>, <i>s</i>√2'],
    ]],
    ['Volume', [
      ['ref-box', 'Rectangular prism', 'box rectangular prism volume length width height', `<rect x="12" y="20" width="28" height="22" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M12 20 L23 12 L51 12 L40 20 M40 42 L51 34 L51 12" fill="none" stroke="currentColor" stroke-width="1.3"/>`, '<i>V</i> = ℓ<i>wh</i>'],
      ['ref-cylinder', 'Cylinder', 'cylinder volume', `<ellipse cx="30" cy="15" rx="16" ry="5.5" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="M14 15v22a16 5.5 0 0 0 32 0V15" fill="none" stroke="currentColor" stroke-width="1.4"/>`, '<i>V</i> = π<i>r</i>²<i>h</i>'],
      ['ref-sphere', 'Sphere', 'sphere ball volume', `<circle cx="30" cy="28" r="18" fill="none" stroke="currentColor" stroke-width="1.5"/><ellipse cx="30" cy="28" rx="18" ry="6.5" fill="none" stroke="currentColor" stroke-width="1" stroke-dasharray="3 3"/>`, '<i>V</i> = <sup>4</sup>⁄<sub>3</sub>π<i>r</i>³'],
      ['ref-cone', 'Cone', 'cone volume', `<path d="M30 8 L49 41 L11 41 Z" fill="none" stroke="currentColor" stroke-width="1.5"/><ellipse cx="30" cy="41" rx="19" ry="5.5" fill="none" stroke="currentColor" stroke-width="1.1"/>`, '<i>V</i> = <sup>1</sup>⁄<sub>3</sub>π<i>r</i>²<i>h</i>'],
      ['ref-pyramid', 'Pyramid', 'pyramid volume', `<path d="M30 8 L52 38 L8 38 Z" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M8 38 L19 45 L52 45 L52 38" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M30 8 L52 45" fill="none" stroke="currentColor" stroke-width="1.1"/>`, '<i>V</i> = <sup>1</sup>⁄<sub>3</sub>ℓ<i>wh</i>'],
    ]],
    ['Facts', [
      ['ref-360', 'Degrees in a circle', 'degrees arc circle 360', null, 'The number of degrees of arc in a circle is 360.'],
      ['ref-2pi', 'Radians in a circle', 'radians arc circle 2pi 2π', null, 'The number of radians of arc in a circle is 2π.'],
      ['ref-180', 'Angles of a triangle', 'sum angles triangle 180 degrees', null, 'The sum of the measures in degrees of the angles of a triangle is 180.'],
    ]],
  ];
  function refDock(host, o = {}) {
    const el = h('div', { class: 'refd' });
    const search = h('input', { type: 'search', class: 'field refd-q', placeholder: 'Search: cyl, 30-60-90', 'aria-label': 'Search the reference sheet', autocomplete: 'off', spellcheck: 'false' });
    const groups = REF.map(([name, items]) => {
      const d = h('details', { class: 'refd-g', open: true }, h('summary', { text: name }));
      const rows = items.map(([id, label, keys, art, f]) => {
        const r = h('div', { class: 'refd-e', id: (o.idPrefix || '') + id, 'data-ref': id, 'data-keys': `${label} ${keys}`.toLowerCase() },
          art ? h('span', { class: 'refd-art', html: `<svg width="60" height="56" viewBox="0 0 60 56" aria-hidden="true">${art}</svg>` }) : null,
          h('span', { class: 'refd-t' }, h('b', { text: label }), h('span', { class: 'refd-f', html: f })));
        d.append(r);
        return r;
      });
      return { d, rows };
    });
    const none = h('p', { class: 'meta refd-none', hidden: true, text: 'Nothing on the sheet matches. It gives the formulas above only.' });
    el.append(search, ...groups.map(g => g.d), none);
    function filter(q) {
      const words = String(q || '').toLowerCase().trim().split(/\s+/).filter(Boolean);
      let shown = 0;
      groups.forEach(g => {
        let any = 0;
        g.rows.forEach(r => { const ok = words.every(w => r.dataset.keys.includes(w)); r.hidden = !ok; if (ok) any++; });
        g.d.hidden = !any;
        if (words.length && any) g.d.open = true;
        shown += any;
      });
      none.hidden = !!shown;
    }
    search.addEventListener('input', () => filter(search.value));
    function highlight(id) {
      el.querySelectorAll('.refd-e.lit').forEach(x => x.classList.remove('lit'));
      const r = el.querySelector(`[data-ref="${id}"]`);
      if (!r) return false;
      search.value = ''; filter('');
      r.classList.add('lit');
      const g = r.closest('details'); if (g) g.open = true;
      r.scrollIntoView({ block: 'nearest', behavior: still() ? 'auto' : 'smooth' });
      return true;
    }
    if (o.highlight) setTimeout(() => highlight(o.highlight), 0);
    if (host) host.append(el);
    return { el, highlight, filter, focus() { search.focus({ preventScroll: true }); } };
  }
  // Under the right slot's width (and on a phone) the same list in a half-height sheet
  function refSheet(highlight) {
    if (!UI.sheet) return UI.ref && UI.ref.open ? UI.ref.open() : null;
    let d = null;
    const s = UI.sheet({ title: 'Reference', className: 'ref-sheet', size: 'm', body: b => { d = refDock(b, { highlight }); } });
    return { sheet: s, dock: d };
  }

  /* ------------------------------------------------------------ Directions (Tests 4.8), in College Board's words */
  const DIRECTIONS = `
    <p>The questions in this section address a number of important math skills. Use of a calculator is permitted for all questions.</p>
    <p><b>NOTES</b><br>Unless otherwise indicated:</p>
    <ul>
      <li>All variables and expressions represent real numbers.</li>
      <li>Figures provided are drawn to scale.</li>
      <li>All figures lie in a plane.</li>
      <li>The domain of a given function <i>f</i> is the set of all real numbers <i>x</i> for which <i>f</i>(<i>x</i>) is a real number.</li>
    </ul>
    <p>For <b>multiple-choice questions</b>, solve each problem and choose the correct answer from the choices provided. Each multiple-choice question has a single correct answer.</p>
    <p>For <b>student-produced response questions</b>, solve each problem and enter your answer as described below.</p>
    <ul>
      <li>If you find <b>more than one correct answer</b>, enter only one answer.</li>
      <li>You can enter up to 5 characters for a <b>positive</b> answer and up to 6 characters (including the negative sign) for a <b>negative</b> answer.</li>
      <li>If your answer is a <b>fraction</b> that doesn’t fit in the provided space, enter the decimal equivalent.</li>
      <li>If your answer is a <b>decimal</b> that doesn’t fit in the provided space, enter it by truncating or rounding at the fourth digit.</li>
      <li>If your answer is a <b>mixed number</b> (such as 3½), enter it as an improper fraction (7/2) or its decimal equivalent (3.5).</li>
      <li>Don’t enter <b>symbols</b> such as a percent sign, comma, or dollar sign.</li>
    </ul>`;
  // Reading and Writing's directions, in our own words (Bluebook's say the same)
  const DIRECTIONS_RW = `
    <p>This section tests reading and writing skills. Each question comes with one or more short passages, some with a table or a graph.</p>
    <p>Read each passage and its question carefully, then choose the best answer, based on what the passage says.</p>
    <p>Every question is <b>multiple choice</b>, with four choices and a single best answer.</p>`;
  const DIRS_KEY = 'satf.dirs.hide';
  function directionsSheet(o = {}) {
    if (!UI.sheet) return null;
    const rw = o.subject === 'rw';
    return UI.sheet({
      title: 'Directions', className: 'dirs-sheet', size: 'l',
      body: b => {
        b.append(h('div', { class: 'dirs', html: rw ? DIRECTIONS_RW : DIRECTIONS }));
        const ex = !rw && UI.spr && UI.spr.directions ? UI.spr.directions() : null;
        if (ex) { const t = ex.querySelector('table'); if (t) b.append(h('p', { class: 'k', text: 'Examples' }), t); }
        if (o.first) {
          const cb = h('input', { type: 'checkbox', checked: ls.get(DIRS_KEY, false) ? true : null });
          cb.addEventListener('change', () => ls.set(DIRS_KEY, cb.checked));
          b.append(h('label', { class: 'check dirs-skip' }, cb, 'Don’t show at the start'));
        }
      },
      actions: [{ label: 'Close', primary: true }],
    });
  }
  directionsSheet.skipped = () => !!ls.get(DIRS_KEY, false);

  /* ------------------------------------------------------------ UI.runner (R21, QBank 2, Tests 1 and 4)
     run = UI.runner(host, opts)
     opts
       mode        practice | exam                      feedback  instant | retry | end (practice)
       sid         the sitting's id (keys satf.clock.{sid}, satf.pos.{sid}, the calculator per sitting)
       title       'Linear functions + 2' | 'Math · Module 1 of 2'      short 'M1' (the phone footer)
       cells       one per slot: [{status, flag, note, tier, level, topic, ms, budget_ms, conf, trap}]
                   (a fixed set's unserved slots are status 'future')
       total       the set's length, or null for endless (default cells.length)
       items       [{q, state, fb, why, marks, note, marked, saved, conf, scratch, attempts}] known up front
                   (the test window has every question at begin); others come from on.load(i)
       at          the position to open (default satf.pos.{sid}, else 0)
       clock       {secondsLeft | elapsed, paused}   none: no clock
       pausable    practice drill sets             challenge  the daily challenge's rules (QBank 2.13)
       conditions  test_day | training (exam, X1)   confidence  the exam's Sure / Unsure / Guess (Training)
       pace        {budget_s: [..]} (exam Training, X3)   nudges  X4's banners (Training, default on)
       calc, ref, annotate, scratch, directions     which tools show (scratch defaults on in exam)
       prefs       show_timer, hide_timer, show_stopwatch, pace_alert, two_passes, first_tap,
                   option_reasons, open_explanations, confidence, calc_mode
       confActive  P7's active tagger               hideSkill  the skill stays hidden until the verdict
       workspace   extra UI.workspace opts (onHint, onOwn, formNudge, cover, coverTool, pad, ...)
       actions     the verdict's UI.questionActions ctx (practice)     more(items, run) -> items
       queue       a UI.saveQueue: #saved and Check your work follow its status
       who         the profile name (exam footer)   fullscreen, guardLeave   Tests 4.9
       on          load(i, how) -> item | Promise, check(i, answer, meta) -> fb | Promise, select(i, answer, meta),
                   time(i, ms, why), strike(i, k, on, by, struck), mark(i, on), save(i, on), note(i, text),
                   marks(i, marks), conf(i, v), scratch(i, data), state(i, patch), skip(i, meta), reveal(i, fb),
                   show(i, item), view(name, i), exit(how), finish(), pause(), resume(), timeUp(), discard(),
                   report(i, ctx), details(i), history(i), twins(list), fix(label, list), pref(key, value),
                   away({away_ms, away_n}), nudge({kind, qid, at, took}), queue(list)
     run   {el, at, ws, view, cells, timer, show(i, item), go(i), next(), back(), item(i, patch), cell(i, patch),
            setCells(cells, total), preload(i, item), review(), closeReview(i), navigator(), screen(node, foot),
            directions(first), say(text), banner(text, actions), status(info), reveal(fb), destroy()} */
  const G = 16, COL_MIN = 560, SLOT_W = 300, PASSAGE_MIN = 320, PASSAGE_MAX = 960;
  function statusOf(fb, q) {
    if (fb.status) return fb.status;
    if (fb.voided) return 'voided';
    if (fb.correct === true) return (fb.try || fb.tries || 1) > 1 ? 'mixed' : q && q.repair ? 'repaired' : 'correct';
    if (fb.correct === false) return 'incorrect';
    return 'answered';
  }
  function runner(host, o = {}) {
    const exam = o.mode === 'exam';
    const fbMode = exam ? 'end' : (o.feedback || 'instant');
    const endMode = !exam && fbMode === 'end';
    const challenge = !!o.challenge;
    const training = exam && o.conditions === 'training';
    const on = o.on || {};
    const emit = (name, ...a) => {
      const f = on[name];
      if (typeof f !== 'function') return undefined;
      try { return f(...a); } catch (e) { console.error(e); return undefined; }
    };
    const prefs = Object.assign({ show_timer: true, show_stopwatch: true, pace_alert: true, two_passes: true, confidence: 'ask', first_tap: false }, o.prefs || {});
    const sid = String(o.sid || 'sitting');
    // Reading and Writing has no calculator or reference sheet: a set's subject turns them off, and in
    // practice a passage question hides them too, whatever set it sits in (writtenQ)
    // the section's pace (deps.PACE: 95 s Math, 71 s R&W) and its checkpoints at the module's thirds (22 / 27 questions)
    const paceMs = o.subject === 'rw' ? 71000 : 95000;
    const CHECKS = o.subject === 'rw' ? [9, 18] : [7, 14];
    const cfg = {
      calc: o.calc !== false && o.subject !== 'rw', ref: o.ref !== false && o.subject !== 'rw', annotate: o.annotate !== false,
      scratch: o.scratch ?? exam, dirs: o.directions ?? exam, pause: !!o.pausable && !exam && !challenge,
      conf: exam && training && !!o.confidence, pace: training && !!(o.pace && o.pace.budget_s && o.pace.budget_s.length),
      nudges: training && o.nudges !== false, noteMax: exam ? 500 : 1000,
    };
    let cells = (o.cells || []).map((c, i) => Object.assign({ n: i + 1, status: 'unanswered' }, c));
    renumber();
    let total = o.total === null ? null : (o.total ?? cells.length);
    const items = new Map();
    (o.items || []).forEach((it, i) => { if (it) items.set(i, it); });
    const pre = new Map();
    const timeAt = new Map(cells.map((c, i) => [i, +c.ms || 0]));
    let at = -1, ws = null, wsI = -1, view = 'loading', queue = null, dead = false;
    let visStart = null, ann = null, scr = null, annotateOn = false, scratchOn = false, navPop = null, navApi = null, cyw = null;
    let timerApi = null, splitCtl = null, lastOpened = null, slotTab = null, slotFloat = false, refApi = null, calcBase = null, calcOpenAt = null;
    const cleanups = [];
    const say = t => { live.textContent = ''; setTimeout(() => { live.textContent = t; }, 30); };
    const q = () => (items.get(at) || {}).q || {};
    const isMc = () => q().type !== 'spr';
    const msAt = i => (timeAt.get(i) || 0) + (i === at && visStart !== null ? performance.now() - visStart : 0);
    const last = () => total !== null && at >= total - 1;

    /* ---------------- the frame */
    const root = h('div', { class: `rn rn-${exam ? 'exam' : 'practice'}${challenge ? ' rn-challenge' : ''}`, 'data-feedback': fbMode });
    // the footer's key chips show on hover and focus; in a learner's first 3 sets they show all the time (runner.css .rn-keys)
    if (!exam) {
      const seen = [].concat(ls.get('satf.keysets', []) || []);
      if (!seen.includes(sid) && seen.length < 3) { seen.push(sid); ls.set('satf.keysets', seen); }
      root.classList.toggle('rn-keys', seen.includes(sid));
    }
    const live = h('p', { class: 'sr', role: 'status', 'aria-live': 'polite' });
    const tool = (id, label, ic, key, run, x = {}) => {
      const b = h('button', { type: 'button', class: 'tool rn-tool' + (x.cls ? ' ' + x.cls : ''), id: x.id || null, 'data-tool': id,
        'aria-pressed': x.toggle ? 'false' : null, title: key ? `${label} (${key})` : label, 'aria-keyshortcuts': key ? key.replace('Shift+', 'Shift+') : null },
        icon(ic, 20), h('span', { class: 'tl', text: label }), x.short ? h('span', { class: 'ts', text: x.short, 'aria-hidden': 'true' }) : null);
      if (x.short) b.setAttribute('aria-label', label);
      b.addEventListener('click', e => run(e, b));
      return b;
    };
    // top bar
    const top = h('header', { class: 'rn-top', id: 'top', 'data-scrolled': exam ? null : '' });
    const exitL = o.exitLabel || (exam ? 'Save and exit' : 'Exit');
    const exitB = h('button', { type: 'button', class: 'rn-exit', id: 'exit', 'aria-label': exitL, title: exitL },
      icon('x', 20), h('span', { class: 'rn-exit-l', text: exitL }));
    exitB.addEventListener('click', () => exit());
    const titleEl = h('span', { class: 'rn-title', id: 'title', text: o.title || '' });
    const dirsB = cfg.dirs ? h('button', { type: 'button', class: 'quiet rn-dirs', id: 'dirs', 'aria-haspopup': 'dialog', onclick: () => directions() }, 'Directions', icon('down', 16)) : null;
    const condChip = exam && o.conditions ? h('span', { class: 'badge soft rn-cond', text: training ? 'Training' : 'Ranked',
      title: training ? 'Training: the aids are on. This sitting keeps its score and doesn’t rank.' : 'Test-day: exactly Bluebook. This sitting ranks.' }) : null;
    // practice: right, skipped and the streak beside the title (the footer says which question of how many)
    const railText = h('span', { class: 'rn-railtext', hidden: true });
    // Bluebook's header has no badge: Ranked / Training is the title's tooltip and the first line of More
    if (condChip) titleEl.title = `${o.title || ''} · ${condChip.textContent}. ${condChip.title}`;
    top.append(h('div', { class: 'rn-left' }, exitB, h('div', { class: 'rn-titles' }, titleEl, dirsB, railText)));
    const clockBox = h('div', { class: 'rn-clock', id: 'clock' });
    const pauseB = cfg.pause && o.clock ? tool('pause', 'Pause', 'pause', 'P', () => pause(), { id: 'pause' }) : null;
    top.append(h('div', { class: 'rn-mid' }, clockBox, pauseB));
    const toolsTop = h('div', { class: 'rn-tools', id: 'tools', role: 'toolbar', 'aria-label': 'Tools' });
    top.append(toolsTop);
    const annB = cfg.annotate ? tool('annotate', exam ? 'Highlights & Notes' : 'Highlight', 'marker', 'L', () => toggleAnnotate(), { id: 'toolAnnotate', toggle: true, short: exam ? 'Notes' : null }) : null;
    const scrB = cfg.scratch ? tool('scratch', 'Scratch', 'pen', 'Shift+L', () => toggleScratch(), { id: 'toolScratch', toggle: true }) : null;
    const calcB = cfg.calc ? tool('calc', 'Calculator', 'calc', 'G', () => toggleCalc(), { id: 'toolCalc', toggle: true, cls: 'rn-t-calc' }) : null;
    const refB = cfg.ref ? tool('ref', 'Reference', 'ref', 'F', () => toggleRef(), { id: 'toolRef', toggle: true, cls: 'rn-t-ref' }) : null;
    const notesB = tool('notes', 'Notes', 'note', null, () => openSlot('notes'), { id: 'toolNotes', cls: 'rn-t-notes' });
    notesB.hidden = true;
    const moreB = tool('more', 'More', 'more', null, () => more(), { id: 'toolMore' });
    moreB.setAttribute('aria-haspopup', 'menu');
    if (exam) toolsTop.append(...[annB, scrB, notesB, calcB, refB, moreB].filter(Boolean));
    else toolsTop.append(...[scrB, calcB, refB, notesB, moreB].filter(Boolean));

    // progress rail (practice) / strip (exam): the top bar's bottom edge
    const rail = h('div', { class: 'rn-rail', id: 'strip' });
    const segs = h('div', { class: 'rn-segs', role: exam ? 'progressbar' : 'group', 'aria-label': 'Progress', 'aria-valuemin': exam ? '0' : null });
    rail.append(segs);
    // practice: one current marker that slides from question to question (it outlives the repainted segments)
    const curMark = exam ? null : h('i', { class: 'rn-curmark', 'aria-hidden': 'true', hidden: true });
    if (curMark) rail.append(curMark);
    top.append(rail);
    // a phone hides the title: the set's name and the counts take one line over the question
    const railLine = h('p', { class: 'rn-railline', hidden: true });
    segs.addEventListener('click', e => {
      if (phone()) return toggleNav();                         // an 8px strip on a phone: a tap opens the navigator
      const b = e.target.closest('[data-i]');
      if (b && !b.disabled) pick(+b.dataset.i);
    });
    segs.addEventListener('keydown', e => {                   // one keyboard group: arrows move, Enter opens
      const bs = [...segs.querySelectorAll('.rn-seg:not(:disabled)')], i = bs.indexOf(doc.activeElement);
      if (i < 0) return;
      const j = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: bs.length - 1 }[e.key];
      if (j === undefined) return;
      e.preventDefault(); e.stopPropagation();
      const nx = bs[Math.max(0, Math.min(bs.length - 1, j))];
      bs.forEach(b => { b.tabIndex = b === nx ? 0 : -1; });
      nx.focus();
    });

    // the question strip (practice) / header (exam)
    const strip = h('div', { class: exam ? 'rn-qhead' : 'rn-qstrip' });
    const numEl = h('span', { class: exam ? 'rn-qn' : 'rn-num' });
    const infoEl = h('span', { class: 'rn-qinfo' });
    const qtools = h('div', { class: 'rn-qtools', role: 'toolbar', 'aria-label': 'Question tools' });
    const watchEl = h('span', { class: 'rn-watch', title: 'Time on this question', hidden: true });
    strip.append(h('div', { class: 'rn-qleft' }, numEl, infoEl, exam ? null : watchEl), qtools);
    const markB = tool('mark', 'Mark for review', 'flag', 'M', () => setMark(at), { id: 'markBtn', toggle: true, cls: 'rn-mark', short: 'Mark' });
    const elimB = tool('eliminate', 'Eliminate', 'eliminate', 'E', () => { if (ws) { ws.eliminate(); paintQ(); } }, { id: 'elimBtn', toggle: true });
    const noteB = !exam ? tool('note', 'My note', 'note', 'O', e => openNote(e && e.currentTarget), { id: 'noteBtn', short: 'Note' }) : null;
    const detB = !exam ? tool('details', 'Details', 'info', 'V', () => openDetails(), { id: 'detailsBtn' }) : null;
    const repB = tool('report', 'Report', 'report', 'R', () => report(), { id: 'reportBtn' });
    repB.setAttribute('aria-label', 'Report a problem with this question');
    const attB = !exam ? tool('history', 'History', 'history', 'Y', () => history(), { id: 'attemptsBtn' }) : null;
    const saveB = exam ? tool('save', 'Save', 'bookmark', null, () => toggleSave(), { id: 'saveBtn', toggle: true }) : null;
    let confSeg = null;
    if (cfg.conf) {
      confSeg = h('div', { class: 'choices rn-conf', role: 'group', 'aria-label': 'How sure are you? (K)' });
      [['sure', 'Sure'], ['unsure', 'Unsure'], ['guess', 'Guess']].forEach(([v, lab]) => {
        const b = h('button', { type: 'button', 'data-v': v, 'aria-pressed': 'false', text: lab });
        b.addEventListener('click', () => setConf(at, (cells[at] || {}).conf === v ? null : v));
        confSeg.append(b);
      });
    }
    // the strip keeps what a student reaches for on every question; Report and History (practice), Save and Report
    // (the test) are in More under "This question", their keys unchanged (R, Y)
    if (exam) qtools.append(...[markB, confSeg, h('span', { class: 'rn-spacer' }), elimB].filter(Boolean));
    else qtools.append(...[markB, elimB, annB, noteB, detB].filter(Boolean));
    if (exam && annB) { /* Highlights & Notes sits in the top bar in the test */ }
    const whyEl = h('p', { class: 'rn-why', hidden: true });
    const nudgeEl = h('div', { class: 'rn-nudge', hidden: true, role: 'status' });
    const qHost = h('div', { class: 'rn-q' });
    const addNote = null;   // the test's notes are More, Notes and the O key (Bluebook has no note line under the question)
    const scratchHost = h('div', { class: 'rn-scratchtools', hidden: true });
    const toolsRow = h('div', { class: 'tools-row rn-toolsrow', role: 'toolbar', 'aria-label': 'Tools', hidden: true });
    const screenEl = h('div', { class: 'rn-screen', hidden: true });
    // integrity: what a student is told on coming back to the test (role alert: never folded away)
    const igEl = h('div', { class: 'rn-ig', role: 'alert', hidden: true, 'data-nofold': '' });
    const qArea = h('div', { class: 'rn-qarea' }, railLine, igEl, strip, whyEl, nudgeEl, scratchHost, qHost, addNote, toolsRow);
    const col = h('main', { class: 'rn-col', id: o.mainId || 'main', tabindex: '-1' }, qArea, screenEl);
    // wide screens only: an R&W question's passage, table and figure, moved here from the
    // workspace (ws.passageNodes) instead of being drawn a second time; data-nofold: the
    // passage must always show, never collapse behind ui.js's fold toggle
    const passage = h('section', { class: 'rn-passage', hidden: true, 'aria-label': 'Passage', 'data-nofold': '' });
    const passageBody = h('div', { class: 'rn-passage-body' });
    const passageGrip = h('div', { class: 'rn-dock-grip rn-passage-grip', role: 'separator', 'aria-orientation': 'vertical', 'aria-label': 'Resize the passage', tabindex: '0' });
    passage.append(passageBody, passageGrip);
    const dock = h('aside', { class: 'rn-dock', 'aria-label': 'Calculator', hidden: true });
    const dockGrip = h('div', { class: 'rn-dock-grip', role: 'separator', 'aria-orientation': 'vertical', 'aria-label': 'Resize the calculator', tabindex: '0' });
    dock.append(dockGrip);
    const slot = h('aside', { class: 'rn-slot', id: 'rightSlot', hidden: true, 'aria-label': exam ? 'Reference and notes' : 'Details, reference and notes' });
    const bodyEl = h('div', { class: 'rn-body' }, dock, passage, col, slot);
    // footer
    const foot = h('footer', { class: 'rn-foot', id: 'foot', 'data-scrolled': exam ? null : 'bottom' });
    const backB = h('button', { type: 'button', class: 'quiet rn-back', id: 'back', title: 'Back (←)' }, icon('left', 18), h('span', { class: 'rn-back-l', text: 'Back' }));
    backB.addEventListener('click', () => back());
    const markFoot = h('button', { type: 'button', class: 'rn-markfoot', id: 'markFoot', 'aria-pressed': 'false', 'aria-label': 'Mark for review', title: 'Mark for review (M)' }, icon('flag', 20), h('span', { class: 'tl', text: 'Mark' }));
    markFoot.addEventListener('click', () => setMark(at));
    const navB = h('button', { type: 'button', class: 'rn-navb', id: 'navBtn', 'aria-expanded': 'false', 'aria-controls': 'nav', 'aria-haspopup': 'dialog', title: 'Navigator (N)' });
    navB.addEventListener('click', () => toggleNav());
    const checkHost = h('div', { class: 'rn-check' });
    const nextB = h('button', { type: 'button', class: 'pill rn-next', id: 'next' });
    nextB.addEventListener('click', () => nextClick());
    const savedEl = h('span', { class: 'rn-saved', id: 'saved', 'aria-live': 'polite' });
    const whoEl = exam ? (o.who ? h('span', { class: 'rn-who', id: 'who', text: o.who }) : h('a', { class: 'quiet rn-who', id: 'who', href: '/me/', text: 'Set your name in Me' })) : null;
    const fLeft = h('div', { class: 'rn-fl' }), fMid = h('div', { class: 'rn-fm' }), fRight = h('div', { class: 'rn-fr' });
    if (exam) { fLeft.append(whoEl, savedEl); fMid.append(navB); fRight.append(backB, markFoot, nextB); }
    else { fLeft.append(backB, markFoot, savedEl); fMid.append(navB); fRight.append(checkHost, nextB); }
    const footAlt = h('div', { class: 'rn-falt', hidden: true });
    foot.append(fLeft, fMid, fRight, footAlt);
    root.append(live, top, bodyEl, foot);
    if (host) host.replaceChildren(root);
    doc.documentElement.classList.add('has-runner');
    cleanups.push(() => doc.documentElement.classList.remove('has-runner'));

    /* ---------------- the clock */
    if (o.clock) {
      const timed = Number.isFinite(o.clock.secondsLeft);
      timerApi = timer(clockBox, {
        secondsLeft: timed ? o.clock.secondsLeft : undefined, elapsed: timed ? undefined : (o.clock.elapsed || 0), paused: !!o.clock.paused,
        hideKey: exam ? `satf.clock.${sid}` : null, hidden: exam ? false : !!prefs.hide_timer, hideId: 'clockHide',
        label: exam && !timed ? 'Elapsed' : null, showLabel: exam ? 'Show time' : 'Show', unhide: exam,
        onHide: v => { if (!exam) emit('pref', 'hide_timer', v); },
        onWarn: (w, text) => say(text),
        onEnd: () => timeUp(),
      });
    } else clockBox.hidden = true;

    /* ---------------- layout: the calculator or an R&W passage on the left, one slot on the right (X9) */
    let dockW = Math.max(320, Math.min(560, +ls.get('satf.calc.w', 420) || 420));
    // the passage pane: half of what the question and passage share (Bluebook's split) until the student drags it
    let passageSet = +ls.get('satf.passage.w', 0) || 0;
    let passageW = passageSet ? Math.max(PASSAGE_MIN, Math.min(PASSAGE_MAX, passageSet)) : 440;
    function layout() {
      if (dead) return;
      const W = root.clientWidth || innerWidth;
      const wantPassage = !passage.hidden;
      // the passage pane and a docked calculator share the left grid column; a question never
      // needs both, and the passage wins if the calculator was left open from an earlier one
      const docked = !wantPassage && !!(UI.calc && UI.calc.isOpen && UI.calc.mode === 'dock' && dock.contains(UI.calc.el));
      const slotOn = !slot.hidden;
      dock.hidden = !docked;
      let cw = dockW, pw = passageSet ? passageW : Math.max(PASSAGE_MIN, Math.min(PASSAGE_MAX, Math.round((W - (slotOn ? SLOT_W + G : 0)) / 2)));
      const colW = w => W - (w ? w + G : 0) - (slotOn ? SLOT_W + G : 0) - 2 * G;
      slotFloat = false;
      if (colW(cw) < COL_MIN && docked) cw = Math.max(320, cw - (COL_MIN - colW(cw)));
      if (colW(pw) < COL_MIN && wantPassage) pw = Math.max(PASSAGE_MIN, pw - (COL_MIN - colW(pw)));
      const activeW = docked ? cw : wantPassage ? pw : 0;
      if (colW(activeW) < COL_MIN) {
        if (slotOn && (lastOpened === 'slot' || !docked)) slotFloat = true;
        else if (docked && UI.calc.setMode) { UI.calc.setMode('float'); return layout(); }
      }
      root.style.setProperty('--dock-w', cw + 'px');
      root.style.setProperty('--passage-w', pw + 'px');
      slot.classList.toggle('float', slotOn && slotFloat);
      root.classList.toggle('has-dock', docked);
      root.classList.toggle('has-slot', slotOn && !slotFloat);
      root.classList.toggle('has-passage', wantPassage);
      if (calcB) calcB.setAttribute('aria-pressed', String(!!(UI.calc && UI.calc.isOpen)));
      if (refB) refB.setAttribute('aria-pressed', String(slotOn && slotTab === 'ref'));
      if (detB) { if (sideDetails()) detB.setAttribute('aria-pressed', String(slotOn && slotTab === 'details')); else detB.removeAttribute('aria-pressed'); }
    }
    if (UI.calc) {
      if (UI.calc.dock) UI.calc.dock(dock);
      if (UI.calc.sitting) UI.calc.sitting(sid);
      if (UI.calc.onOpen) cleanups.push(UI.calc.onOpen(open => { if (open) { lastOpened = 'calc'; calcOpenAt = calcOpenAt || performance.now(); } layout(); renderToolsRow(); }));
    }
    const onResize = () => {
      layout();
      placeMark(false);
      if (!slot.hidden && slotTab === 'details' && !sideDetails()) closeSlot();        // below 1280 Details is the popover
      else if (!slot.hidden && innerWidth < 1180) { const t = slotTab; closeSlot(); openSlot(t); }
      else if (slot.hidden) autoDetails();
    };
    addEventListener('resize', onResize);
    cleanups.push(() => removeEventListener('resize', onResize));
    // the dock's width: drag its right edge (320-560)
    (() => {
      let x0 = 0, w0 = 0, drag = false;
      dockGrip.addEventListener('pointerdown', e => { drag = true; x0 = e.clientX; w0 = dock.getBoundingClientRect().width; dockGrip.setPointerCapture(e.pointerId); e.preventDefault(); });
      dockGrip.addEventListener('pointermove', e => { if (!drag) return; dockW = Math.max(320, Math.min(560, w0 + e.clientX - x0)); layout(); });
      const stop = () => { if (!drag) return; drag = false; ls.set('satf.calc.w', Math.round(dockW)); if (UI.calc && UI.calc.desmos) try { UI.calc.desmos.resize(); } catch (_) {} };
      dockGrip.addEventListener('pointerup', stop);
      dockGrip.addEventListener('pointercancel', stop);
      dockGrip.addEventListener('keydown', e => { const d = { ArrowLeft: -20, ArrowRight: 20 }[e.key]; if (!d) return; e.preventDefault(); dockW = Math.max(320, Math.min(560, dockW + d)); ls.set('satf.calc.w', dockW); layout(); });
    })();
    // the passage pane's width: drag its right edge (320-720), remembered per viewer
    (() => {
      let x0 = 0, w0 = 0, drag = false;
      passageGrip.addEventListener('pointerdown', e => { drag = true; x0 = e.clientX; w0 = passage.getBoundingClientRect().width; passageGrip.setPointerCapture(e.pointerId); e.preventDefault(); });
      passageGrip.addEventListener('pointermove', e => { if (!drag) return; passageW = passageSet = Math.max(PASSAGE_MIN, Math.min(PASSAGE_MAX, w0 + e.clientX - x0)); layout(); });
      const stop = () => { if (!drag) return; drag = false; ls.set('satf.passage.w', Math.round(passageW)); };
      passageGrip.addEventListener('pointerup', stop);
      passageGrip.addEventListener('pointercancel', stop);
      passageGrip.addEventListener('keydown', e => { const d = { ArrowLeft: -20, ArrowRight: 20 }[e.key]; if (!d) return; e.preventDefault(); passageW = passageSet = Math.max(PASSAGE_MIN, Math.min(PASSAGE_MAX, passage.getBoundingClientRect().width + d)); ls.set('satf.passage.w', passageW); layout(); });
    })();

    /* ---------------- the right slot: Details (practice, 1280+) · Reference · Notes · Entry rules */
    const slotHead = h('div', { class: 'rn-slot-head' });
    const slotTabs = h('div', { class: 'rn-slot-tabs' });   // holds the UI.tabs (paintSlot)
    const slotBody = h('div', { class: 'rn-slot-body', role: 'tabpanel' });
    slotHead.append(slotTabs, h('button', { type: 'button', class: 'x', 'aria-label': 'Close the panel', onclick: () => closeSlot(true) }, icon('x', 18)));
    slot.append(slotHead, slotBody);
    // BIG 7: practice keeps the question's context in a Details tab from 1280 wide, open unless closed (remembered)
    const DETAILS = 'satf.details2';   // v2: the side column starts closed; it opens by itself only after the student opened it
    function sideDetails() { return !exam && !phone() && innerWidth >= 1280; }   // a declaration: layout() can run before this line
    const TABS = () => [...(sideDetails() ? [['details', 'Details']] : []), ['ref', 'Reference'], ['notes', 'Notes'], ...(isMc() ? [] : [['spr', 'Entry rules']])].filter(([id]) => id !== 'ref' || cfg.ref);
    function openSlot(tab, o2 = {}) {
      if (innerWidth < 1180 || phone()) return sheetFor(tab, o2);
      slotTab = tab;
      if (!o2.auto) lastOpened = 'slot';
      slot.hidden = false;
      paintSlot(o2);
      layout();
      if (tab === 'ref') countRef();
    }
    function closeSlot(byUser) {
      if (byUser && slotTab === 'spr') ls.set(`satf.sprhelp.${sid}`, 'closed');
      if (byUser && sideDetails()) ls.set(DETAILS, 'closed');           // the student closed the side column: it stays closed
      restoreTail();
      slot.hidden = true;
      if (slotTab === 'ref') stopRef();
      slotTab = null;
      layout();
    }
    // one UI.tabs, rebuilt only when the tabs themselves change (Details from 1280 wide, Entry rules on a grid-in),
    // so its underline slides from tab to tab; the notes count is its badge
    let slotTabsApi = null, slotTabsKey = '';
    function pickSlotTab(id) {
      if (slotTab === 'ref' && id !== 'ref') stopRef();
      slotTab = id;
      if (id === 'details') ls.set(DETAILS, 'open');
      paintSlot();
      if (id === 'ref') countRef();
      layout();
    }
    function paintSlot(o2 = {}) {
      restoreTail();
      const tabs = TABS(), key = tabs.map(t => t[0]).join();
      if (!slotTabsApi || key !== slotTabsKey) {
        slotTabsKey = key;
        slotTabsApi = UI.tabs(null, tabs.map(([id, label]) => ({ id, label })), { value: slotTab, label: 'Side panel', onChange: pickSlotTab });
        slotTabsApi.el.classList.add('inline', 'sm');   // the head draws the hairline; .sm fits four in 300px
        slotTabs.replaceChildren(slotTabsApi.el);
        if (UI.edgeFade) UI.edgeFade(slotTabsApi.el, true);   // four tabs scroll in 300px: a soft edge where more are
      } else if (slotTabsApi.value !== slotTab) slotTabsApi.set(slotTab, true);
      slotTabsApi.count('notes', noteCount() || null);
      slotBody.replaceChildren();
      if (slotTab === 'details') slotBody.append(detailsPanel());
      else if (slotTab === 'ref') { refApi = refDock(slotBody, { highlight: o2.highlight }); }
      else if (slotTab === 'notes') slotBody.append(notesList(true));
      else if (slotTab === 'spr' && UI.spr && UI.spr.directions) slotBody.append(UI.spr.directions());
    }
    // opened by itself only when the column keeps COL_MIN beside the passage or a docked calculator at their own
    // widths: Details never squeezes an R&W passage (the student can still open it)
    function detailsFit(it) {
      const W = root.clientWidth || innerWidth;
      const docked = prefs.calc_mode === 'dock' || (UI.calc && UI.calc.isOpen && UI.calc.mode === 'dock');
      const left = it && it.q && it.q.text ? passageW + G : docked ? dockW + G : 0;
      return W - left - SLOT_W - G - 2 * G >= COL_MIN;
    }
    function autoDetails() {
      if (!sideDetails() || view !== 'q' || !slot.hidden || ls.get(DETAILS, 'closed') !== 'open' || !detailsFit(items.get(at))) return;
      openSlot('details', { auto: true });
    }
    // the verdict's tail (mastery, then, your saved note, formula, everyone) moves into Details and back
    let tailEl = null, tailHome = null, tailWrap = null;
    function restoreTail() {
      if (!tailEl) return;
      if (tailHome && tailHome.isConnected) tailHome.replaceWith(tailEl); else tailEl.remove();
      if (tailWrap) tailWrap.hidden = false;   // the inline "More on this" fold shows again
      tailEl = tailHome = tailWrap = null;
    }
    // only the tail's inner lines move into Details (shown flat); the empty inline fold hides. No open-state to race.
    function detailsPanel() {
      const wrap = ws ? ws.el.querySelector('.v-tail') : null;
      const inner = wrap ? wrap.querySelector('.v-tail-in') : null;
      const box = h('div', { class: 'rn-side' }, detailsList(wrap));
      if (inner) {
        tailHome = doc.createComment('v-tail-in');
        inner.replaceWith(tailHome); tailEl = inner;
        tailWrap = wrap; wrap.hidden = true;
        box.append(inner);
      }
      return box;
    }
    function sheetFor(tab, o2 = {}) {
      if (tab === 'ref') { countRef(); const r = refSheet(o2.highlight); if (r && r.sheet) r.sheet.closed.then(stopRef); return r; }
      if (!UI.sheet) return null;
      if (tab === 'notes') return UI.sheet({ title: 'Notes', size: 'm', body: b => { b.append(notesList(false)); } });
      if (tab === 'spr' && UI.spr) return UI.sheet({ title: 'Entering your answer', size: 'm', body: b => { b.append(UI.spr.directions()); } });
      return null;
    }
    // X9: the runner counts each question's reference opens and time
    let refAt = null;
    const refN = new Map();
    function countRef() { if (at < 0) return; refAt = { i: at, t: performance.now() }; refN.set(at, (refN.get(at) || 0) + 1); saveState(at, { ref_n: refN.get(at) }); }
    function stopRef() { if (!refAt) return; saveState(refAt.i, { ref_ms: Math.round(performance.now() - refAt.t) }); refAt = null; }
    function toggleRef(o2 = {}) {
      if (!mathTool('ref')) return false;
      if (!slot.hidden && slotTab === 'ref' && !o2.highlight) { closeSlot(); return; }
      openSlot('ref', o2);
    }

    /* ---------------- notes: My note, and every note in the sitting */
    const noteOf = i => { const it = items.get(i); return it ? String(it.note || '') : ''; };
    const hasNote = i => { const it = items.get(i); return !!(it && ((it.note && it.note.trim()) || (it.marks || []).some(m => m.note))); };
    const noteCount = () => [...items.keys()].filter(hasNote).length;
    function notesList(inSlot) {
      const box = h('div', { class: 'rn-notes' });
      if (at >= 0 && view === 'q') box.append(noteEditor(at, inSlot));
      const rows = [...items.keys()].sort((a, b) => a - b).filter(i => hasNote(i) || (items.get(i).marks || []).some(m => m.style === 'ask'));
      if (!rows.length) box.append(h('p', { class: 'meta', text: 'Notes you add, and the text you mark “Asked for”, show here by question.' }));
      rows.forEach(i => {
        const it = items.get(i);
        const bits = [];
        if (it.note) bits.push(h('p', { class: 'rn-note-t', text: it.note }));
        (it.marks || []).forEach(m => {
          const text = markText(i, m);
          if (m.style === 'ask' && text) bits.push(h('p', { class: 'rn-note-ask' }, h('b', { text: 'Asked for: ' }), text));
          if (m.note) bits.push(h('p', { class: 'rn-note-t' }, text ? h('span', { class: 'rn-note-q', text: `“${text.slice(0, 60)}” ` }) : null, m.note));
        });
        const b = h('button', { type: 'button', class: 'rn-note-row' }, h('span', { class: 'rn-note-n', text: `Q${(cells[i] || {}).n ?? i + 1}` }), h('div', {}, bits));
        b.addEventListener('click', () => { if (i !== at) go(i, 'note'); });
        box.append(b);
      });
      return box;
    }
    function markText(i, m) {
      if (i !== at || !ws) return m.text || '';
      const el = [...ws.el.querySelectorAll('[data-addr]')].find(e => e.dataset.addr === m.addr);
      if (!el) return '';
      return m.start === 0 && m.end === 0 ? el.textContent.trim() : el.textContent.slice(m.start, m.end).trim();
    }
    function noteEditor(i, inSlot) {
      const id = uid('note');
      const ta = h('textarea', { id, class: 'field rn-note-ta', rows: '3', maxlength: String(cfg.noteMax), 'aria-label': `My note for question ${(cells[i] || {}).n ?? i + 1}` });
      ta.value = noteOf(i);
      const st = h('span', { class: 'meta rn-note-st', 'aria-live': 'polite' });
      const cnt = UI.counter ? UI.counter(ta, cfg.noteMax) : null;
      const saveNote = async () => {
        const v = ta.value.trim().slice(0, cfg.noteMax);
        const it = items.get(i);
        if (!it || v === String(it.note || '')) return;
        it.note = v;
        cells[i].note = hasNote(i);
        st.textContent = 'Saving…';
        try { await emit('note', i, v); st.textContent = 'Saved'; } catch (_) { st.textContent = 'Not saved. Try again.'; }
        paintRail(); paintQ(); if (navApi) navApi.update(cells, at);
      };
      ta.addEventListener('blur', saveNote);
      ta.addEventListener('keydown', e => { if (e.key === 'Escape' && inSlot) { e.stopPropagation(); ta.blur(); } });
      if (inSlot) setTimeout(() => ta.focus({ preventScroll: true }), 0);
      return h('div', { class: 'rn-note-ed' }, h('label', { class: 'label', for: id, text: `My note · Q${(cells[i] || {}).n ?? i + 1}` }), ta, h('div', { class: 'rn-note-foot' }, cnt, st));
    }
    // an anchor for a popover: the button itself when it is on screen (a phone hides some tools; they are in More)
    const shown = b => (b && b.isConnected && !b.closest('[hidden]') && getComputedStyle(b).display !== 'none' ? b : null);
    function openNote(anchor) {
      if (view !== 'q' || at < 0) return false;
      if (exam && innerWidth >= 1180) return openSlot('notes');
      if (!UI.pop) return false;
      const box = h('div', { class: 'rn-notepop' }, noteEditor(at, false));
      const p = UI.pop(shown(anchor) || shown(noteB) || moreB || navB, box, { label: 'My note', className: 'rn-notepop-p' });
      if (p) setTimeout(() => { const t = p.el.querySelector('textarea'); if (t) t.focus({ preventScroll: true }); }, 0);
      return p;
    }

    /* ---------------- the question on screen */
    function isExample(q) { return !!q && q.kind === 'example'; }
    function writtenQ(q) { return !exam && !!q && !!q.text; }
    const mathTool = name => cfg[name] && !writtenQ((items.get(at) || {}).q);
    // a worked example or word card holds a position but is not a question: the questions are numbered past it
    function qTotal() { return total - cells.filter(c => c.aside).length; }
    function renumber() { if (!cells.some(c => c.aside)) return; let n = 0; cells.forEach(c => { c.n = c.aside ? null : ++n; }); }
    function wsOpts(i, it) {
      const base = o.workspace || {};
      const call = (name, ...a) => (typeof base[name] === 'function' ? base[name](...a) : undefined);
      return Object.assign({}, base, {
        // a worked example arrives solved: its own mode heads it "Worked example · the answer is A"
        mode: exam ? 'exam' : isExample(it.q) ? 'example' : 'practice', feedback: fbMode, prefs, bar: false, toolbar: false, head: false,
        confActive: o.confActive, state: it.state || null, fb: it.fb || null,
        calc: cfg.calc && !writtenQ(it.q), ref: cfg.ref && !writtenQ(it.q),
        firstTap: !!prefs.first_tap,
        onCheck: async (a, meta) => {
          checking = i;
          meta.ms = Math.round(msAt(i));
          if (Number.isFinite(timerApi && timerApi.left)) meta.made_left = Math.round(timerApi.left);
          const r = await emit('check', i, a, meta);
          // end mode: Save & next, however it was pressed
          if (meta.save && endMode) setTimeout(() => {
            if (dead || at !== i || view !== 'q') return;
            cells[i].status = 'answered';
            paintRail();
            if (last()) finish(); else go(i + 1, 'next');
          }, 0);
          return r;
        },
        onSelect: a => { selected(i, a); call('onSelect', a); },
        onEnter: () => { call('onEnter'); next(); },
        onStrike: (k, v, by) => {
          const s = ws && ws.state ? ws.state() : { struck: [] };
          emit('strike', i, k, v, by, s.struck);
          saveState(i, { struck: s.struck });
          call('onStrike', k, v, by);
        },
        onSkip: !challenge && on.skip ? (id, meta) => skip(i, meta) : null,
        onReveal: fb => { revealed(i, fb); call('onReveal', fb); },
        onChange: s => { changed(i, s); call('onChange', s); },
        annotating: () => annotateOn || scratchOn,
        actions: exam ? null : actionsCtx(),
      });
    }
    // compact: Mark, Note, History and Report are the strip's (one of each); the row keeps Twin and Desmos way
    function actionsCtx() {
      if (!o.actions) return null;
      // C3: no Save as card against a countdown (a timed set with feedback); exam mode has no row at all
      const countdown = !!(o.clock && Number.isFinite(o.clock.secondsLeft));
      return Object.assign({ surface: 'runner', session: sid, inSitting: true, compact: true }, o.actions, countdown ? { card: false } : null);
    }
    function mountWs(i, it, detached) {
      const w = UI.workspace(detached ? null : qHost, it.q, wsOpts(i, it));
      return w;
    }
    function destroyWs() {
      if (ann) { ann.destroy(); ann = null; }
      if (scr) { scr.destroy(); scr = null; }
      restoreTail();
      if (ws) { try { ws.destroy(); } catch (_) {} ws = null; wsI = -1; }
      passageBody.replaceChildren();
      passage.hidden = true;
    }
    // wide screens only: an R&W question's passage, table and figure move from the workspace
    // (drawn inline there by default) into the pane; math and narrow screens are untouched
    function fitsPassage() {
      const W = root.clientWidth || innerWidth;
      const slotOn = !slot.hidden;
      return W - PASSAGE_MIN - G - (slotOn ? SLOT_W + G : 0) - 2 * G >= COL_MIN;
    }
    function placePassage(it) {
      if (it.q.text && !phone() && fitsPassage()) {
        passageBody.append(...(ws.passageNodes || []));
        passage.hidden = false;
      } else {
        passage.hidden = true;
      }
      layout();
    }
    function show(i, it, p) {
      if (dead) return;
      destroyWs();
      at = i;
      view = 'q';
      items.set(i, it);
      if (!cells[i]) cells[i] = { n: i + 1, status: 'unanswered' };
      if (cells[i].status === 'future') cells[i].status = 'unanswered';
      if (isExample(it.q) || (it.q && it.q.kind === 'word')) cells[i].aside = true;
      renumber();
      cells.forEach((c, k) => { c.current = k === i; });
      if (p && p.ws) { ws = p.ws; qHost.replaceChildren(ws.el); if (ws.restart) ws.restart(); }
      else ws = mountWs(i, it);
      if (calcB) calcB.hidden = writtenQ(it.q);
      if (refB) refB.hidden = writtenQ(it.q);
      if (writtenQ(it.q) && UI.calc && UI.calc.isOpen) UI.calc.close();
      autoDetails();
      placePassage(it);
      pre.delete(i);
      wsI = i;
      screenEl.hidden = true; screenEl.replaceChildren();
      qArea.hidden = false; rail.hidden = false;
      footAlt.hidden = true; footAlt.replaceChildren();
      [fLeft, fMid, fRight].forEach(x => { x.hidden = false; });
      // highlights and notes, restored: bodyEl (not ws.el) so a mark anchors on the passage
      // whether it is inline in the workspace or moved out into the pane beside it
      if (cfg.annotate) ann = annotate(bodyEl, it.marks || [], { editable: annotateOn, onChange: m => {
        it.marks = m;
        cells[i].note = hasNote(i);
        emit('marks', i, m);
        saveState(i, { marks: m });
        paintRail(); refreshNotes();
      } });
      if (it.scratch || scratchOn) mountScratch(i, it);
      visStart = doc.hidden ? null : performance.now();
      calcBase = UI.calc && UI.calc.exprs ? UI.calc.exprs().slice() : null;
      calcOpenAt = UI.calc && UI.calc.isOpen ? performance.now() : null;
      sunkShown = false;
      nudge(null);
      ls.set(`satf.pos.${sid}`, i);
      paintQ(); paintRail(); syncFoot(); renderToolsRow(); sprHelp(); paceDelta();
      if (navApi) navApi.update(cells, at);
      if (!slot.hidden && slotTab === 'spr' && isMc()) closeSlot();
      else if (!slot.hidden) paintSlot();
      col.scrollTop = 0;
      if (!p || p.scroll !== false) window.scrollTo({ top: 0, behavior: 'auto' });
      const f = doc.activeElement;
      if (!f || f === doc.body || !f.isConnected || f.closest('[hidden]')) col.focus({ preventScroll: true });
      emit('show', i, it);
      emit('view', 'q', i);
    }
    function sprHelp() {
      if (!exam || isMc() || !ws) return;
      if (innerWidth >= 1180) {
        if (ls.get(`satf.sprhelp.${sid}`, 'open') !== 'closed' && slot.hidden) openSlot('spr');
        return;
      }
      // narrower: a disclosure under the field, open until the student closes it
      const box = ws.el.querySelector('.spr');
      if (!box || box.querySelector('.rn-sprhelp') || !UI.spr || !UI.spr.directions) return;
      const d = h('details', { class: 'rn-sprhelp', open: ls.get('satf.sprhelp', 'open') !== 'closed' ? true : null },
        h('summary', { text: 'How to enter your answer' }), UI.spr.directions());
      d.addEventListener('toggle', () => ls.set('satf.sprhelp', d.open ? 'open' : 'closed'));
      box.append(d);
    }

    /* ---------------- painting */
    function paintQ() {
      if (at < 0) return;
      const it = items.get(at) || {};
      const qq = it.q || {};
      const c = cells[at] || {};
      const answered = !!(ws && ws.answered && ws.answered());
      numEl.textContent = exam ? `Q${c.n ?? at + 1}` : isExample(qq) ? 'Example' : String(c.n ?? at + 1);
      if (!exam) {
        infoEl.replaceChildren();
        const t = UI.TOPIC && UI.TOPIC[qq.topic];
        const hideSkill = o.hideSkill && !answered;
        const skill = h('span', { class: 'rn-skill' }, !hideSkill ? glyphOf(qq.topic) : null, h('span', { class: 'rn-skill-n', text: hideSkill ? (typeof o.hideSkill === 'string' ? o.hideSkill : 'Mixed') : (t ? t.short : qq.topic_name || '') }));
        infoEl.append(skill);
        if (qq.name && !hideSkill) infoEl.append(h('span', { class: 'rn-type', text: qq.name }));
        if (qq.difficulty) infoEl.append(h('span', { class: 'rn-diff' }, UI.dbars ? UI.dbars(qq.difficulty) : h('span', { text: qq.difficulty })));   // no level badge: internal calibration stays off screen (the user)
        if (qq.type === 'spr') infoEl.append(h('span', { class: 'badge soft rn-fmt', text: 'Grid-in' }));
        if (qq.repair) {
          const ag = h('span', { class: 'badge rn-again', text: 'Again', tabindex: '0' });
          if (UI.tooltip) UI.tooltip(ag, qq.text ? (qq.repair_of ? `Another one like question ${qq.repair_of}` : 'Another one like the one you missed')
            : qq.repair_of ? `Same trap as question ${qq.repair_of}, new numbers` : 'Same trap, new numbers');
          infoEl.append(ag);
        }
      }
      // tools
      const s = ws && ws.state ? ws.state() : {};
      const flag = !!c.flag;
      [markB, markFoot].forEach(b => { if (!b) return; b.setAttribute('aria-pressed', String(flag)); b.classList.toggle('on', flag); });
      markB.querySelector('.tl').textContent = flag ? 'Marked' : 'Mark for review';
      markB.querySelector('.ts').textContent = flag ? 'Marked' : 'Mark';
      markB.setAttribute('aria-label', flag ? 'Marked for review' : 'Mark for review');
      markB.disabled = challenge && !answered;
      if (challenge && !answered) markB.title = 'Mark it after you answer';
      elimB.hidden = !isMc() || (answered && !exam);
      elimB.setAttribute('aria-pressed', String(!!s.eliminate));
      if (annB) annB.setAttribute('aria-pressed', String(annotateOn));
      if (scrB) scrB.setAttribute('aria-pressed', String(scratchOn));
      if (noteB) noteB.classList.toggle('has', hasNote(at));
      if (addNote) addNote.querySelector('span').textContent = noteOf(at) ? 'Edit your note' : 'Add a note';
      if (saveB) { saveB.setAttribute('aria-pressed', String(!!it.saved)); saveB.querySelector('.tl').textContent = it.saved ? 'Saved' : 'Save'; }
      if (confSeg) confSeg.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(c.conf === b.dataset.v)));
      if (attB) {
        const n = +it.attempts || 0;
        attB.hidden = !(answered || n > 0 || (s.tries && s.tries.length));
        attB.querySelector('.tl').textContent = n ? `History ${n}` : 'History';
      }
      notesB.hidden = !(annotateOn || noteCount());
      notesB.querySelector('.tl').textContent = noteCount() ? `Notes ${noteCount()}` : 'Notes';
      // a revisit says what it was; "why this one" is a Details row
      if (!exam) {
        const fb = it.fb;
        whyEl.textContent = isExample(qq) ? 'Worked example: the answer is shown so you can study it. Your own question comes next.'
          : answered && fb && it.revisit ? `Answered · ${stateLabel(statusOf(fb, qq))} · ${msx(msAt(at))}` : '';
        whyEl.hidden = !whyEl.textContent;
      }
      paintWatch();
    }
    const watchT = h('span', { class: 'rn-watch-t' }), watchBar = h('span', { class: 'rn-watch-bar', 'aria-hidden': 'true' }, h('i'));
    watchEl.append(watchT, watchBar);
    function paintWatch() {
      if (exam || !ws) { watchEl.hidden = true; return; }
      watchEl.hidden = prefs.show_stopwatch === false;
      const ms = msAt(at);
      const budget = +((items.get(at) || {}).q || {}).budget_ms || +(cells[at] || {}).budget_ms || 0;
      const over = budget && ms > budget && !ws.answered();
      watchEl.classList.toggle('over', !!(over && prefs.pace_alert !== false));
      // the text and the bar change in place, once a second at most: no rebuilt nodes
      const txt = budget ? `${msx(ms)} / ${msx(budget)}` : msx(ms);
      if (watchT.textContent !== txt) {
        watchT.textContent = txt;
        watchEl.setAttribute('aria-label', `Time on this question ${msx(ms)}${budget ? ', budget ' + msx(budget) : ''}`);
      }
      watchBar.hidden = !budget || ms < budget / 2;   // the bar from half the budget: one clock on the first screen
      if (budget) watchBar.firstChild.style.width = `${Math.min(100, ms / budget * 100).toFixed(1)}%`;
      // P16: past 1.5 times the budget in a timed set, offer the second pass
      const skipChip = qArea.querySelector('.rn-skipchip');
      const want = !challenge && on.skip && timerApi && timerApi.timed && prefs.two_passes !== false && budget && ms > 1.5 * budget && !ws.answered();
      if (want && !skipChip) whyEl.after(h('button', { type: 'button', class: 'btn sm rn-skipchip', onclick: () => ws && ws.skip() }, 'Skip for now? ', h('kbd', { class: 'kbd', text: 'S' })));
      if (!want && skipChip) skipChip.remove();
    }
    function paintRail() {
      const t = tally(cells);
      const n = total === null ? null : total;
      const fixed = n !== null && n <= 60;
      segs.replaceChildren();
      segs.classList.toggle('bar', !fixed);
      if (fixed) {
        for (let i = 0; i < n; i++) {
          const c = cells[i] || { status: 'future' };
          const st = exam ? (c.status === 'answered' ? 'answered' : 'unanswered') : c.status;
          const b = h('button', { type: 'button', class: 'rn-seg' + (c._added ? ' add' : ''), 'data-i': i, 'data-status': st, 'data-flag': c.flag ? '' : null, 'data-queued': queue && queue.list.includes(i) ? '' : null,
            'aria-current': i === at && view === 'q' ? 'true' : null, tabindex: '-1', disabled: c.status === 'future' && i !== t.served ? true : null,
            'aria-label': cellLabel(c, i, exam) });
          if (!phone() && UI.tooltip && !coarse()) UI.tooltip(b, cellLabel(c, i, exam).replace(/^Question (\d+), /, 'Question $1 · ').replace(/, /g, ' · '));
          segs.append(b);
        }
        const cur = segs.querySelector('[aria-current="true"]') || segs.querySelector('.rn-seg:not(:disabled)');
        if (cur) cur.tabIndex = 0;
        cells.forEach(c => { if (c) delete c._added; });
      } else {
        const done = total === null ? t.answered : t.answered;
        const of = total === null ? Math.max(t.served, 1) : total;
        segs.append(h('span', { class: 'rn-fill', style: `width:${Math.min(100, done / of * 100).toFixed(1)}%` }));
      }
      if (cfg.pace && timerApi) paceTicks();
      placeMark(true);
      navB.toggleAttribute('data-marked', !exam && t.flag > 0);   // practice: a dot on the navigator while anything is marked
      if (exam) {
        segs.setAttribute('aria-valuenow', String(t.answered));
        segs.setAttribute('aria-valuemax', String(n ?? t.served));
        segs.setAttribute('aria-valuetext', `${t.answered} of ${n ?? t.served} answered`);
        railText.textContent = '';
        railText.hidden = true;
      } else {
        let streak = 0;
        for (let i = Math.max(at, t.served - 1); i >= 0; i--) { const s = (cells[i] || {}).status; if (s === 'correct' || s === 'repaired') streak++; else if (s === 'incorrect' || s === 'mixed') break; }
        // "3 of 10" is the footer's: these are the counts it does not show
        const bits = [];
        if (total === null) bits.push([t.answered, 'answered'], [t.right, 'right']);
        else bits.push(endMode ? [t.answered, 'answered'] : [t.right, 'right']);
        if (t.skipped) bits.push([t.skipped, 'skipped']);
        if (!endMode && streak >= 2) bits.push([streak, 'in a row', streak >= 3 ? ['flame', [3, 5, 10].includes(streak)] : null]);
        paintCounts(railText, bits);
        paintCounts(railLine, bits, o.title);
        railText.hidden = railLine.hidden = false;
      }
    }
    function placeMark(slide) {
      if (!curMark) return;
      const cur = view === 'q' && !segs.classList.contains('bar') ? segs.querySelector('.rn-seg[aria-current="true"]') : null;
      curMark.hidden = !cur;
      if (!cur) return;
      const still2 = !slide || !curMark._at;
      if (still2) curMark.style.transition = 'none';
      curMark.style.width = `${cur.offsetWidth}px`;
      curMark.style.transform = `translateX(${cur.offsetLeft}px)`;
      if (still2) { void curMark.offsetWidth; curMark.style.transition = ''; }
      curMark._at = true;
    }
    // X3: the tick at the question you should be on, and checkpoints after Q7 and Q14
    function paceTicks() {
      const b = o.pace.budget_s, n = b.length;
      const dur = b.reduce((a, x) => a + x, 0) + (o.pace.reserve_s || 0);
      const left = timerApi.left;
      if (!Number.isFinite(left)) return;
      const el = Math.max(0, (o.pace.duration_s || dur) - left);
      let cum = 0, pos = n;
      for (let i = 0; i < n; i++) { cum += b[i]; if (cum > el) { pos = i; break; } }
      // each tick sits at the left edge of its segment (or past the last one)
      const put = (k, el) => { const sg = segs.children[Math.min(k, segs.children.length - 1)]; if (!sg) return; if (k >= segs.children.length) el.classList.add('end'); sg.append(el); };
      put(pos, h('i', { class: 'rn-tick', title: `Pace: question ${Math.min(pos + 1, n)}` }));
      CHECKS.forEach(k => {
        if (k >= n) return;
        const by = b.slice(0, k).reduce((a, x) => a + x, 0);
        put(k, h('i', { class: 'rn-tick cp', title: `By Q${k + 1}: ${mmss((o.pace.duration_s || dur) - by)} left` }));
      });
    }
    function syncFoot() {
      if (view !== 'q' || at < 0) return;
      const c = cells[at] || {};
      const answered = !!(ws && ws.answered && ws.answered());
      const s = ws && ws.state ? ws.state() : {};
      backB.disabled = queue ? queue.k <= 0 : at <= 0;
      nextB.disabled = false;
      const n = c.n ?? at + 1;
      const label = isExample((items.get(at) || {}).q) ? 'Worked example'
        : queue ? `Going through · ${queue.k + 1} of ${queue.list.length} · Q${n}`
        : exam ? (phone() ? `${o.short || 'M1'} · ${n} of ${total}` : `Question ${n} of ${total}`)
        : total === null ? `Question ${n} · endless` : phone() ? `${n} / ${qTotal()}` : `Question ${n} of ${qTotal()}`;
      navB.replaceChildren(h('span', { class: 'rn-navl', text: label }), icon('up', 16));
      navB.setAttribute('aria-label', `${label}. Open the navigator`);
      if (exam) {
        nextB.replaceChildren(h('span', { text: queue ? (queue.k >= queue.list.length - 1 ? 'Done' : 'Next') : last() ? 'Review' : 'Next' }), icon('right', 18));
        nextB.hidden = false;
        return;
      }
      if (!splitCtl && UI.splitCheck) {
        splitCtl = UI.splitCheck(checkHost, { confidence: challenge ? prefs.confidence : prefs.confidence, save: endMode, onSubmit: conf => submit(conf) });
      }
      const saving = endMode;
      const skipped = c.status === 'skipped';
      const showCheck = !answered && (!saving || true);
      checkHost.hidden = !showCheck;
      if (splitCtl) splitCtl.set({ enabled: !!(ws && ws.canCheck && ws.canCheck()), firstTry: !(s.tries && s.tries.length), save: saving });
      checkHost.classList.toggle('split', !!(splitCtl && splitCtl.el.classList.contains('split')));
      // Next: after the verdict; in end mode alongside Save & next; a skipped question may move on
      const nextLabel = saving ? (last() ? 'Review & finish' : 'Next') : last() ? 'Finish' : 'Next';
      nextB.replaceChildren(h('span', { text: nextLabel }), icon('right', 18), h('kbd', { class: 'kbd rn-enter', text: 'Enter' }));
      nextB.title = `${nextLabel} (Enter)`;
      nextB.hidden = !(answered || saving || skipped);
      nextB.classList.toggle('quiet', saving && !answered);
      nextB.classList.toggle('pill', !(saving && !answered));
      root.classList.toggle('rn-answered', answered);
    }
    function renderToolsRow() {
      if (!ws || !ws.tools) { toolsRow.hidden = true; return; }
      const list = ws.tools().filter(t => t.id !== 'eliminate');
      toolsRow.replaceChildren(...list.map(t => {
        const b = h('button', { type: 'button', class: 'tool', 'data-tool': t.id, 'aria-pressed': t.pressed === undefined ? null : String(!!t.pressed), title: t.key ? `${t.label} (${t.key})` : t.label },
          icon(t.icon, 20), h('span', { text: t.label }));
        b.addEventListener('click', () => {
          if (t.id === 'ref') toggleRef(); else if (t.id === 'calc') toggleCalc(); else t.run();
          renderToolsRow();
        });
        return b;
      }));
      toolsRow.hidden = !list.length;
    }

    /* ---------------- answering */
    function selected(i, a) {
      const it = items.get(i);
      if (!it) return;
      it.state = Object.assign({}, it.state || {}, ws && ws.state ? ws.state() : {});
      if (exam) {
        cells[i].status = a === null || a === undefined ? 'unanswered' : 'answered';
        paintRail();
        if (navApi) navApi.update(cells, at);
        if (cyw) cyw.update(cells);
      }
      const meta = { ms: Math.round(msAt(i)) };
      if (timerApi && Number.isFinite(timerApi.left)) meta.made_left = Math.round(timerApi.left);
      emit('select', i, a, meta);
      if (exam && a !== null && a !== undefined) say('Answer saved');
    }
    function changed(i, s) {
      const it = items.get(i);
      if (it) it.state = s;
      if (endMode && cells[i]) {
        const saved = s.saved !== null && s.saved !== undefined && s.saved !== '';
        const was = cells[i].status;
        if (saved && was !== 'answered') { cells[i].status = 'answered'; paintRail(); }
      }
      if (i === at) { syncFoot(); paintQ(); renderToolsRow(); }
    }
    let checking = -1;
    function revealed(i, fb) {
      const it = items.get(i);
      if (!it) return;
      const fresh = checking === i;
      checking = -1;
      it.fb = fb;
      const st = statusOf(fb, it.q);
      if (cells[i]) { cells[i].status = st; if (fb.conf) cells[i].conf = fb.conf; if (fb.trap || fb.mistake) cells[i].trap = fb.trap || fb.mistake; }
      if (fb.unmarked && cells[i]) cells[i].flag = false;
      if (ann) ann.render();
      if (i === at) {
        paintQ(); paintRail(); syncFoot(); renderToolsRow();
        if (fresh && !exam && !(UI.motion && UI.motion.off && UI.motion.off())) {
          const sg = segs.querySelector(`.rn-seg[data-i="${i}"]`);
          if (sg) sg.classList.add('fill');
        }
        if (!slot.hidden && slotTab === 'details') paintSlot();     // the verdict's tail joins Details
        // the verdict's head comes into view (a long question left it under the footer); runner.css gives it room
        const vh = !exam && ws && ws.el.querySelector('.v-head');
        if (vh) vh.scrollIntoView({ block: 'nearest', behavior: still() ? 'auto' : 'smooth' });
        if (!coarse()) setTimeout(() => { if (!nextB.hidden && at === i) nextB.focus({ preventScroll: true }); }, 0);
      }
      if (navApi) navApi.update(cells, at);
      emit('reveal', i, fb);
      paceDelta();
    }
    async function submit(conf) {
      if (!ws || view !== 'q') return;
      await ws.check(conf);
    }
    function skip(i, meta) {
      if (!cells[i] || (ws && ws.answered())) return;
      cells[i].status = 'skipped';
      emit('skip', i, Object.assign({}, meta, { ms: Math.round(msAt(i)) }));
      paintRail();
      if (last()) finish(); else go(i + 1, 'skip');
    }
    function saveState(i, patch) { if (i >= 0 && patch && Object.keys(patch).length) emit('state', i, patch); }

    /* ---------------- moving */
    let loadingAt = null;
    async function go(i, how) {
      if (dead || i < 0) return false;
      if (total !== null && i >= total) return false;
      if (view === 'paused') return false;
      const c = cells[i];
      if (c && c.status === 'future' && i > tally(cells).served) return false;
      leave(how);
      const p = pre.get(i);
      let it = p ? p.it : items.get(i);
      if (!it) {
        if (!on.load) return false;
        loadingAt = i;
        skeleton(i);
        try { it = await emit('load', i, how); }
        catch (e) { if (loadingAt === i) loadError(i, e); return false; }
        if (loadingAt !== i || dead) return false;
        loadingAt = null;
        if (!it) { loadError(i); return false; }
      }
      if (items.get(i) && items.get(i).fb) it.revisit = true;
      show(i, it, p);
      if (!exam && !phone() && UI.motion && /^(next|back|jump|skip|queue|note)$/.test(how || '')) UI.motion.enter(qHost, 'nudge', { duration: 140 });
      return true;
    }
    function skeleton(i) {
      destroyWs();
      at = i;
      view = 'loading';
      cells.forEach((c, k) => { c.current = k === i; });
      qHost.replaceChildren();
      const sk = h('div', { class: 'rn-skel', 'aria-busy': 'true', 'aria-label': 'Loading the question' });
      if (UI.skel) { UI.skel(sk, 'lines:3'); const opts = h('div', { class: 'rn-skel-opts' }); for (let k = 0; k < 4; k++) UI.skel(opts, { w: '100%', h: 56, r: 12 }); sk.append(opts); }
      qHost.append(sk);
      [nextB, backB].forEach(b => { b.disabled = true; });
      if (splitCtl) splitCtl.set({ enabled: false });
      paintRail();
    }
    function loadError(i, e) {
      view = 'error';
      qHost.replaceChildren(h('div', { class: 'card-err rn-err', role: 'alert' },
        h('p', { text: e && e.offline ? 'You’re offline. The question will load when you’re back.' : 'That question didn’t load.' }),
        h('button', { type: 'button', class: 'btn', text: 'Try again', onclick: () => go(i, 'retry') })));
      backB.disabled = false;
    }
    function leave(how) {
      if (at < 0 || view !== 'q') return;
      const i = at;
      if (visStart !== null) {
        const d = performance.now() - visStart;
        timeAt.set(i, (timeAt.get(i) || 0) + d);
        visStart = doc.hidden ? null : performance.now();
        if (cells[i]) cells[i].ms = Math.round(timeAt.get(i));
        if (d > 250) emit('time', i, Math.round(d), how || 'leave');
      }
      // X8: what was typed into the calculator on this question
      if (UI.calc && UI.calc.exprs && calcBase) {
        const now = UI.calc.exprs();
        const added = now.filter(x => !calcBase.includes(x)).slice(0, 20);
        if (added.length) saveState(i, { calc: { open_ms: calcOpenAt ? Math.round(performance.now() - calcOpenAt) : 0, exprs: added } });
        calcBase = now.slice();
      }
      if (refAt && refAt.i === i) { stopRef(); if (!slot.hidden && slotTab === 'ref') refAt = { i: -1, t: performance.now() }; }
      if (ws && ws.state && items.get(i)) items.get(i).state = ws.state();
    }
    const canForward = () => {
      if (!ws) return true;
      if (exam || endMode) return true;
      const c = cells[at] || {};
      return ws.answered() || c.status === 'skipped';
    };
    function nextClick() {
      if (!exam && !endMode && ws && !ws.answered() && ws.canCheck && ws.canCheck()) return submit('auto');
      next();
    }
    async function next() {
      if (view === 'review') return;
      if (queue) return queueMove(1);
      if (view === 'q' && !canForward()) return;
      if (last()) return finish();
      return go(at + 1, 'next');
    }
    function back() {
      if (view === 'review') return closeReview();
      if (queue) return queueMove(-1);
      if (at > 0) go(at - 1, 'back');
    }
    function pick(i) {
      if (navPop) { try { navPop.close(); } catch (_) {} navPop = null; }
      if (view === 'review') { reviewOff(); }
      queue = null;
      if (i === at && view === 'q') { paintRail(); syncFoot(); return; }
      go(i, 'jump');
    }
    function jumpNext(kind) {
      const n = cells.length;
      for (let k = 1; k <= n; k++) {
        const i = (at + k) % n;
        const c = cells[i];
        if (!c || c.status === 'future') continue;
        if (kind === 'unanswered' ? (c.status === 'unanswered' || c.status === 'skipped') : c.flag) { pick(i); return true; }
      }
      toast(kind === 'unanswered' ? 'No unanswered questions' : 'Nothing marked for review');
      return true;
    }
    // X5: one queue, Next through it, back to Check your work at the end
    function startQueue(list) {
      if (!list || !list.length) return;
      queue = { list: list.slice(), k: 0, start: tally(cells) };
      emit('queue', list);
      reviewOff();
      go(list[0], 'queue').then(() => { syncFoot(); paintRail(); });
    }
    function queueMove(d) {
      if (!queue) return;
      const k = queue.k + d;
      if (k < 0) return;
      if (k >= queue.list.length) {
        const a = tally(cells), s0 = queue.start;
        queue = null;
        openReview();
        toast(`Done: ${a.answered - s0.answered} answered, ${Math.max(0, s0.flag - a.flag)} unmarked`);
        return;
      }
      queue.k = k;
      go(queue.list[k], 'queue').then(() => { syncFoot(); paintRail(); });
    }
    function stopQueue() { queue = null; openReview(); }

    /* ---------------- the navigator */
    function toggleNav() {
      if (navPop) { try { navPop.close(); } catch (_) {} navPop = null; return true; }
      if (!UI.pop) return false;
      navApi = navPanel(null, cells, {
        mode: exam ? 'exam' : 'practice', end: endMode, current: at, confidence: cfg.conf, pace_ms: paceMs,
        title: (exam && o.title) || 'Questions',
        views: exam ? (training ? ['status', 'time'] : ['status']) : ['status', 'difficulty', 'skill', 'time', 'confidence', 'traps'],
        onPick: i => pick(i),
        onFinish: exam ? null : () => { if (navPop) navPop.close(); finish(); },
        finishLabel: endMode ? 'Review & finish' : 'Finish set',
        onReview: () => { if (navPop) navPop.close(); openReview(); },
        onGo: exam ? l => { if (navPop) navPop.close(); startQueue(l); } : null,
        onTwins: on.twins ? l => { if (navPop) navPop.close(); emit('twins', l); } : null,
        onFix: on.fix ? (label, l) => { if (navPop) navPop.close(); emit('fix', label, l); } : null,
      });
      navApi.el.id = 'nav';
      navPop = UI.pop(navB, navApi.el, { label: 'Questions', className: 'rn-navpop', align: 'center', onClose: () => { navPop = null; navApi = null; } });
      if (navPop) setTimeout(() => navApi && navApi.focus(), 0);
      return true;
    }
    // swipe up on the footer button opens it (X6)
    (() => {
      let y0 = null;
      navB.addEventListener('pointerdown', e => { if (e.pointerType === 'touch') y0 = e.clientY; });
      navB.addEventListener('pointerup', e => { if (y0 !== null && y0 - e.clientY > 40 && !navPop) { e.preventDefault(); toggleNav(); } y0 = null; });
    })();

    /* ---------------- Check your work */
    function finish() {
      if (exam) return openReview();
      const t = tally(cells);
      if (t.skipped || t.unanswered || t.flag || (total !== null && t.served < total && endMode)) return openReview();
      leave('finish');
      emit('finish');
    }
    function reviewOff() {
      if (view !== 'review') return;
      view = 'q';
      cyw = null;
      screenEl.hidden = true; screenEl.replaceChildren();
      qArea.hidden = false; rail.hidden = false;
      footAlt.hidden = true; footAlt.replaceChildren();
      [fLeft, fMid, fRight].forEach(x => { x.hidden = false; });
    }
    function openReview() {
      if (view === 'review') return;
      leave('review');
      if (navPop) { try { navPop.close(); } catch (_) {} navPop = null; }
      if (!slot.hidden && (slotTab === 'spr' || slotTab === 'details')) closeSlot();
      view = 'review';
      queue = null;
      const saving = o.queue ? o.queue.status : null;
      cyw = checkYourWork(null, cells, {
        id: 'review', mode: exam ? 'exam' : 'practice', end: endMode, meta: exam ? o.title : null,
        left: timerApi && Number.isFinite(timerApi.left) ? timerApi.left : null, timed: !!(timerApi && timerApi.timed),
        pace_ms: paceMs, confidence: cfg.conf, training, saving, foot: true,
        value: training && o.odds ? i => { const c = cells[i]; const p = o.odds[(c || {}).qid || (items.get(i) || {}).q?.id]; const sec = (o.pace && o.pace.budget_s && o.pace.budget_s[i]) || 95; return p ? p / sec : 0; } : null,
        onPick: i => pick(i),
        onGo: exam || on.queue ? l => startQueue(l) : null,
        onBack: () => closeReview(),
        backLabel: at >= 0 ? `Back to question ${(cells[at] || {}).n ?? at + 1}` : 'Back to questions',
        onFinish: () => { leave('finish'); emit('finish'); },
        finishLabel: o.finishLabel || (exam ? 'Hand in' : 'Finish set'),
      });
      qArea.hidden = true;
      rail.hidden = true;
      screenEl.replaceChildren(cyw.el);
      screenEl.hidden = false;
      // its footer takes the runner's footer
      [fLeft, fMid, fRight].forEach(x => { x.hidden = true; });
      footAlt.replaceChildren(cyw.foot);
      footAlt.hidden = false;
      cyw.el.querySelector('.cyw-foot') && cyw.el.querySelector('.cyw-foot').remove();
      window.scrollTo({ top: 0 });
      // focus on Go through when there is a queue, so Enter starts it (X5); else the heading
      const go1 = cyw.el.querySelector('.cyw-go:not(:disabled)');
      const hd = cyw.el.querySelector('h1');
      if (go1) go1.focus({ preventScroll: true });
      else if (hd) { hd.tabIndex = -1; hd.focus({ preventScroll: true }); }
      emit('view', 'review', at);
      // X5 pass 2 starts when the student first opens review
    }
    function closeReview(i) {
      if (view !== 'review') return;
      reviewOff();
      const to = Number.isInteger(i) ? i : at;
      if (to >= 0 && items.get(to)) { const it = items.get(to); show(to, it); }
      else if (to >= 0) go(to, 'back');
    }

    /* ---------------- tools */
    function toggleAnnotate() {
      if (!cfg.annotate) return false;
      annotateOn = !annotateOn;
      if (annotateOn && scratchOn) toggleScratch();
      if (ann) ann.editable = annotateOn;
      root.classList.toggle('annotating', annotateOn);
      paintQ();
      say(annotateOn ? 'Highlights and notes on: select text to mark it' : 'Highlights and notes off');
      return true;
    }
    function mountScratch(i, it) {
      if (scr) scr.destroy();
      scr = scratch(qArea, { data: it.scratch, editable: scratchOn, onChange: d => { it.scratch = d; emit('scratch', i, d); saveState(i, { scratch: d }); }, onDone: () => { if (scratchOn) toggleScratch(); } });
      scratchHost.replaceChildren(scr.bar);
      scratchHost.hidden = !scratchOn;
      const opts = ws && ws.el.querySelector('.opts-wrap, .spr');
      if (scratchOn && opts) opts.after(scr.typed); else if (scratchOn) qHost.append(scr.typed);
    }
    function toggleScratch() {
      if (!cfg.scratch) return false;
      scratchOn = !scratchOn;
      if (scratchOn && annotateOn) toggleAnnotate();
      const it = items.get(at);
      if (scratchOn && it && !scr) mountScratch(at, it);
      if (scr) {
        scr.editable = scratchOn;
        scratchHost.hidden = !scratchOn;
        if (scratchOn) { const opts = ws && ws.el.querySelector('.opts-wrap, .spr'); if (opts) opts.after(scr.typed); } else scr.typed.remove();
      }
      root.classList.toggle('scratching', scratchOn);
      paintQ();
      return true;
    }
    function toggleCalc() {
      if (!mathTool('calc') || !UI.calc) return false;
      if (UI.calc.isOpen) UI.calc.close();
      else UI.calc.open({ mode: prefs.calc_mode === 'float' ? 'float' : undefined });
      return true;
    }
    async function setMark(i, v) {
      if (i < 0 || !cells[i]) return false;
      if (challenge && !(ws && ws.answered())) { toast('In the daily challenge, mark a question after you answer it.'); return true; }
      const c = cells[i];
      const was = !!c.flag;
      c.flag = v === undefined ? !was : !!v;
      if (c.flag === was) return true;
      paintQ(); paintRail();
      if (navApi) navApi.update(cells, at);
      if (cyw) cyw.update(cells);
      say(c.flag ? 'Marked for review' : 'Unmarked');
      try { await emit('mark', i, c.flag); }
      catch (_) { c.flag = was; paintQ(); paintRail(); toast('Not saved. Try again.'); }
      return true;
    }
    async function toggleSave() {
      const it = items.get(at);
      if (!it || (exam && !on.save)) return;
      const was = !!it.saved;
      it.saved = !was;
      paintQ();
      try { await emit('save', at, it.saved); if (it.saved) toast(exam ? 'Saved to Review. The key shows after you hand in.' : 'Saved to Review'); }
      catch (_) { it.saved = was; paintQ(); toast('Not saved. Try again.'); }
    }
    function setConf(i, v) {
      if (!cfg.conf || i < 0 || !cells[i]) return false;
      cells[i].conf = v || null;
      paintQ();
      emit('conf', i, v || null);
      saveState(i, { conf: v || null });
      return true;
    }
    function cycleConf() {
      const order = [null, 'sure', 'unsure', 'guess'];
      const c = cells[at] || {};
      return setConf(at, order[(order.indexOf(c.conf || null) + 1) % order.length]);
    }
    function report() {
      const it = items.get(at) || {};
      const qq = it.q || {};
      if (on.report) return emit('report', at, qq);
      if (exam) return false;
      const ctx = { kind: 'question', source: o.source || (exam ? 'test' : 'practice'), session: sid, question_id: qq.id, template: qq.template, seed: qq.seed,
        revealed: !!(ws && ws.answered && ws.answered() && !exam), live: exam, title: `Question ${(cells[at] || {}).n ?? at + 1}${o.short ? ', ' + o.short : ''}` };
      return UI.report ? UI.report(ctx) : false;
    }
    function history() {
      const qq = q();
      if (on.history) return emit('history', at, qq);
      if (UI.history) return UI.history({ session: sid, question_id: qq.id, template: qq.template, skill: qq.name,
        lock: exam || (challenge && !(ws && ws.answered())) ? 'live' : ws && ws.answered() ? null : 'answer' });
      return false;
    }
    // Details: the side column's tab from 1280 wide (practice), a popover below it
    function openDetails() {
      if (exam || view !== 'q') return false;
      if (on.details) return emit('details', at);
      if (sideDetails()) {
        if (!slot.hidden && slotTab === 'details') { closeSlot(true); return true; }
        ls.set(DETAILS, 'open');
        openSlot('details');
        return true;
      }
      if (!UI.pop) return false;
      return UI.pop(shown(detB) || moreB || navB, h('div', { class: 'rn-detpop' }, h('div', { class: 'popover-head', text: 'Details' }), detailsList()), { label: 'Details' });
    }
    function detailsList(tail) {
      const it = items.get(at) || {};
      const qq = it.q || {};
      const d = it.details || {};
      const hidden = challenge && !d.open;
      // a mix-up keeps the skill, the type and why it was picked to itself until the verdict
      const masked = !!o.hideSkill && !(ws && ws.answered && ws.answered());
      const inTail = sel => !!(tail && tail.querySelector(sel));
      const t = UI.TOPIC && UI.TOPIC[qq.topic];
      const row = (k, v) => (v ? [h('dt', { text: k }), h('dd', {}, v)] : []);
      const answered = !!(ws && ws.answered && ws.answered());
      const idText = qq.template ? `${qq.template} · ${qq.seed ?? ''}`.trim() : qq.id || '';
      const link = qq.template ? `${location.origin}/practice/session/?q=${encodeURIComponent(qq.template)}:${qq.seed ?? ''}` : null;
      const copy = (text, msg) => h('button', { type: 'button', class: 'quiet sm', text: 'Copy', onclick: () => (UI.copyText ? UI.copyText(text, { toast: msg }) : null) });
      // the first screen keeps two rows; Everyone and Formula are answer context; the facts the strip already shows
      // fold under one "Question info" (its open state is remembered)
      const info = h('dl', { class: 'rn-details' },
        row('Skill', masked ? null : [t ? t.name || t.short : qq.topic_name || qq.topic || '', qq.skill ? ` · ${qq.skill}` : ''].join('')),
        row('Question type', !masked && qq.name ? h('span', {}, h('b', { text: qq.name }), qq.about ? h('span', { class: 'meta', text: ` · ${qq.about}` }) : null) : null),
        row('Difficulty', d.difficulty || (qq.difficulty ? `${qq.difficulty[0].toUpperCase() + qq.difficulty.slice(1)}` : null)),
        row('Format', qq.type === 'spr' ? 'Grid-in (student-produced response)' : 'Multiple choice'),
        row('Question ID', hidden ? 'Shown after today’s challenge closes' : h('span', {}, h('span', { class: 'mono', text: idText }), ' ', idText ? copy(idText, 'Copied') : null)),
        row('Link to this exact question', hidden ? 'Shown after today’s challenge closes' : link ? copy(link, 'Link copied: anyone who opens it gets this exact question') : null));
      const fold = h('details', { class: 'fold rn-qinfo', open: ls.get('satf.qinfo', false) ? true : null }, h('summary', { class: 'fold-s', text: 'Question info' }), info);
      fold.addEventListener('toggle', () => ls.set('satf.qinfo', fold.open));
      return h('div', { class: 'rn-details-w' }, h('dl', { class: 'rn-details' },
        row('Why this one', !challenge && !masked ? it.why || qq.why : null),
        row('You and this type', d.you || null),
        row('Everyone', !answered || inTail('.v-crowd') ? null : d.everyone || (!challenge ? 'Not enough answers yet' : null)),
        row('Formula', !answered || inTail('.v-formula') ? null : d.formula || null)), fold);
    }
    function directions(first) {
      if (first && directionsSheet.skipped()) return null;
      return directionsSheet({ first, subject: o.subject });
    }
    function refreshNotes() {
      notesB.hidden = !(annotateOn || noteCount());
      notesB.querySelector('.tl').textContent = noteCount() ? `Notes ${noteCount()}` : 'Notes';
      if (slotTabsApi) slotTabsApi.count('notes', noteCount() || null);
      if (!slot.hidden && slotTab === 'notes') { const box = slotBody.querySelector('.rn-notes'); if (box && !box.contains(doc.activeElement)) paintSlot(); }
    }

    /* ---------------- More */
    function more() {
      if (!UI.menu) return false;
      const items2 = [];
      const pref = (key, label, v) => ({ label, checked: !!v, onClick: () => { prefs[key] = !v; emit('pref', key, prefs[key]); applyPref(key); } });
      if (exam) {
        if (condChip) items2.push({ head: h('p', { class: 'help', 'data-nofold': '', text: `${condChip.textContent}. ${condChip.title}` }) });
        if (cfg.dirs) items2.push({ label: 'Directions', icon: icon('ref', 18), onClick: () => directions() });
        items2.push({ label: 'Keyboard shortcuts', kbd: '?', onClick: () => shortcuts() });
        const size = doc.documentElement.dataset.text || ls.get('satf.textsize', 'normal') || 'normal';
        items2.push({ group: 'Text size' });
        [['small', 'A− small'], ['normal', 'A normal'], ['large', 'A+ large']].forEach(([v, lab]) => items2.push({ label: lab, radio: 'text', checked: size === v, onClick: () => textSize(v) }));
        if (training) {
          if (o.pace) items2.push(pref('test_pace', 'Pace guide', o.pace && prefs.test_pace !== false));
          items2.push(pref('test_confidence', 'Confidence tags', cfg.conf));
        }
        items2.push({ label: 'Notes', icon: icon('note', 18), kbd: 'O', onClick: () => openSlot('notes') });
        if (cfg.scratch) items2.push({ label: 'Scratch', icon: icon('pen', 18), kbd: 'Shift+L', onClick: () => toggleScratch() });
        if (coarse()) items2.push({ label: 'Use the answer pad', checked: ls.get('satf.pad', true) !== false, onClick: () => { const v = !(ls.get('satf.pad', true) !== false); ls.set('satf.pad', v); toast(v ? 'The answer pad shows on grid-ins' : 'The keyboard shows on grid-ins'); } });
        if (coarse()) items2.push({ head: h('p', { class: 'help', text: 'Hold an option to cross it out (not while highlighting)' }) });
        // a page without Review or reports (the /mock/ portal) passes no on.save / on.report: those items stay out
        if (view === 'q' && at >= 0 && on.save) {
          items2.push({ group: 'This question' });
          items2.push({ label: 'Save to Review', icon: icon('bookmark', 18), checked: !!(items.get(at) || {}).saved, close: true, onClick: () => toggleSave() });
        }
        if (on.report) items2.push({ label: `Report a problem with question ${(cells[at] || {}).n ?? at + 1}`, icon: icon('report', 18), kbd: 'R', onClick: () => report() });
        items2.push({ separator: true });
        items2.push({ label: 'Hand in this module…', onClick: () => openReview() });
        items2.push({ label: exitL, onClick: () => exit() });
        if (on.discard) items2.push({ label: 'Discard this test…', onClick: () => discard() });
      } else {
        if (view === 'q' && at >= 0) {
          items2.push({ group: 'This question' });
          // a phone's strip keeps Eliminate and Note: Highlight and Details are here
          if (phone() && annB) items2.push({ label: 'Highlight', icon: icon('marker', 18), kbd: 'L', checked: annotateOn, close: true, onClick: () => toggleAnnotate() });
          if (phone() && detB) items2.push({ label: 'Details', icon: icon('info', 18), kbd: 'V', onClick: () => openDetails() });
          items2.push({ label: 'Report a problem', icon: icon('report', 18), kbd: 'R', onClick: () => report() });
          if (attB && !attB.hidden) items2.push({ label: 'Attempt history', meta: +(items.get(at) || {}).attempts || undefined, icon: icon('history', 18), kbd: 'Y', onClick: () => history() });
        }
        const setItems = typeof o.more === 'function' ? o.more([], run) : o.more || [];
        if (setItems.length) { if (items2.length) items2.push({ separator: true }); items2.push({ group: 'This set' }, ...setItems); }
        if (items2.length) items2.push({ separator: true });
        items2.push({ group: 'Settings' });
        items2.push(pref('first_tap', 'Answer on first tap', prefs.first_tap));
        items2.push(pref('open_explanations', 'Always open explanations', prefs.open_explanations));
        items2.push(pref('option_reasons', 'Show every option’s mistake', prefs.option_reasons !== false));
        items2.push(pref('show_stopwatch', 'Show question stopwatch', prefs.show_stopwatch !== false));
        items2.push(pref('pace_alert', 'Pace alert', prefs.pace_alert !== false));
        items2.push({ label: 'Ask how sure on Check', checked: prefs.confidence !== 'off', onClick: () => { prefs.confidence = prefs.confidence === 'off' ? 'ask' : 'off'; emit('pref', 'confidence', prefs.confidence); applyPref('confidence'); } });
        if (mathTool('calc')) {
          items2.push({ group: 'Calculator opens' });
          [['closed', 'Closed'], ['dock', 'Docked'], ['float', 'Floating']].forEach(([v, lab]) => items2.push({ label: lab, radio: 'calc', checked: (prefs.calc_mode || 'closed') === v, onClick: () => { prefs.calc_mode = v; emit('pref', 'calc_mode', v); } }));
        }
        if (coarse()) items2.push({ head: h('p', { class: 'help', text: 'Hold an option to cross it out (not while highlighting)' }) });
        items2.push({ separator: true });
        items2.push({ label: 'Keyboard shortcuts', kbd: '?', onClick: () => shortcuts() });
        items2.push({ label: 'End set now', onClick: () => { leave('finish'); emit('finish', 'now'); } });
      }
      UI.menu(moreB, items2, { label: 'More', align: 'end' });
      return true;
    }
    function applyPref(key) {
      if (key === 'show_stopwatch' || key === 'pace_alert') paintWatch();
      if (key === 'confidence' && splitCtl) { splitCtl.el.remove(); splitCtl = null; syncFoot(); }
      if (key === 'option_reasons' && ws) ws.el.classList.toggle('why-off', prefs.option_reasons === false);
    }
    function textSize(v) {
      doc.documentElement.dataset.text = v === 'normal' ? '' : v;
      if (v === 'normal') delete doc.documentElement.dataset.text;
      ls.set('satf.textsize', v);
      emit('pref', 'text', v);
      if (scr) scr.redraw();
    }
    function shortcuts() {
      if (UI.keys && UI.keys.sheet) return UI.keys.sheet();
      if (!UI.sheet) return null;
      const rows = [];
      keyRegs.forEach(r => Object.entries(r.map).forEach(([k, b]) => { const d = b.does || ''; const row = rows.find(x => x.does === d); if (row) row.keys.push(k); else rows.push({ does: d, keys: [k] }); }));
      // an object lists 1-4 before the letters: A-D first, then the digits
      rows.forEach(r => r.keys.sort((a, b) => /^\d$/.test(a) - /^\d$/.test(b) || a.localeCompare(b)));
      return UI.sheet({ title: 'Keyboard shortcuts', size: 'm', body: b => b.append(h('table', { class: 'table compact' }, h('tbody', {}, rows.map(r => h('tr', {}, h('td', {}, r.keys.map(k => h('kbd', { class: 'kbd', text: k.replace('Arrow', '').replace('Left', '←').replace('Right', '→') }))), h('td', { text: r.does })))))) });
    }

    /* ---------------- exit, pause, time's up, discard */
    function exit() {
      leave('exit');
      if (!UI.sheet) return emit('exit', exam ? 'save' : 'keep');
      if (exam) {
        // o.exitText: a page whose clock never stops (the /mock/ portal) says so in its own words
        const text = o.exitText || (training ? 'Save and exit? The clock stops until you come back, and this test waits under In progress on Tests.'
          : 'Save and exit? The clock stops until you come back. This sitting keeps its score but won’t rank.');
        return UI.sheet({ title: o.exitText ? `${exitL} the test?` : 'Save and exit?', size: 's', body: b => {
          b.append(h('p', { text }));
          if (on.remind) b.append(h('button', { type: 'button', class: 'quiet', text: 'Remind me tonight', onclick: () => emit('remind') }));
        }, actions: [{ label: 'Keep going' }, { label: o.exitText ? exitL : training ? 'Save and exit' : 'Pause and exit', primary: true, onClick: () => { emit('exit', 'save'); } }] });
      }
      const t = tally(cells);
      if (!t.answered) return emit('exit', 'quiet');
      const pausable = cfg.pause && timerApi && timerApi.timed;
      return UI.sheet({ title: 'Leave this set?', size: 's', body: b => {
        b.append(h('p', { text: `${t.answered} answered${total !== null ? ` of ${total}` : ''}. It stays in your history either way.` }));
        if (challenge) b.append(h('p', { class: 'help', text: 'The clock keeps running while you are away.' }));
      }, actions: [
        { label: 'Cancel', quiet: true },
        { label: 'End and see summary', onClick: () => { emit('exit', 'end'); } },
        { label: pausable ? 'Pause and keep for later' : 'Keep it for later', primary: true, onClick: () => { emit('exit', pausable ? 'pause' : 'keep'); } },
      ] });
    }
    async function pause() {
      if (!cfg.pause || !timerApi || view !== 'q') return false;
      leave('pause');
      try { await emit('pause'); } catch (_) { toast('Couldn’t pause. Try again.'); return true; }
      showPaused();
      return true;
    }
    function showPaused() {
      timerApi.pause();
      view = 'paused';
      qArea.hidden = true;
      rail.hidden = true;
      const resume = h('button', { type: 'button', class: 'pill', text: 'Resume', onclick: () => resumeRun() });
      screenEl.replaceChildren(h('div', { class: 'rn-paused' }, h('span', { class: 'rn-paused-ic', 'aria-hidden': 'true' }, icon('pause', 28)), h('h1', { class: 'h2', text: 'Paused' }), h('p', { class: 'rn-paused-t', text: `${mmssLeft(timerApi.left)} left` }), h('p', { class: 'meta', 'data-nofold': '', text: 'The questions are hidden while the clock is stopped.' }), resume));
      screenEl.hidden = false;
      [fLeft, fMid, fRight].forEach(x => { x.hidden = true; });
      resume.focus();
      emit('view', 'paused', at);
    }
    async function resumeRun() {
      try { await emit('resume'); } catch (_) { toast('Couldn’t resume. Try again.'); return; }
      timerApi.resume();
      view = 'q';
      screenEl.hidden = true; screenEl.replaceChildren();
      qArea.hidden = false; rail.hidden = false;
      [fLeft, fMid, fRight].forEach(x => { x.hidden = false; });
      visStart = performance.now();
      if (ws) ws.focus();
      emit('view', 'q', at);
    }
    function timeUp() {
      leave('timeup');
      try { const d = UI.sheet && UI.sheet.top && UI.sheet.top(); if (d && d.close) d.close(); } catch (_) {}
      if (navPop) { try { navPop.close(); } catch (_) {} navPop = null; }
      if (UI.calc && UI.calc.isOpen) UI.calc.close();
      if (ann) ann.closeBar();
      if (!exam && UI.sheet) {
        const t = tally(cells);
        const unans = total !== null ? total - t.answered : t.unanswered + t.skipped;
        UI.sheet({ title: 'Time’s up', size: 's', dismiss: false,
          body: b => b.append(h('p', { text: `${t.answered} answered, ${Math.max(0, unans)} unanswered. Every answer you gave is saved.` })),
          actions: [{ label: 'See summary', primary: true, onClick: () => { emit('finish', 'timeup'); } }] });
      }
      emit('timeUp');
    }
    async function discard() {
      if (!UI.confirm) return emit('discard');
      const ok = await UI.confirm({ title: 'Discard this test?', text: 'Your answers in this sitting are deleted and it won’t count anywhere. This can’t be undone.', confirm: 'Discard', destructive: true });
      if (ok) emit('discard');
    }

    /* ---------------- nudges (X4, Training) and the pace delta (X3, P16) */
    let sunkShown = false, lastMinute = false, lastMinuteAt = -1;
    const cps = new Set();
    function nudge(text, actions = [], kind) {
      if (!text) { nudgeEl.hidden = true; nudgeEl.replaceChildren(); return; }
      nudgeEl.replaceChildren(h('p', { text }), h('div', { class: 'rn-nudge-acts' }, actions.map(a => h('button', { type: 'button', class: a.primary ? 'btn sm' : 'quiet sm', text: a.label, onclick: () => { a.run(); } }))));
      nudgeEl.hidden = false;
      say(text);
      if (kind) emit('nudge', { kind, qid: (q() || {}).id, at: Math.round(timerApi && Number.isFinite(timerApi.left) ? timerApi.left : 0) });
    }
    function budgetAt(i) { return cfg.pace ? o.pace.budget_s[i] * 1000 : +((items.get(i) || {}).q || {}).budget_ms || paceMs; }
    function tick() {
      if (dead || view !== 'q' || !ws) return;
      paintWatch();
      if (!cfg.nudges || !timerApi || !timerApi.timed) return;
      const c = cells[at] || {};
      const unans = c.status !== 'answered';
      if (!sunkShown && unans && msAt(at) > Math.max(2 * budgetAt(at), 150000) && !(c._sunk)) {
        sunkShown = true; c._sunk = true;
        nudge(`${msx(msAt(at))} on this one. Your budget for it is ${msx(budgetAt(at))}. Mark it and come back?`,
          [{ label: 'Mark and next', primary: true, run: () => { setMark(at, true); nudge(null); next(); } }, { label: 'Keep going', run: () => nudge(null) }], 'time_sink');
      }
      const left = timerApi.left;
      const blanks = cells.map((x, i) => ({ x, i })).filter(y => y.x.status !== 'answered' && y.x.status !== 'future');
      if (!lastMinute && left <= 60 && blanks.length) {
        lastMinute = true;
        const cycle = () => { const nx = blanks.map(y => y.i).find(i => i > lastMinuteAt) ?? blanks[0].i; lastMinuteAt = nx; pick(nx); };
        nudge(`${blanks.length} unanswered. A guess can’t cost you.`, [{ label: 'Next blank', primary: true, run: cycle }], 'last_minute');
      }
    }
    const tickT = setInterval(tick, 1000);
    cleanups.push(() => clearInterval(tickT));
    function paceDelta() {
      if (!timerApi || !timerApi.timed) return;
      if (exam) {
        if (!cfg.pace) return;
        const b = o.pace.budget_s;
        const dur = o.pace.duration_s || b.reduce((a, x) => a + x, 0) + (o.pace.reserve_s || 0);
        const elapsed = dur - timerApi.left;
        const planned = cells.reduce((a, c, i) => a + (c.status === 'answered' ? (b[i] || 0) : 0), 0);
        const d = planned - elapsed;
        timerApi.delta(Math.abs(d) < 5 ? 'on pace' : `${d >= 0 ? '+' : ''}${mmss(Math.abs(d))} ${d >= 0 ? 'ahead' : 'behind'}`);
        // checkpoint toasts at the module's thirds (after Q7 and Q14; R&W after Q9 and Q18)
        CHECKS.forEach(k => {
          if (cps.has(k) || at < k) return;
          const by = b.slice(0, k).reduce((a, x) => a + x, 0);
          const behind = elapsed - by;
          cps.add(k);
          if (behind > 120) toast(`${mmss(behind)} behind at Q${k + 1}. Mark anything past 2:00 and come back.`, { ms: 6000 });
        });
        return;
      }
      // practice (P16): answered budgets minus the time spent on them, and the hard ones left
      let d = 0, hard = 0;
      cells.forEach((c, i) => {
        if (answeredish(c.status) && c.status !== 'future') d += (+c.budget_ms || budgetAt(i)) - msAt(i);
        else if (c.tier === 'hard') hard++;
      });
      const txt = `${Math.abs(d) < 5000 ? 'on pace' : `${mmss(Math.abs(d) / 1000)} ${d >= 0 ? 'ahead of pace' : 'behind'}`}${hard ? ` · ${hard} Hard left` : ''}`;
      timerApi.delta(txt);
    }
    if (cfg.pace) { const pt = setInterval(() => { paceDelta(); if (view === 'q') paintRail(); }, 5000); cleanups.push(() => clearInterval(pt)); }

    /* ---------------- time on the question: visible and focused only; every 30 s and on leaving */
    const onVis = () => {
      if (view !== 'q' || at < 0) return;
      if (doc.hidden) {
        if (visStart !== null) { const d = performance.now() - visStart; timeAt.set(at, (timeAt.get(at) || 0) + d); if (cells[at]) cells[at].ms = Math.round(timeAt.get(at)); emit('time', at, Math.round(d), 'hidden'); }
        visStart = null;
        if (exam && timerApi && timerApi.timed && !timerApi.paused) { away.n++; away.at = performance.now(); }
      } else {
        visStart = performance.now();
        if (away.at) { away.ms += performance.now() - away.at; away.at = null; emit('away', { away_ms: Math.round(away.ms), away_n: away.n }); }
      }
    };
    const away = { n: 0, ms: 0, at: null };
    doc.addEventListener('visibilitychange', onVis);
    cleanups.push(() => doc.removeEventListener('visibilitychange', onVis));
    const flushT = setInterval(() => {
      if (view !== 'q' || at < 0 || visStart === null) return;
      const d = performance.now() - visStart;
      if (d < 30000) return;
      timeAt.set(at, (timeAt.get(at) || 0) + d);
      visStart = performance.now();
      emit('time', at, Math.round(d), 'tick');
    }, 5000);
    cleanups.push(() => clearInterval(flushT));
    const onHide = () => leave('pagehide');
    addEventListener('pagehide', onHide);
    cleanups.push(() => removeEventListener('pagehide', onHide));
    if (o.guardLeave) {
      const guard = e => { if (timerApi && timerApi.timed && !timerApi.paused && view !== 'done') { e.preventDefault(); e.returnValue = ''; } };
      addEventListener('beforeunload', guard);
      cleanups.push(() => removeEventListener('beforeunload', guard));
    }
    if (o.fullscreen && doc.fullscreenEnabled) {
      const fs = () => {
        if (doc.fullscreenElement || view === 'done') return;
        if (guarded()) emit('integrity', { kind: 'fullscreen', ms: 0, at });
        if (UI.banner) UI.banner('fullscreen', 'You left fullscreen.', [{ label: 'Return to fullscreen', onClick: () => { try { doc.documentElement.requestFullscreen(); } catch (_) {} } }], { dismiss: true });
      };
      doc.addEventListener('fullscreenchange', fs);
      cleanups.push(() => doc.removeEventListener('fullscreenchange', fs));
    }

    /* ---------------- integrity: a test (or a strict contest, o.integrity) while its clock runs. Leaving
       the window (another app or window while the tab stays visible, or the tab hidden) is timed and told
       to the student on return; copying the question and pasting are blocked. Each event goes out through
       on.integrity {kind: blur | hidden | fullscreen | copy | paste, ms, at} for the teacher's view. */
    // a strict contest's answer clock lives on the server (the practice runner counts up), so o.integrity guards without a countdown
    function guarded() { return (exam || !!o.integrity) && !!timerApi && (timerApi.timed || !!o.integrity) && !timerApi.paused && view !== 'done'; }
    const igWhat = exam ? 'test' : 'contest';
    const ig = { n: 0, out: null };
    function igTell(text) {
      igEl.replaceChildren(h('span', { text }), h('button', { type: 'button', class: 'quiet sm', text: 'Got it', onclick: () => { igEl.hidden = true; } }));
      igEl.hidden = false;
    }
    function igLeave(kind) { if (guarded() && !ig.out) ig.out = { kind, t: performance.now() }; }
    function igBack() {
      if (!ig.out) return;
      const { kind, t } = ig.out;
      ig.out = null;
      const ms = Math.round(performance.now() - t);
      if (kind === 'blur' && ms < 400) return;          // a flicker (a system prompt), not leaving
      ig.n++;
      emit('integrity', { kind, ms, at });
      igTell(`You left the ${igWhat} ${ig.n === 1 ? 'once' : `${ig.n} times`} (this time ${mmss(ms / 1000)}). Each time is recorded, and your teacher sees it.`);
    }
    // focus that moves into our own frame (the calculator) is not leaving: the document still has focus
    const onBlur = () => setTimeout(() => { if (!doc.hasFocus() && !doc.hidden) igLeave('blur'); }, 150);
    const onFocus = () => { if (ig.out && ig.out.kind === 'blur') igBack(); };
    const onIgVis = () => {
      if (doc.hidden) { if (guarded()) ig.out = { kind: 'hidden', t: ig.out ? ig.out.t : performance.now() }; }
      else if (ig.out && ig.out.kind === 'hidden') igBack();
    };
    addEventListener('blur', onBlur);
    addEventListener('focus', onFocus);
    doc.addEventListener('visibilitychange', onIgVis);
    cleanups.push(() => { removeEventListener('blur', onBlur); removeEventListener('focus', onFocus); doc.removeEventListener('visibilitychange', onIgVis); });
    const block = (kind, text) => e => {
      if (!guarded()) return;
      e.preventDefault();
      emit('integrity', { kind, ms: 0, at });
      toast(text);
    };
    const onCopy = block('copy', `Copying is off during the ${igWhat}. The attempt is recorded.`);
    const onPaste = block('paste', `Pasting is off during the ${igWhat}. The attempt is recorded.`);
    const onMenu = e => { if (guarded() && e.target.closest('.rn-q, .rn-passage')) e.preventDefault(); };   // no "Search for ..." on the question
    const onDrag = e => { if (guarded()) e.preventDefault(); };
    root.addEventListener('copy', onCopy);
    root.addEventListener('cut', onCopy);
    root.addEventListener('paste', onPaste);
    root.addEventListener('contextmenu', onMenu);
    root.addEventListener('dragstart', onDrag);

    /* ---------------- the save status (#saved) */
    function paintSaved(info) {
      if (!info) { savedEl.textContent = ''; return; }
      savedEl.replaceChildren(h('span', { text: info.text || '' }));
      savedEl.dataset.state = info.state || '';
      if (info.state === 'error' && info.retry) savedEl.append(' · ', h('button', { type: 'button', class: 'qlink', text: 'Retry', onclick: () => info.retry() }));
      if (cyw && view === 'review') cyw.update(null, { saving: info });
      root.classList.toggle('rn-unsaved', info.state === 'offline' || info.state === 'error');
    }
    if (o.queue && o.queue.onStatus) cleanups.push(o.queue.onStatus(paintSaved));

    /* ---------------- phone: swipe the column for Back and Next (X6) */
    (() => {
      let s = null;
      qArea.addEventListener('pointerdown', e => {
        if (e.pointerType !== 'touch' || !phone()) return;
        if (annotateOn || scratchOn || e.target.closest('.q-table, .calc, textarea, input')) return;
        s = { x: e.clientX, y: e.clientY, t: performance.now() };
      });
      qArea.addEventListener('pointerup', e => {
        if (!s) return;
        const dx = e.clientX - s.x, dy = e.clientY - s.y;
        s = null;
        const sel = getSelection && getSelection();
        if (sel && !sel.isCollapsed) return;
        if (Math.abs(dx) < 64 || Math.abs(dy) > Math.abs(dx) * Math.tan(Math.PI / 6)) return;
        if (dx < 0) { if (!canForward()) return; slide('l'); next(); }
        else if (at > 0 || queue) { slide('r'); back(); }
      });
      qArea.addEventListener('pointercancel', () => { s = null; });
      const slide = d => { if (still()) return; qHost.classList.remove('rn-slide-l', 'rn-slide-r'); void qHost.offsetWidth; qHost.classList.add('rn-slide-' + d); };
    })();

    /* ---------------- keys (2.8, R43): question actions in 'runner', tools and moving in 'session' */
    const inQ = () => view === 'q' && !!ws;
    const wsKey = e => (inQ() && ws.key(e) ? undefined : false);
    const qmap = {};
    ['A', 'C', 'D', '1', '2', '3', '4'].forEach(k => { qmap[k] = { does: 'Choose A–D or 1–4', run: wsKey }; });
    qmap.B = { id: 'save', does: 'Choose A–D or 1–4', run: e => {
      if (!inQ()) return false;
      if (!exam && ws.answered()) { const r = ws.el.querySelector('.qa-save'); if (r) { r.click(); return; } return false; }
      return wsKey(e);
    } };
    ['A', 'B', 'C', 'D'].forEach(k => { qmap['Shift+' + k] = { does: 'Strike or unstrike A–D', run: wsKey }; });
    qmap.Enter = { does: exam ? 'Next' : 'Check, Next, or Save & next', run: e => {
      if (e.target && e.target.closest && e.target.closest('button, a, textarea, select, [role=radio], [role=tab], summary, input:not(.grid-in input)')) return false;
      if (view === 'review') { const g = screenEl.querySelector('.cyw-go:not(:disabled)'); if (g) { g.click(); return; } return false; }
      if (!inQ()) return false;
      if (exam) { next(); return; }
      if (ws.key(e)) return;
      if (ws.answered() || endMode || (cells[at] || {}).status === 'skipped') { next(); return; }
      return false;
    } };
    if (!exam) qmap['Shift+Enter'] = { does: 'Check as Unsure', run: e => (inQ() && !(e.target.closest && e.target.closest('textarea')) && ws.key(e) ? undefined : false) };
    qmap.E = { does: 'Eliminate mode', run: e => { const r = wsKey(e); if (r !== false) paintQ(); return r; } };
    qmap.M = { id: 'mark', does: 'Mark for review', run: () => (inQ() ? (setMark(at), undefined) : false) };
    qmap.O = { id: 'note', does: 'My note', run: () => (inQ() ? (openNote(noteB || addNote), undefined) : false) };
    qmap.R = { id: 'report', does: 'Report a problem', run: () => (inQ() ? (report(), undefined) : false) };
    if (exam) {
      if (cfg.conf) qmap.K = { does: 'Confidence: Sure, Unsure, Guess, none', run: () => (inQ() ? (cycleConf(), undefined) : false) };
    } else {
      qmap.I = { id: 'guess', does: 'Check as Guess', run: wsKey };
      qmap.S = { does: 'Skip for now', run: wsKey };
      qmap.W = { does: 'Hint', run: wsKey };
      qmap.V = { id: 'details', does: 'Details', run: () => (inQ() ? (openDetails(), undefined) : false) };
      qmap.Y = { id: 'history', does: 'Attempt history', run: () => (inQ() && (ws.answered() || +(items.get(at) || {}).attempts) ? (history(), undefined) : false) };
      const act = id => () => { if (!inQ() || !ws.answered()) return false; const btn = ws.el.querySelector(id === 'twin_menu' ? '.q-actions .split.twin .split-caret' : '.q-actions .split.twin > :first-child'); if (!btn) return false; btn.click(); return undefined; };
      qmap.T = { id: 'twin', does: 'Twin: another of the same kind', run: act('twin') };
      qmap['Shift+T'] = { id: 'twin_menu', does: 'Twin menu', run: act('twin_menu') };
      qmap['Shift+G'] = { id: 'desmos', does: 'Show me in Desmos', run: () => { const it = items.get(at) || {}; const dz = it.fb && it.fb.desmos; if (!inQ() || !dz || !UI.calc || !UI.calc.walkthrough) return false; UI.calc.walkthrough(dz); return undefined; } };
    }
    const tmap = {
      ArrowLeft: { does: 'Back', run: () => { if (view === 'review') return false; back(); } },
      ArrowRight: { does: 'Next', run: () => { if (view !== 'q' || !canForward()) return false; next(); } },
      N: { does: 'Navigator', run: () => (view === 'q' || view === 'review' ? (toggleNav(), undefined) : false) },
      G: { does: 'Calculator', run: () => (toggleCalc() ? undefined : false) },
      F: { does: 'Reference (formula sheet)', run: () => {
        if (!mathTool('ref')) return false;
        // P24: after the reveal, at the formula this question used
        const f = ((items.get(at) || {}).fb || {}).formula;
        const id = Array.isArray(f) ? (f.find(x => x && x.on_sheet && x.id) || {}).id : null;
        toggleRef(id ? { highlight: id } : {});
      } },
      L: { does: exam ? 'Highlights & Notes' : 'Highlight', run: () => (view === 'q' && toggleAnnotate() ? undefined : false) },
      H: { does: 'Hide or show the timer', run: () => (timerApi ? (timerApi.hide(!timerApi.hidden), undefined) : false) },
      'Shift+R': { does: 'Check your work', run: () => (view === 'q' ? (openReview(), undefined) : false) },
      U: { does: 'Next unanswered', run: () => (view === 'q' ? (jumpNext('unanswered'), undefined) : false) },
      'Shift+M': { does: 'Next marked', run: () => (view === 'q' ? (jumpNext('flag'), undefined) : false) },
      Escape: { does: 'Close', run: () => {
        if (!slot.hidden && slotFloat) { closeSlot(true); return; }
        if (scratchOn) { toggleScratch(); return; }
        if (queue) { stopQueue(); return; }
        return false;
      } },
    };
    if (cfg.scratch) tmap['Shift+L'] = { does: 'Scratch', run: () => (view === 'q' && toggleScratch() ? undefined : false) };
    if (!(UI.keys && UI.keys.register)) tmap['?'] = { does: 'Keyboard shortcuts', run: () => { shortcuts(); } };   // ui.js binds ? globally once it has UI.keys
    if (cfg.pause && o.clock) tmap.P = { does: 'Pause', run: () => (view === 'q' ? (pause(), undefined) : false) };
    const keyRegs = [{ map: qmap }, { map: tmap }];
    const regs = [];
    try { regs.push(keyScope('runner', qmap, { label: 'Question' })); } catch (e) { console.warn(e.message); }
    try { regs.push(keyScope('session', tmap, { label: exam ? 'Test window' : 'This set' })); } catch (e) { console.warn(e.message); }

    /* ---------------- the api */
    const run = {
      el: root,
      get at() { return at; },
      get ws() { return ws; },
      get view() { return view; },
      get cells() { return cells; },
      get queueing() { return queue ? { list: queue.list.slice(), k: queue.k } : null; },
      timer: timerApi,
      show(i, it) { items.set(i, it); show(i, it); },
      go, next, back,
      item(i, patch) { const it = items.get(i); if (it) Object.assign(it, patch); else items.set(i, Object.assign({}, patch)); if (i === at) paintQ(); },
      cell(i, patch) { cells[i] = Object.assign(cells[i] || { n: i + 1, status: 'unanswered' }, patch); paintRail(); if (i === at) { paintQ(); syncFoot(); } if (navApi) navApi.update(cells, at); if (cyw) cyw.update(cells); },
      setCells(list, n) { cells = list.map((c, i) => Object.assign({ n: i + 1, status: 'unanswered' }, c, { current: i === at })); if (n !== undefined) total = n; paintRail(); syncFoot(); },
      addSlot(c = {}, budget_s, why) { cells.push(Object.assign({ n: cells.length + 1, status: 'future', _added: true }, c)); renumber(); if (total !== null) total++; paintRail(); syncFoot(); if (timerApi && budget_s) timerApi.add(budget_s, why); },
      // G9: the next question rendered while the verdict shows; Next swaps it in
      preload(i, it) {
        if (!it || !it.q || pre.has(i) || dead) return;
        items.set(i, items.get(i) || it);
        pre.set(i, { it, ws: mountWs(i, it, true) });
      },
      discardPreload(i) { const p = pre.get(i); if (p && p.ws) try { p.ws.destroy(); } catch (_) {} pre.delete(i); if (items.get(i) && !items.get(i).fb) items.delete(i); },
      review: openReview,
      closeReview,
      navigator: toggleNav,
      queue: startQueue,
      screen(node, footNodes) {
        leave('screen');
        view = node ? 'screen' : 'q';
        if (!node) { reviewOff(); screenEl.hidden = true; qArea.hidden = false; rail.hidden = false; [fLeft, fMid, fRight].forEach(x => { x.hidden = false; }); footAlt.hidden = true; return; }
        qArea.hidden = true; rail.hidden = true;
        screenEl.replaceChildren(node); screenEl.hidden = false;
        [fLeft, fMid, fRight].forEach(x => { x.hidden = !!footNodes; });
        footAlt.replaceChildren(...[].concat(footNodes || []));
        footAlt.hidden = !footNodes;
      },
      done() { view = 'done'; leave('done'); },
      directions,
      say,
      banner(text, actions) { nudge(text, actions || []); },
      status: paintSaved,
      reveal(fb) { if (ws) ws.reveal(fb); },
      refAt(id) { toggleRef({ highlight: id }); },
      layout,
      destroy() {
        if (dead) return;
        leave('destroy');
        dead = true;
        destroyWs();
        pre.forEach(p => { try { p.ws.destroy(); } catch (_) {} });
        pre.clear();
        regs.forEach(r => { try { r.unregister(); } catch (_) {} });
        cleanups.splice(0).forEach(f => { try { f(); } catch (_) {} });
        if (timerApi) timerApi.destroy();
        if (UI.calc && UI.calc.dock) UI.calc.dock(null);
        root.remove();
      },
    };

    /* ---------------- start */
    layout();
    paintRail();
    const start = o.at ?? (Number.isInteger(ls.get(`satf.pos.${sid}`, null)) ? ls.get(`satf.pos.${sid}`, null) : 0);
    const first = Math.max(0, Math.min(start, total === null ? start : total - 1));
    if (items.get(first)) show(first, items.get(first));
    else if (on.load) go(first, 'start');
    if (o.resumed) toast('Picked up where you left off');
    if (o.clock && o.clock.paused && cfg.pause) setTimeout(() => { if (!dead) showPaused(); }, 0);
    if (prefs.calc_mode && prefs.calc_mode !== 'closed' && cfg.calc && UI.calc && !UI.calc.isOpen) UI.calc.open({ mode: prefs.calc_mode === 'float' ? 'float' : undefined, focus: false });
    return run;
  }

  /* ------------------------------------------------------------ between modules (Tests 4.6, X11)
     UI.between(host, {conditions, seconds, stats: {answered, of, marked, used_s, away_s}, next, route,
       cells, labels(i), predict, extra, onPredict(list), onBegin({between_ms, auto}), onExit()})
       -> {el, stop(), busy(on)}
     Test-day: a 60 s countdown ("Module 2 starts in 0:48", announced at 0:30 and 0:10) that
     begins module 2 by itself at 0:00, with the prediction grid inside it. Training: no countdown.
     UI.predictSheet(cells, {labels, value, onDone(list)}) is the same grid in a sheet, for after
     the final Hand in. */
  function predictGrid(host, cells, o = {}) {
    const picked = new Set(o.value || []);
    const box = h('div', { class: 'rn-predict' });
    box.append(h('p', { class: 'rn-predict-h' }, h('b', { text: 'Which do you think you missed?' }), h('span', { class: 'meta', text: ' (optional)' })));
    const grid = h('div', { class: 'cell-grid rn-predict-grid', role: 'group', 'aria-label': 'Tap the ones you think you missed' });
    cells.forEach((c, i) => {
      const answered = c.status === 'answered' || answeredish(c.status);
      const label = o.labels ? o.labels(i) : '';
      const b = h('button', { type: 'button', class: 'rn-pcell', 'aria-pressed': String(picked.has(i)), disabled: answered ? null : true,
        'aria-label': `Question ${c.n ?? i + 1}${label ? ', ' + label : ''}${answered ? '' : ', unanswered'}` },
        h('span', { class: 'n', text: c.n ?? i + 1 }), label ? h('span', { class: 'rn-pcell-l', text: label }) : null);
      b.addEventListener('click', () => { picked.has(i) ? picked.delete(i) : picked.add(i); b.setAttribute('aria-pressed', String(picked.has(i))); count.textContent = picked.size ? `Think I missed: ${picked.size}` : ''; });
      grid.append(b);
    });
    const count = h('p', { class: 'meta rn-predict-n', 'aria-live': 'polite' });
    box.append(grid, count);
    if (host) host.append(box);
    return { el: box, value: () => [...picked].sort((a, b) => a - b) };
  }
  function predictSheet(cells, o = {}) {
    if (!UI.sheet) return null;
    let g = null;
    return UI.sheet({ title: 'Which do you think you missed?', size: 'l', body: b => { g = predictGrid(b, cells, o); g.el.querySelector('.rn-predict-h').remove(); b.prepend(h('p', { class: 'help', text: 'Optional, about 20 seconds. Tap the ones you think you got wrong; your report compares.' })); },
      actions: [{ label: 'Skip', quiet: true, onClick: () => { if (o.onDone) o.onDone(null); } }, { label: 'Done', primary: true, kbd: 'Enter', onClick: () => { if (o.onDone) o.onDone(g.value()); } }] });
  }
  function between(host, o = {}) {
    const testDay = o.conditions !== 'training';
    const total = testDay ? (o.seconds ?? 60) : null;
    const t0 = performance.now();
    const st = o.stats || {};
    let iv = 0, done = false, said = new Set();
    const el = h('section', { class: 'rn-between', id: 'between', 'aria-labelledby': 'betweenH' });
    el.append(h('h1', { class: 'h1', id: 'betweenH', text: o.title || 'Module 1 is in' }));
    const live = h('p', { class: 'sr', 'aria-live': 'polite' });
    // one meta line, not four tiles: "12 of 22 answered · 2 left marked · 31:40 used · 0:00 away"
    const tiles = h('p', { class: 'meta rn-between-tiles' }, [st.answered !== undefined ? `${st.answered} of ${st.of} answered` : null,
      st.marked !== undefined && st.marked !== null ? `${st.marked} left marked` : null, st.used_s !== undefined ? `${mmss(st.used_s)} used` : null,
      `${mmss(st.away_s || 0)} away`].filter(Boolean).join(' · '));
    el.append(live);
    // Bluebook's break screen: the countdown is the screen's one figure (44px), its words beside it
    const clockT = testDay ? h('span', { class: 'num rn-between-t' }) : null;
    const clock = testDay ? h('div', { class: 'rn-between-clock', role: 'timer' }, h('span', { class: 'rn-between-l', text: 'Module 2 starts in ' }), clockT) : null;
    const bar = testDay ? h('span', { class: 'rn-between-bar' }, h('i')) : null;
    // nothing answered, nothing to predict: no grid of disabled cells
    const pred = o.predict !== false && o.cells && o.cells.some(c => answeredish(c.status)) ? predictGrid(null, o.cells, o) : null;
    // the screen's one primary, as on the full SAT's break screen (test.js), countdown or not
    const beginB = h('button', { type: 'button', class: 'pill rn-begin', text: testDay ? 'Begin module 2 now' : 'Begin module 2' });
    const card = h('div', { class: 'rn-between-card' });
    if (o.next) card.append(h('p', { class: 'rn-between-next', text: o.next }));
    if (o.route) card.append(h('p', { class: 'rn-between-route', text: o.route }));
    el.append(tiles);
    if (testDay) el.append(h('div', { class: 'rn-between-count' }, clock, bar, pred ? pred.el : null, beginB));
    el.append(card);
    if (!testDay) { if (pred) el.append(pred.el); if (o.extra) el.append(o.extra); el.append(beginB); }
    if (o.onExit) el.append(h('button', { type: 'button', class: 'quiet rn-between-exit', text: 'Save and exit', onclick: () => o.onExit() }));
    function begin(auto) {
      if (done) return;
      done = true;
      clearInterval(iv);
      if (pred && o.onPredict) o.onPredict(pred.value());
      beginB.disabled = true;
      beginB.textContent = 'Getting module 2 ready…';
      if (o.onBegin) o.onBegin({ between_ms: Math.round(performance.now() - t0), auto: !!auto });
    }
    beginB.addEventListener('click', () => begin(false));
    el.addEventListener('keydown', e => { if (e.key === 'Enter' && !(e.target.closest && e.target.closest('button, a, input, textarea'))) { e.preventDefault(); begin(false); } });
    function tick() {
      const left = Math.max(0, total - (performance.now() - t0) / 1000);
      const s = Math.ceil(left);
      const txt = mmss(s);
      if (clockT.textContent !== txt) clockT.textContent = txt;          // once a second, not on every 250 ms tick
      bar.firstChild.style.transform = `scaleX(${(left / total).toFixed(4)})`;   // a transform, not width: no layout per tick
      [30, 10].forEach(k => { if (s <= k && !said.has(k)) { said.add(k); live.textContent = `Module 2 starts in ${k} seconds`; } });
      if (left <= 0) begin(true);
    }
    if (testDay) { tick(); iv = setInterval(tick, 250); }
    if (host) host.append(el);
    setTimeout(() => { if (el.isConnected) { el.tabIndex = -1; el.focus({ preventScroll: true }); } }, 0);
    return { el, stop() { clearInterval(iv); done = true; }, busy(on) { beginB.disabled = !!on; if (!on) { done = false; beginB.textContent = testDay ? 'Begin module 2 now' : 'Begin module 2'; } } };
  }

  /* ------------------------------------------------------------ export */
  /* ------------------------------------------------------------ UI.review (R23)
     One player for a finished question: the report's dialog (Report 1.13), the Review pane
     (Review 8), Second look (SR3), Then vs now (SR7) and the walk (V2). Pure client: the page
     passes items and callbacks and files nothing itself; the inline twin and Again exactly run
     through UI.twinInline (R24's inline drill).

     UI.review(host, items, opts) -> player
       items  [{q, fb, n, module, subject, status, flag, saved, marked, reported, changed, ms, budget_ms,
               worth, conf, cause {cause, auto, evidence}, odds {you, at, avg}, crowd {n, rate,
               median_ms_right, level, rough}, mistake {status, owed, of, hits, fixed_at, label,
               relapses}, tries [{given_label, correct, reason, ms, hints}], path {struck, trail, first,
               ms, budget_ms, conf, conf_assumed}, marks, note, rule, tell, family {seen, right, mixed,
               repaired, recent [{result, ms, at, current}], line, verdict}, elsewhere [{skill}],
               story [{at, event, source, result, label, attempt}], summary {days_to_fix, answers,
               held_days}, challenge {rate, n, slot, top {label, share}}, sitting {label, href, at},
               new, diag_choices [{id, text}], seen, try, blank, session, attempt_id, trap_id, norm,
               links {fresh, exact}, details {...rows}, twin_body, again_body, strip}]
              A flat review row ({...question, given, answer, reasons, rationale, correct}) works too;
              an item without q is loaded through on.load(i). pair mode: [{then, now, change, label}].
       opts   mode       dialog (default) | pane | second | walk | pair
              at         the index to open (UI.review.at(items) reads #q=m1-7)
              filter     [indices] | fn(item, i); filterLabel ('incorrect' → "7 of 11 incorrect")
              hidden     start with answers hidden (the pane remembers it per viewer: satf.review.hidden)
              owner      the viewer owns the sitting (writes offered; default true)
              session, title, sitting {subjects}, hash (dialog: #q= and Back, default true),
              nKey       'miss' (default) | 'unseen' (Review's Redo, Due, Fixed tabs)
              actions    extra UI.questionActions ctx (axes, siblings, on {note, again, ...}); Save and Mark
                         live in the top bar (on.save, on.mark), so the row leaves them out
              prefs, axes, proveBody(item) (the walk's step 4), twinBody(item), step (the walk's resume),
              checkins (the walk's end card), keys (false: the page drives it), phoneDialog (pane: false
              keeps a phone in the page), listKey (the seen-this-visit set), historyOpen(row)
              on         load(i), show(i, item), close(i), seen(item), reanswer(item, answer, right) (without it
                         the pane files a hidden re-answer as a Repeat through a 1-question drill),
                         why(item, {diag | kind | guess}) -> {called, label}, rule(item, text | null),
                         second(item, answer, {conf, ms}) -> fb, walkAnswer(item, answer, meta) -> fb,
                         at(i, step, diag), story(item, node) -> item, related(item), spot(item),
                         share(item), help(item), addRedo(item), dismiss(item), startSecond(), showNow(item),
                         example(item) -> {question, feedback, trap_index}, twins(items), learn(items),
                         closed(item, fb), report(item, extra), history(item), save(item, on), mark(item, on),
                         note(item), twinAnswer(item, fb, n), again(items) (the walk's still-open), done(summary),
                         savedWhy(item, 'trick' | 'hard'), lucky(item) (the Save toast's chips, V3; default the API)
     player {el, at, item, ws, go(i), next(), prev(), nextMiss(), hide(on), update(i, patch),
             setItems(items), setFilter(f, label), close(), destroy()}
     UI.review.at(items) -> index for the page's #q= hash, or -1 */
  const RV_WORD = { correct: 'Correct', incorrect: 'Incorrect', unanswered: 'Not answered', blank: 'Not answered', fixed: 'Incorrect · fixed since',
    mixed: 'Right on a later try', repaired: 'Repaired', skipped: 'Skipped', voided: 'Voided', removed: 'Removed from scoring', repeat: 'Repeat', answered: 'Answered' };
  const RV_MISS = new Set(['incorrect', 'unanswered', 'blank', 'fixed', 'mixed', 'skipped']);
  const RV_REPORTED = { true: 'Reported', checking: 'Reported · being checked', confirmed: 'Checked: key confirmed', fixed: 'Fixed after a report', disputed: 'Disputed · being checked' };
  const RV_CAUSES = [['trap', 'Fell for a trap'], ['slip', 'Slip: I knew it'], ['misread', 'Misread the question'], ['clock', 'Ran out of time'], ['entry', 'Entered it wrong'], ['gap', 'Didn’t know how to start']];
  const RV_CAUSE_WORD = { trap: 'Trap', slip: 'Slip', misread: 'Misread', clock: 'Clock', entry: 'Entry', gap: 'Gap', changed: 'Changed' };
  const RULES = ['Reread what the question asks before choosing', 'Write the sign on its own line', 'Estimate first: does the answer fit?'];
  const RULES_RW = ['Reread what the question asks before choosing', 'Find the words in the passage that prove it', 'Cross out any choice that says more than the text'];
  const QF = ['id', 'type', 'stem', 'choices', 'latex', 'figure', 'figure_alt', 'table', 'table_title', 'text', 'topic', 'topic_name', 'skill', 'name', 'about', 'difficulty', 'level', 'template', 'seed', 'subject', 'number', 'repair'];
  const FBF = ['correct', 'given', 'answer', 'answer_index', 'reasons', 'rationale', 'accepted', 'steps', 'method', 'option_steps', 'diverge', 'wrong_step', 'about',
    'type_name', 'crowd', 'diagnosis', 'mistake', 'desmos', 'formula', 'then', 'filler', 'pick_note'];
  const LET = 'ABCDE';
  const letterOf = (q, g) => (g === null || g === undefined || g === '' ? null : Number.isInteger(g) ? LET[g] : String(g).replace(/-/g, '−'));
  const cap = t => (t ? t[0].toUpperCase() + t.slice(1) : '');
  function rvPrep(it, i) {
    if (!it) return { n: i + 1, status: 'unanswered', stub: true };
    if (it._rv) return it;
    const x = Object.assign({}, it, { _rv: true });
    if (x.then || x.now) return x;                                           // a pair
    if (!x.q && (x.stem || x.choices)) {
      x.q = {};
      QF.forEach(k => { if (it[k] !== undefined) x.q[k] = it[k]; });
      if (!x.fb && (it.answer !== undefined || it.answer_index !== undefined)) { x.fb = {}; FBF.forEach(k => { if (it[k] !== undefined) x.fb[k] = it[k]; }); }
    }
    x.stub = !x.q;
    x.n = x.n ?? x.number ?? (x.q && x.q.number) ?? i + 1;
    if (!x.status) {
      const f = x.fb || {};
      x.status = f.correct === true ? 'correct' : f.given === null || f.given === undefined || f.given === '' ? 'unanswered' : 'incorrect';
    }
    return x;
  }
  const rvAddr = it => (UI.qlabel && UI.qlabel.addr ? UI.qlabel.addr(it) : `${it.subject || 'math'}-${it.module ? `m${it.module}-` : ''}${it.n}`);
  function rvAt(items) {
    const m = String(location.hash || '').match(/^#q=(?:(math|rw)-)?(?:m(\d+)-)?(\d+)$/i);
    if (!m) return -1;
    const subject = (m[1] || 'math').toLowerCase(), module = m[2] ? +m[2] : null, n = +m[3];
    return (items || []).findIndex((it, i) => {
      const x = rvPrep(it, i);
      return (x.subject || 'math') === subject && (x.module ?? null) === module && +x.n === n;
    });
  }
  const heldBack = it => !it.fb || ((it.fb.answer === null || it.fb.answer === undefined) && !Number.isInteger(it.fb.answer_index));

  function review(host, input, o = {}) {
    const mode = o.mode || 'dialog';
    const pane = mode === 'pane', second = mode === 'second', walk = mode === 'walk', pair = mode === 'pair';
    const on = o.on || {};
    const call = (name, ...a) => { const f = on[name]; if (typeof f !== 'function') return undefined; try { return f(...a); } catch (e) { console.error(e); return undefined; } };
    const owner = o.owner !== false;
    const HKEY = 'satf.review.hidden';
    let items = (input || []).map(rvPrep);
    let filter = o.filter || null, filterLabel = o.filterLabel || '';
    let order = [];
    let at = Math.max(0, Math.min(items.length - 1, Number.isInteger(o.at) && o.at >= 0 ? o.at : 0));
    let hidden = !walk && !second && !pair && !!(o.hidden ?? (pane ? ls.get(HKEY, false) : false));
    let ws = null, dead = false, pushed = false, ignorePop = false, twinRuns = [], pre = null, cur = null;
    const seenNow = new Set();
    const SEENKEY = `satf.review.seen.${o.session || o.listKey || 'list'}`;
    try { (JSON.parse(sessionStorage.getItem(SEENKEY) || '[]') || []).forEach(k => seenNow.add(k)); } catch (_) {}
    const keyOf = it => (it.q ? `${it.q.template || it.q.id}:${it.q.seed ?? it.n}` : `n${it.n}`);
    const opener = doc.activeElement;
    const asDialog = !pane || (phone() && o.phoneDialog !== false);
    const t0 = performance.now();

    /* ---------------- the frame: the practice session's layout (60px top bar, 700px column, bottom bar) */
    const root = h('div', { class: `rv rv-${mode}${asDialog ? ' rv-dlg-in' : ''}${pane && asDialog ? ' rv-postop' : ''}` });
    const live = h('p', { class: 'sr', role: 'status', 'aria-live': 'polite' });
    const say = t => { live.textContent = ''; setTimeout(() => { live.textContent = t; }, 30); };
    const top = h('header', { class: 'rv-top' });
    const closeB = asDialog ? h('button', { type: 'button', class: 'rv-close', 'aria-label': 'Close', title: 'Close (Esc)' }, icon('x', 20), h('span', { class: 'rv-close-l', text: 'Close' })) : null;
    if (closeB) closeB.addEventListener('click', () => close());
    const navEl = h('div', { class: 'rv-nav' });
    const toolsEl = h('div', { class: 'rv-tools', role: 'toolbar', 'aria-label': 'Tools' });
    const scroll = h('div', { class: 'rv-scroll' });
    const col = h('div', { class: 'rv-col', tabindex: '-1' });
    // a phone keeps the top bar to Close and the navigator; the tools wrap at the top of the column and scroll away (R50)
    const toolsOnTop = !phone();
    top.append(h('div', { class: 'rv-left' }, closeB, o.title ? h('span', { class: 'rv-title', text: o.title }) : null), navEl);
    if (toolsOnTop) top.append(toolsEl);
    if (!toolsOnTop) { toolsEl.classList.add('rv-tools-col'); scroll.append(toolsEl); }
    scroll.append(col);
    const foot = h('footer', { class: 'rv-foot' });
    const prevB = h('button', { type: 'button', class: 'quiet rv-prev', title: 'Previous (← or K)' }, icon('left', 18), h('span', { text: 'Previous' }));
    const posEl = h('span', { class: 'rv-pos meta', 'aria-live': 'polite' });
    const missB = h('button', { type: 'button', class: 'quiet rv-miss', title: 'Next miss (N)', text: o.nKey === 'unseen' ? 'Next not seen' : 'Next miss' });
    const twinFoot = h('button', { type: 'button', class: 'btn sm rv-twinfoot', title: 'Twin (T)' }, icon('twin', 16), h('span', { text: 'Twin' }));
    // in Review's pane the page has its own orange primary: Next is a secondary there (the dialog keeps the pill)
    const nextB = h('button', { type: 'button', class: `${pane && !asDialog ? 'btn' : 'pill'} sm rv-next`, title: 'Next (→ or J)' }, h('span', { text: 'Next' }), icon('right', 18));
    prevB.addEventListener('click', () => prev());
    nextB.addEventListener('click', () => next());
    missB.addEventListener('click', () => nextMiss());
    twinFoot.addEventListener('click', () => act('twin'));
    const hint = coarse() ? null : (txt => h('p', { class: 'rv-hint' }, ...txt.split(' · ').map(seg => { const m = seg.match(/^([←→]\s[←→]|\S+)\s+(.*)$/); return h('span', { class: 'rv-hk' }, m ? [h('kbd', { text: m[1] }), ' ' + m[2]] : seg); })))(second ? 'A–D pick · Enter checks · K how sure · H just show me · → skip' : walk ? '1–6 choose · Enter next step · ← → move' : `← → move · ${o.nKey === 'unseen' ? 'N next not seen' : 'N next miss'} · H hide · T twin${asDialog ? ' · Esc close' : ''}`);
    foot.append(h('div', { class: 'rv-fl' }, prevB), h('div', { class: 'rv-fm' }, posEl, missB, twinFoot), h('div', { class: 'rv-fr' }, nextB));
    root.append(live, top, scroll, foot);
    if (hint) scroll.append(hint);
    let dlg = null;
    if (asDialog) {
      dlg = h('dialog', { class: 'rv-dlg', 'aria-label': o.title || (second ? 'Second look' : walk ? 'Walk your misses' : pair ? 'Then and now' : 'Question review') });
      dlg.append(root);
      dlg.addEventListener('cancel', e => { e.preventDefault(); close(); });
      doc.body.append(dlg);
      dlg.showModal();
      doc.documentElement.classList.add('rv-open');
    } else if (host) host.replaceChildren(root);

    /* ---------------- tools */
    const tool = (id, label, ic, key, run) => {
      const b = h('button', { type: 'button', class: 'tool rv-tool', 'data-tool': id, title: key ? `${label} (${key})` : label, 'aria-keyshortcuts': key || null },
        icon(ic, 20), h('span', { class: 'tl', text: label }));
      b.addEventListener('click', e => run(e, b));
      return b;
    };
    const detB = tool('details', 'Details', 'info', 'V', () => details());
    const hideB = tool('hide', 'Hide answers', 'eye', 'H', () => (second ? justShow() : hide(!hidden)));
    const saveB = tool('save', 'Save', 'bookmark', 'B', () => toggle('save'));
    const markB = tool('mark', 'Mark', 'flag', 'M', () => toggle('mark'));
    const calcB = tool('calc', 'Calculator', 'calc', 'G', () => calcToggle());
    const refB = tool('ref', 'Reference', 'ref', 'F', () => refOpen());
    const repB = tool('report', 'Report', 'report', 'R', () => report(cur));
    repB.setAttribute('aria-label', 'Report a problem with this question');
    if (second) hideB.querySelector('.tl').textContent = 'Just show me';
    const toolList = (pair ? [detB] : walk ? [detB, on.save ? saveB : null, calcB, refB, repB] : [detB, hideB, on.save ? saveB : null, on.mark ? markB : null, calcB, refB, repB]).filter(Boolean);
    toolsEl.append(...toolList);
    // the tools are rarely used: one quiet toggle opens the bar (keys still work while it is closed)
    toolsEl.style.display = 'none';
    const toolsTog = h('button', { type: 'button', class: 'ibtn rv-tools-tog', 'aria-expanded': 'false', 'aria-label': 'Tools', title: 'Tools' }, icon('more', 20));
    toolsTog.addEventListener('click', () => {
      const open = toolsEl.style.display === 'none';
      toolsEl.style.display = open ? '' : 'none';
      toolsTog.setAttribute('aria-expanded', String(open));
    });
    // one icon in the head (the pane: its corner); the tools open beside it (a phone: at the top of the column)
    const headActs = h('div', { class: 'rv-head-acts' }, toolsOnTop ? toolsEl : null, toolsTog);
    top.append(headActs);

    // Math's tools: a passage question (Reading and Writing) has no calculator or reference sheet
    const written = () => !!(cur && cur.q && cur.q.text);
    function calcToggle() {
      if (!UI.calc || written()) return;
      if (UI.calc.isOpen) UI.calc.close(); else UI.calc.open({ mode: phone() ? 'sheet' : 'float' });
      setTimeout(syncTools, 0);
    }
    let refApi = null;
    function refOpen() {
      if (written()) return;
      if (refApi && refApi.sheet && refApi.sheet.el.open) { refApi.sheet.close(); return; }
      const f = cur && cur.fb && cur.fb.formula;
      const id = Array.isArray(f) ? (f.find(x => x && x.on_sheet && x.id) || {}).id : null;
      refApi = refSheet(!hidden ? id : null);              // P24: at the formula this question used, once the answer shows
    }
    function syncTools() {
      const it = cur || {};
      calcB.hidden = refB.hidden = written();
      hideB.setAttribute('aria-pressed', String(hidden && !second));
      if (!second) {
        hideB.querySelector('.tl').textContent = hidden ? 'Show answers' : 'Hide answers';
        hideB.replaceChild(icon(hidden ? 'eyeoff' : 'eye', 20), hideB.querySelector('svg'));
      }
      saveB.setAttribute('aria-pressed', String(!!it.saved));
      saveB.querySelector('.tl').textContent = it.saved ? 'Saved' : 'Save';
      markB.setAttribute('aria-pressed', String(!!(it.flag || it.marked)));
      markB.querySelector('.tl').textContent = it.flag || it.marked ? 'Marked' : 'Mark';
      calcB.setAttribute('aria-pressed', String(!!(UI.calc && UI.calc.isOpen)));
      [detB, hideB, saveB, markB, repB].forEach(b => { b.disabled = !it.q && !pair; });
    }
    async function toggle(kind) {
      const it = cur;
      if (!it || !it.q) return;
      const f = kind === 'save' ? 'saved' : 'flag';
      const v = !it[f];
      it[f] = v;
      if (kind === 'mark') it.marked = v;
      syncTools(); paintHead();
      try {
        await call(kind, it, v);
        if (kind === 'save' && v && owner && UI.savedToast) UI.savedToast(it.q, { revealed: keyShown(it) || !!it._local, onWhy: on.savedWhy ? kk => call('savedWhy', it, kk) : null, onLucky: on.lucky ? () => call('lucky', it) : null,
          onAsk: on.help ? () => call('help', it) : null, onNote: on.note ? () => call('note', it) : null });
        else toast(kind === 'save' ? (v ? 'Saved' : 'Removed from Saved') : (v ? 'Marked' : 'Unmarked'));
      }
      catch (_) { it[f] = !v; if (kind === 'mark') it.marked = !v; syncTools(); paintHead(); toast('Not saved. Try again.'); }
    }

    /* ---------------- order, position and the navigator */
    function computeOrder() {
      order = items.map((_, i) => i).filter(i => !filter || (Array.isArray(filter) ? filter.includes(i) : filter(items[i], i)));
      if (!order.length) order = items.map((_, i) => i);
    }
    computeOrder();
    if (!order.includes(at) && !(Number.isInteger(o.at) && o.at >= 0)) at = order[0] ?? 0;
    const k = () => order.indexOf(at);
    const miss = it => RV_MISS.has(it.status);
    function paintNav() {
      navEl.replaceChildren();
      if (pane) { if (asDialog) navEl.append(h('span', { class: 'rv-navtext', text: posText() })); return; }   // V14's strip is in the header
      if (pair || walk) {
        const it = items[at] || {};
        navEl.append(h('span', { class: 'rv-navtext', text: walk ? `Mistake ${at + 1} of ${items.length}` : `Pair ${at + 1} of ${items.length}${it.change ? ' · ' + cap(String(it.change).replace(/_/g, ' ')) : ''}` }));
        if (walk) navEl.append(walkDots(), h('button', { type: 'button', class: 'quiet rv-skip', text: 'Skip', title: 'Skip this mistake', onclick: () => walkSkip() }));
        return;
      }
      if (items.length <= 24) {
        const segs = h('div', { class: 'rn-segs rv-segs', role: 'group', 'aria-label': 'Questions' });
        items.forEach((it, i) => {
          const st = second && it._second ? (it._second.correct ? 'correct' : 'incorrect') : it.status;
          const b = h('button', { type: 'button', class: 'rn-seg', 'data-i': i, 'data-status': st, 'data-flag': it.flag ? '' : null,
            'aria-current': i === at ? 'true' : null, tabindex: i === at ? '0' : '-1', 'data-filtered': order.includes(i) ? null : '',
            'aria-label': `${label(it)}, ${(RV_WORD[st] || st || '').toLowerCase()}${it.flag ? ', flagged' : ''}` });
          segs.append(b);
        });
        segs.addEventListener('click', e => { const b = e.target.closest('[data-i]'); if (b) go(+b.dataset.i); });
        segs.addEventListener('keydown', e => {
          const bs = [...segs.querySelectorAll('.rn-seg')], i = bs.indexOf(doc.activeElement);
          const j = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: bs.length - 1 }[e.key];
          if (i < 0 || j === undefined) return;
          e.preventDefault(); e.stopPropagation();
          const nx = bs[Math.max(0, Math.min(bs.length - 1, j))];
          bs.forEach(b => { b.tabIndex = b === nx ? 0 : -1; }); nx.focus();
        });
        navEl.append(segs);
      } else {
        const it = items[at] || {};
        const pill = h('button', { type: 'button', class: 'rn-navb rv-navpill', 'aria-haspopup': 'dialog', title: 'All questions' },
          h('span', { text: `${label(it)} · ${at + 1} of ${items.length}` }), icon('down', 16));
        pill.addEventListener('click', () => {
          if (!UI.pop) return;
          const cells = items.map((x, i) => ({ n: x.n, status: x.status, flag: x.flag, tier: x.q && x.q.difficulty, level: x.q && x.q.level, topic: x.q && x.q.topic, ms: x.ms, current: i === at }));
          let p = null;
          const nav = navPanel(null, cells, { title: 'Questions', current: at, views: ['status', 'difficulty', 'skill', 'time'], onPick: i => { if (p) p.close(); go(i); } });
          p = UI.pop(pill, h('div', { class: 'rv-navpop' }, nav.el), { label: 'Questions' });
          setTimeout(() => nav.focus(), 0);
        });
        navEl.append(pill);
      }
    }
    const label = it => (UI.qlabel ? UI.qlabel(it, o.sitting) : `Q${it.n}`);
    function posText() { const i = k(); return i < 0 ? `${at + 1} of ${items.length}` : `${i + 1} of ${order.length}${filterLabel ? ' ' + filterLabel : ''}`; }
    function paintFoot() {
      const i = k();
      prevB.disabled = i <= 0;
      nextB.disabled = walk || second ? false : i < 0 || i >= order.length - 1;
      if (walk || second) nextB.querySelector('span').textContent = second ? (cur && cur._second ? 'Next' : 'Skip this one') : 'Next step';
      if (second) nextB.className = (cur && cur._second ? 'pill sm' : 'quiet') + ' rv-next';
      if (walk) prevB.querySelector('span').textContent = 'Back';
      posEl.textContent = posText();
      missB.hidden = !!(filter || second || walk || pair) || !items.some((x, j) => j !== at && (o.nKey === 'unseen' ? !seenNow.has(keyOf(x)) : miss(x)));
      twinFoot.hidden = !(phone() && cur && cur.q && !hidden && !second && !walk && !pair);
    }

    /* ---------------- moving */
    function go(i, dir) {
      if (dead || i < 0 || i >= items.length) return false;
      if (i === at && ws) return true;
      at = i;
      show(dir);
      return true;
    }
    function next() {
      if (walk) return walkNext();
      const i = k();
      if (second && cur && !cur._second) cur._skipped = true;
      if (i >= 0 && i < order.length - 1) return go(order[i + 1], 'l');
      if (second) return endCard();
      return false;
    }
    function prev() {
      if (walk) return walkBack();
      const i = k();
      return i > 0 ? go(order[i - 1], 'r') : false;
    }
    function nextMiss() {
      const n = items.length;
      for (let d = 1; d < n; d++) {
        const j = (at + d) % n;
        const x = items[j];
        if (o.nKey === 'unseen' ? !seenNow.has(keyOf(x)) : miss(x)) return go(j, 'l');
      }
      say(o.nKey === 'unseen' ? 'Every one is seen' : 'No other misses');
      return false;
    }
    function nextUnseen() {
      for (let d = 1; d < items.length; d++) { const j = (at + d) % items.length; if (!seenNow.has(keyOf(items[j]))) return go(j, 'l'); }
      say('Every one is seen');
      return false;
    }

    /* ---------------- show */
    async function show(dir) {
      const i = at;
      let it = items[i];
      if (!it || (it.stub && !on.load)) {
        cur = null;
        col.replaceChildren(h('p', { class: 'meta rv-none', text: it ? 'This question isn’t available.' : 'Nothing to review here.' }));
        syncAll();
        return;
      }
      twinRuns.forEach(r => { try { r.destroy(); } catch (_) {} });
      twinRuns = [];
      if (it.stub && on.load) {
        col.replaceChildren(skeleton());
        cur = it; syncAll();
        try {
          const got = await on.load(i);
          if (dead || at !== i) return;
          if (got) { items[i] = it = rvPrep(Object.assign({}, got, { n: it.n }), i); }
        } catch (e) {
          if (dead || at !== i) return;
          col.replaceChildren(h('div', { class: 'rv-err' }, h('p', { class: 'error', text: 'Couldn’t load this question.' }),
            h('button', { type: 'button', class: 'btn sm', text: 'Try again', onclick: () => show(dir) })));
          return;
        }
      }
      cur = it;
      it._local = false;
      if (ws) { try { ws.destroy(); } catch (_) {} ws = null; }
      const fromPre = !!(pre && pre.i === i && pre.hidden === hidden && !walk && !second && !pair);
      const b = fromPre ? pre.b : build(it);
      if (fromPre) pre = null; else dropPre();
      if (fromPre && b.head && it.q) fillHead(b.head, it);           // the strip and position were drawn for the item before
      col.replaceChildren(b.el);
      ws = b.ws;
      if (ws && ws.restart) ws.restart();
      if (hint) col.append(hint);
      scroll.scrollTop = 0;
      if (dlg && !dlg.contains(doc.activeElement)) col.focus({ preventScroll: true });
      if (dir && !still()) { b.el.classList.add('rv-slide-' + dir); }
      if (!hidden && keyShown(it)) markSeen(it);
      seenNow.add(keyOf(it));
      try { sessionStorage.setItem(SEENKEY, JSON.stringify([...seenNow].slice(-400))); } catch (_) {}
      syncAll();
      if (asDialog && o.hash !== false && !pair && !walk && it.q) setHash(it);
      call('show', i, it);
      say(`${label(it)}${it.q ? ', ' + (hidden && !second ? 'answers hidden' : (RV_WORD[it.status] || '').toLowerCase()) : ''}`);
      prefetch();
    }
    function syncAll() {
      paintNav(); paintFoot(); syncTools();
      root.classList.toggle('rv-hide', hidden && !second && !walk && !(cur && cur._local));
      // before the reveal (a new miss, a held-back key, the walk's first steps, Second look) the header names no mistake
      const before = !!(cur && cur.q && !pair && ((second && !cur._second) || (walk && stepOf(cur) < 3) || (!second && !walk && (heldBack(cur) || (cur.new && cur.diag_choices && !cur._revealed)))));
      root.classList.toggle('rv-before', before);
    }
    function skeleton() {
      const s = h('div', { class: 'rv-skel', 'aria-busy': 'true' });
      if (UI.skel) { UI.skel(s, 'line'); UI.skel(s, 'lines:3'); UI.skel(s, 'rows:4'); } else s.append(h('p', { class: 'meta', text: 'Loading…' }));
      return s;
    }
    // SR16: the neighbours in the filter load ahead, and the next one renders ahead (KaTeX, figures)
    function prefetch() {
      const i = k();
      [1, -1, 2, -2].forEach(d => {
        const j = order[i + d];
        if (j === undefined || !items[j].stub || !on.load || items[j]._loading) return;
        items[j]._loading = true;
        Promise.resolve(on.load(j)).then(got => { if (got && !dead) items[j] = rvPrep(Object.assign({}, got, { n: items[j].n }), j); }).catch(() => { items[j]._loading = false; });
      });
      const nx = order[i + 1];
      if (nx === undefined || walk || second || pair || dead) return;
      setTimeout(() => {
        if (dead || order[k() + 1] !== nx || items[nx].stub || (pre && pre.i === nx)) return;
        dropPre();
        pre = { i: nx, hidden, b: build(items[nx]) };
      }, 60);
    }
    // the key is on screen: not held back, not waiting on What happened?, past the walk's first steps, not a Second look
    const keyShown = it => !!(it && it.q && !pair && !second && !heldBack(it) && !(it.new && it.diag_choices && !it._revealed) && !(walk && stepOf(it) < 3));
    function markSeen(it) {
      if (it.seen === false || it.revealed === false) { it.seen = true; it.revealed = true; call('seen', it); }
    }
    function setHash(it) {
      const url = `${location.pathname}${location.search}#q=${rvAddr(it)}`;
      try {
        if (!pushed) { history.pushState({ rv: true }, '', url); pushed = true; }
        else history.replaceState({ rv: true }, '', url);
      } catch (_) {}
    }
    const onPop = () => {
      if (ignorePop) { ignorePop = false; return; }
      if (!/^#q=/.test(location.hash)) { pushed = false; close('pop'); return; }
      const i = rvAt(items);
      if (i >= 0 && i !== at) go(i);
    };
    if (asDialog && o.hash !== false) addEventListener('popstate', onPop);

    /* ---------------- one item: head and body */
    function build(it) {
      if (pair) return buildPair(it);
      const el = h('article', { class: 'rv-item', 'data-status': null });
      const head = h('div', { class: 'rv-qhead' });
      const preEl = h('div', { class: 'rv-pre' });
      const qb = h('div', { class: 'qbody' });
      const post = h('div', { class: 'rv-post' });
      const twinHost = h('div', { class: 'rv-twinhost' });
      el.append(head, preEl, qb, post, twinHost);
      el._head = head;
      const b = { el, ws: null, head, pre: preEl, qb, post, twinHost };
      if (!it.q) return b;
      fillHead(head, it);
      if (walk) { walkBody(it, b); return b; }
      if (second) { secondBody(it, b); return b; }
      if (heldBack(it)) {
        b.ws = UI.workspace(qb, it.q, { mode: 'review', fb: null, bar: false, head: false });
        preEl.append(h('div', { class: 'rv-held' },
          h('p', {}, h('b', { text: 'Answer held back for your second look. ' }), 'Work it cold first: it tells a slip from a gap.'),
          h('div', { class: 'rv-held-acts' },
            on.startSecond ? h('button', { type: 'button', class: 'pill sm', text: 'Start second look', onclick: () => call('startSecond') }) : null,
            on.showNow ? h('button', { type: 'button', class: 'quiet', text: 'Show me now', onclick: async () => { const got = await call('showNow', it); if (got) { replace(it, got); } } }) : null)));
        return b;
      }
      if (it.new && it.diag_choices && !it._revealed) {           // V2: a new miss opens at What happened?
        b.ws = UI.workspace(qb, it.q, { mode: 'review', fb: null, bar: false, head: false });
        post.append(whatHappened(it, () => { it._revealed = true; rebuild(); }));
        return b;
      }
      b.ws = reviewWs(qb, it, b);
      if (it.marks && it.marks.length) annotate(b.ws.el, it.marks, { readonly: true });   // SR9, R6: the sitting's highlights, read-only
      return b;
    }
    // a rendered-ahead item that will not be shown gives back its listeners
    function dropPre() { if (pre && pre.b.ws) { try { pre.b.ws.destroy(); } catch (_) {} } pre = null; }
    function rebuild() { if (!cur) return; dropPre(); const keepAt = at; at = -1; go(keepAt); }
    function replace(it, got) {
      const i = items.indexOf(it);
      if (i < 0) return;
      items[i] = rvPrep(Object.assign({}, it, got, { _rv: false, n: it.n }), i);
      if (i === at) rebuild();
    }
    function reviewWs(qb, it, b) {
      const q = it.q;
      const path = it.path || {};
      return UI.workspace(qb, q, {
        mode: 'review', fb: it.fb, hidden, bar: false, head: false, prefs: Object.assign({ option_reasons: true }, o.prefs || {}),
        explain: o.explain,   // Explain (beta): false where a page turns it off (a full SAT's report)
        state: Array.isArray(path.struck) && path.struck.length ? { struck: path.struck } : null,
        actions: (slot, fb) => { slot.before(afterBlocks(it, fb)); actionRow(slot, it, fb, b); },
        onReanswer: (a, right) => {
          it._local = true;
          root.classList.remove('rv-hide');
          if (on.reanswer) call('reanswer', it, a, right);
          else if (pane && owner && q.template && q.seed !== undefined) fileRepeat(q, a);
          markSeen(it);
        },
        onNotMine: (on.why || UI.report) && owner ? (anchor) => notMine(anchor, it) : null,
        onSpot: on.spot ? () => call('spot', it) : null,
      });
    }

    // Review 8: in the pane a re-answer while hidden is filed, as a Repeat, through a 1-question drill (the report's player files nothing)
    async function fileRepeat(q, a) {
      try {
        const d = await UI.api('/drill', { method: 'POST', body: { list: 'items', ids: [[q.template, q.seed]], count: 1, source: 'review' } });
        const q2 = d.question || (await UI.api(`/drill/${encodeURIComponent(d.id)}`)).question;
        if (q2) await UI.api(`/drill/${encodeURIComponent(d.id)}/answer`, { method: 'POST', body: { question_id: q2.id, answer: a } });
        say('Filed as a repeat');
      } catch (_) { say('Not filed: checked here only'); }
    }

    /* the question header: skill, difficulty, time, tags, the status chip, odds, cause, the mistake */
    function fillHead(head, it) {
      head.replaceChildren();
      const q = it.q;
      const t = UI.TOPIC && UI.TOPIC[q.topic];
      const l1 = h('div', { class: 'rv-h1' });
      const skill = h('span', { class: 'rv-skill' }, glyphOf(q.topic),
        pane && t && t.dshort ? h('span', { class: 'rv-dom', text: t.dshort + ' · ' }) : null,
        h('span', { text: t ? t.short : q.topic_name || (q.topic && UI.topicName ? UI.topicName(q.topic) : q.topic) || '' }),
        q.name || q.skill ? h('span', { class: 'rv-type', text: q.name || q.skill }) : null);
      l1.append(h('span', { class: 'rv-n', text: label(it) }), skill);
      const st = it.status;
      l1.append(h('span', { class: 'rv-status rv-keyed', 'data-status': st }, h('span', { class: 'rv-glyph', 'aria-hidden': 'true', text: (UI.STATES && UI.STATES[st] && UI.STATES[st].glyph) || '' }), RV_WORD[st] || cap(st || '')));
      const bits = [];
      if (q.difficulty) bits.push(UI.dbars ? UI.dbars(q.difficulty) : h('span', { text: cap(q.difficulty) }));
      if (it.ms) bits.push(`${msx(it.ms)}${it.budget_ms ? ` · budget ${msx(it.budget_ms)}` : ''}`);
      if (pane && it.sitting) bits.push(it.sitting.href ? h('a', { class: 'qlink', href: it.sitting.href, text: it.sitting.label }) : it.sitting.label);
      const l2 = h('div', { class: 'rv-h2' });
      bits.forEach((x, i) => { if (i) l2.append(h('span', { class: 'rv-dot', 'aria-hidden': 'true', text: '·' })); l2.append(x instanceof Node ? x : h('span', { text: x })); });
      head.append(l1, l2);
      // in the pane the mistake, its tags and the cause sit together in one panel instead of a run of separate lines
      const factsA = h('div', { class: 'rv-fa' }), factsB = h('div', { class: 'rv-fb' });
      const tags = h('div', { class: 'rv-tags' });
      const tag = (text, cls) => tags.append(h('span', { class: 'rv-tag' + (cls ? ' ' + cls : ''), text }));
      if (second) tag(`Second look · ${order.indexOf(items.indexOf(it)) + 1} of ${order.length} · no clock`, 'on');
      if (it.flag || it.marked) tag(pane ? 'Flagged' : 'Flagged in test', 'flag');
      if (q.repair || it.again) tag('Again');
      if (it.changed) tag(`Changed ${Array.isArray(it.changed) ? it.changed.map(x => letterOf(q, x)).join(' → ') : it.changed}`, 'rv-keyed');
      if (it.reported) tag(RV_REPORTED[it.reported] || RV_REPORTED.true);
      if (it.new && !it._revealed) tag('New', 'on');
      if (it.saved) tag('Saved');
      tags.append(h('span', { class: 'rv-tag rv-hidechip', text: 'Answers hidden' }));
      (pane ? factsB : head).append(tags);
      // SR12: how students do on this type; no level and no "your odds" on screen (the user: internal calibration)
      const od = it.odds, cr = it.crowd;
      let students = null;
      if (cr && cr.n >= 20 && cr.rate !== undefined && cr.rate !== null) students = `${Math.round(cr.rate * 100)}% of ${fmtN(cr.n)} students get this type right${cr.median_ms_right ? ` · they take ${msx(cr.median_ms_right)}` : ''}${it.ms ? ` · you ${msx(it.ms)}` : ''}`;
      else if (od && od.avg) students = `About ${Math.round(od.avg * 100)}% of students get this type right (estimated)${it.ms ? ` · you ${msx(it.ms)}` : ''}`;
      if (students) head.append(h('p', { class: 'rv-odds', text: students }));
      // SR8: the cause of a miss, one tap to correct
      if (miss(it) && it.cause && it.cause.cause && !second) {
        const cb = h('button', { type: 'button', class: 'chip rv-cause rv-keyed', 'aria-haspopup': 'menu' },
          h('span', { text: RV_CAUSE_WORD[it.cause.cause] || cap(it.cause.cause) }), icon('down', 14));
        cb.title = `Cause${it.cause.auto ? ' (auto)' : ''}: what happened?`;
        if (owner && on.why && UI.menu) cb.addEventListener('click', () => UI.menu(cb, [
          ...(it.cause.evidence ? [{ head: h('p', { class: 'help', text: [].concat(it.cause.evidence).join(' · ') }) }] : []),
          ...RV_CAUSES.filter(([kk]) => kk !== 'entry' || q.type === 'spr').map(([kk, lab]) => ({ label: lab, radio: 'cause', checked: it.cause.cause === kk, onClick: () => setCause(it, kk) })),
        ], { label: 'What happened?' }));
        else cb.disabled = true;
        l2.append(h('span', { class: 'rv-dot rv-keyed', 'aria-hidden': 'true', text: '·' }), cb);   // the dot hides with the chip: no stray "·" at the end
      }
      // the mistake behind it: open with pips, or fixed
      const m = it.mistake;
      if (m && m.status) {
        const line = h('p', { class: 'rv-mistake rv-keyed' });
        if (m.status === 'fixed') {
          const fixedB = h('b', { text: `Fixed${m.fixed_at ? ' ' + (UI.date ? UI.date(m.fixed_at, 'short') : m.fixed_at) : ''}` });
          // the pane: the state on top, the name under it (as the open case), so no line starts with "·"
          if (pane) line.append(h('span', { class: 'rv-mrow' }, icon('check', 16), fixedB), m.label ? h('span', { class: 'rv-mlabel', text: m.label }) : '');
          else line.append(icon('check', 16), fixedB, m.label ? ` · ${m.label}` : '');
        }
        else {
          const owed = m.owed ?? 2, of = m.of ?? 2;
          if (UI.pips) line.append(UI.pips(owed, of));
          const word = m.status === 'relapsed' ? `Relapsed${m.relapses > 1 ? ' ×' + m.relapses : ''}` : m.status === 'stuck' ? 'Stuck' : m.status === 'half' ? 'Half fixed' : 'Open mistake';
          if (pane) {
            // the state on top, the count under it, the mistake's name last: three short lines, not one long sentence
            line.replaceChildren();
            const mrow = h('span', { class: 'rv-mrow' });
            if (UI.pips) mrow.append(UI.pips(owed, of));
            mrow.append(h('b', { text: word }));
            line.append(mrow, h('span', { class: 'rv-msub', text: [`${of - owed} of ${of} correct answers`, m.hits ? `hit ${m.hits}× all time` : ''].filter(Boolean).join(' · ') }),
              m.label ? h('span', { class: 'rv-mlabel', text: m.label }) : null);
          } else {
            line.append(h('b', { text: ` ${word}` }), ` · ${owed} correct answer${owed === 1 ? '' : 's'} to close`, m.hits ? ` · hit ${m.hits}× all time` : '');
          }
        }
        (pane ? factsA : head).append(line);
      }
      if (pane && (factsA.children.length || factsB.children.length)) {
        // nothing but the (usually invisible) Answers-hidden chip: a thin rule, not an empty panel
        const thin = !factsA.children.length && ![...factsB.children].some(c => c !== tags || c.querySelector('.rv-tag:not(.rv-hidechip)'));
        // tags alone (a "New" chip): the chips on the page, not one chip centred in a grey panel
        const plain = !thin && !factsA.children.length;
        head.append(h('div', { class: 'rv-facts' + (thin ? ' rv-thin' : plain ? ' rv-plain' : '') }, factsA, factsB));
      }
      if (it.path && (it.path.conf === 'sure' || it.path.conf_assumed) && miss(it)) head.append(h('p', { class: 'rv-blind rv-keyed', text: it.path.conf_assumed ? 'Fast answer · assumed sure' : 'You were sure' }));
      if (it.rule) head.append(h('p', { class: 'rv-rule' }, h('b', { text: 'Your rule: ' }), it.rule));
      if (pane && it.story && it.story.length) head.append(h('p', { class: 'rv-tlh rv-keyed', text: 'History' }), timeline(it));   // hides with its timeline
    }
    function paintHead() { const el = col.querySelector('.rv-item'); if (el && el._head && cur && cur.q) fillHead(el._head, cur); }
    async function setCause(it, kind) {
      const was = it.cause;
      it.cause = { cause: kind, auto: false };
      paintHead();
      try { await call('why', it, { kind }); say('Saved'); }
      catch (_) { it.cause = was; paintHead(); toast('Not saved. Try again.'); }
    }
    // V6: the student corrects the named mistake on their own pick
    function notMine(anchor, it) {
      if (!UI.menu) return;
      const send = async body => {
        try { const r = await call('why', it, body); if (r && r.cause) it.cause = { cause: r.cause, auto: false }; paintHead(); toast('Thanks. Your mistakes list uses this now.'); }
        catch (_) { toast('Not saved. Try again.'); }
      };
      UI.menu(anchor, [
        { label: 'I guessed', onClick: () => send({ guess: true }) },
        { label: 'Misread the question', onClick: () => send({ kind: 'misread' }) },
        { label: 'A slip: I knew how', onClick: () => send({ kind: 'slip' }) },
        { label: 'Ran out of time', onClick: () => send({ kind: 'clock' }) },
        { label: 'Didn’t know how to start', onClick: () => send({ kind: 'gap' }) },
        { separator: true },
        { label: 'The label is wrong', onClick: () => report(it, { category: 'Wrong mistake label', option: Number.isInteger(it.fb && it.fb.given) ? it.fb.given : null }) },
      ], { label: 'Not what I did?' });
    }
    // V2: name the mistake before the key shows
    function whatHappened(it, done) {
      const box = h('section', { class: 'rv-what', 'aria-label': 'What happened?' });
      const g = it.fb ? it.fb.given : it.given;
      box.append(h('p', { class: 'rv-what-h' }, h('b', { text: 'What happened?' }), g !== null && g !== undefined ? ` You picked ${letterOf(it.q, g)}.` : it.blank ? ' You didn’t answer this one.' : ''));
      const list = h('ol', { class: 'rv-what-l' });
      (it.diag_choices || []).slice(0, 6).forEach((c, i) => {
        const b = h('button', { type: 'button', class: 'rv-what-c', 'data-k': String(i + 1) }, h('span', { class: 'kbd', text: String(i + 1) }), h('span', { text: c.text }));
        b.addEventListener('click', () => choose(c.id, b));
        list.append(h('li', {}, b));
      });
      const skip = h('button', { type: 'button', class: 'quiet rv-what-skip', text: walk ? 'Skip this step' : 'Just show me' });
      skip.addEventListener('click', () => choose('skip', skip));
      box.append(list, skip);
      async function choose(id, btn) {
        box.querySelectorAll('button').forEach(x => { x.disabled = true; });
        btn.setAttribute('aria-busy', 'true');
        let r = null;
        try { r = await call('why', it, { diag: id }); } catch (_) { r = null; }
        it._called = r && r.called !== undefined ? r : { called: false, label: it.fb && it.fb.mistake };
        it._diag = id;
        it.new = false;
        done(id, r);
      }
      box._pick = i => { const b = list.querySelectorAll('.rv-what-c')[i]; if (b && !b.disabled) b.click(); return !!b; };
      return box;
    }

    /* blocks under the explanation, above the action row */
    function afterBlocks(it, fb) {
      const box = h('div', { class: 'rv-after' });
      const q = it.q;
      const wrong = fb.correct === false && fb.given !== null && fb.given !== undefined;
      if (it._called && it._diag && it._diag !== 'skip') {
        box.append(h('p', { class: 'rv-called' }, it._called.called ? h('b', { text: 'You called it.' }) : [h('b', { text: 'Your pick came from: ' }), it._called.label || (fb.mistake || '')]));
      }
      // SR17: Next time I will… (the owner, on a miss)
      if (owner && on.rule && miss(it) && !second && (!walk || (it.mistake && it.mistake.hits >= 2))) box.append(ruleBlock(it));
      // SR25: every try in a practice set
      if (it.tries && it.tries.length > 1) {
        const p = h('p', { class: 'rv-tries' }, h('b', { text: 'Tries in this set: ' }));
        it.tries.forEach((tr, i) => {
          if (i) p.append(' → ');
          p.append(h('span', { class: 'rv-try' + (tr.correct ? ' ok' : ' no') }, `${tr.correct ? '✓' : '✕'} ${tr.given_label ?? letterOf(q, tr.given) ?? '–'}`,
            !tr.correct && tr.reason ? ` · ${tr.reason}` : '', tr.ms ? ` · ${msx(tr.ms)}` : '', tr.hints ? ` · ${tr.hints} hint${tr.hints === 1 ? '' : 's'}` : ''));
        });
        box.append(p);
      }
      if (it.note) box.append(h('p', { class: 'rv-note' }, h('b', { text: 'Your note: ' }), it.note));
      // Review 8: the same misconception on other types
      if (it.elsewhere && it.elsewhere.length) {
        const names = it.elsewhere.map(x => x.skill || x.name || x.template);
        box.append(h('p', { class: 'rv-else' }, `Also a trap in ${it.elsewhere.length} other question type${it.elsewhere.length === 1 ? '' : 's'}: ${names.slice(0, 4).join(', ')}${names.length > 4 ? ', …' : ''}`,
          on.related ? [' ', h('button', { type: 'button', class: 'btn sm', text: `Practise across all ${it.elsewhere.length + 1}`, onclick: () => call('related', it) })] : null));
      }
      // SR12: the challenge's crowd, by slot and misconception
      const c = it.challenge;
      if (c && c.n) box.append(h('p', { class: 'rv-crowd' }, `${Math.round(c.rate * 100)}% of ${fmtN(c.n)} got ${c.slot ? `slot ${c.slot}` : 'this'} right`,
        c.top && c.top.label ? ` · most picked: ${c.top.label}${c.top.share !== undefined ? ` (${Math.round(c.top.share * 100)}%)` : ''}` : ''));
      return box;
    }
    function familyBlock(it) {
      const f = it.family;
      const box = h('section', { class: 'rv-family', 'aria-label': 'This question type over time' });
      box.append(h('p', { class: 'k', text: pane ? 'This kind of question' : 'This question type over time' }));
      if (!f || !f.seen) { box.append(h('p', { class: 'meta', text: 'First time on this question type.' })); return box; }
      box.append(h('p', { class: 'rv-fam-sum', text: [`seen ${f.seen}`, `right ${f.right ?? 0}`, f.mixed ? `mixed ${f.mixed}` : null, f.repaired ? `repaired ${f.repaired}` : null].filter(Boolean).join(' · ') }));
      const recent = (f.recent || []).slice(-10);
      if (recent.length) {
        const row = h('div', { class: 'rv-fam-cells', role: 'list', 'aria-label': 'Every attempt, oldest first' });
        recent.forEach(r => {
          const st = r.result === 'right' ? 'correct' : r.result === 'wrong' ? 'incorrect' : r.result || r.status || 'answered';
          const c = UI.cell ? UI.cell(st, '', { static: true, current: !!r.current, size: 'sm', label: `${(RV_WORD[st] || st)}${r.at ? ', ' + (UI.date ? UI.date(r.at, 'short') : r.at) : ''}${r.ms ? ', ' + msx(r.ms) : ''}${r.current ? ', this sitting' : ''}` })
            : h('span', { class: 'cell', 'data-status': st });
          row.append(h('span', { class: 'rv-fam-c', role: 'listitem' }, c, h('span', { class: 'rv-fam-t', 'aria-hidden': 'true', text: r.ms ? msx(r.ms) : '' })));
        });
        box.append(row);
      }
      if (f.line || f.verdict) box.append(h('p', { class: 'rv-fam-line' }, f.line || '', f.line && f.verdict ? ' · ' : '', f.verdict ? h('b', { text: typeof f.verdict === 'string' ? f.verdict : f.verdict.text }) : ''));
      const hb = h('button', { type: 'button', class: 'btn sm', title: 'Attempt history (Y)' }, icon('history', 16), `History (${f.seen})`);
      hb.addEventListener('click', () => openHistory(it));
      box.append(hb);
      return box;
    }
    function ruleBlock(it) {
      const box = h('section', { class: 'rv-rulebox', 'aria-label': 'Next time I will' });
      const fid = uid('rvr');
      const draw = () => {
        box.replaceChildren();
        if (it.rule) {
          box.append(h('p', {}, h('b', { text: 'Your rule: ' }), it.rule, ' ',
            h('button', { type: 'button', class: 'quiet', text: 'Edit', onclick: () => { const r = it.rule; it.rule = null; draw(); const f = box.querySelector('input'); if (f) { f.value = r; f.focus(); } } }), ' ',
            h('button', { type: 'button', class: 'quiet', text: 'Delete', onclick: () => save(null) })));
          return;
        }
        const inp = h('input', { id: fid, class: 'field sm', type: 'text', maxlength: '140', placeholder: 'When I see … I will …' });
        const sug = h('div', { class: 'rv-rule-sug' });
        [it.tell, ...(it.q && it.q.text ? RULES_RW : RULES)].filter(Boolean).slice(0, 3).forEach(s => sug.append(h('button', { type: 'button', class: 'chip', text: s, onclick: () => { inp.value = s; inp.focus(); } })));
        const sv = h('button', { type: 'button', class: 'btn sm', text: 'Save rule', onclick: () => save(inp.value.trim()) });
        inp.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); sv.click(); } });
        box.append(h('label', { class: 'label', for: fid, text: 'Next time I will…' }), sug, h('div', { class: 'v-rule-row' }, inp, sv));
        if (UI.counter) box.append(UI.counter(inp, 140));
      };
      async function save(text) {
        if (text === '') return;
        const was = it.rule;
        it.rule = text || null;
        draw();
        try { await call('rule', it, text || null); toast(text ? 'Saved: it shows on this question type from now on' : 'Rule deleted'); paintHead(); }
        catch (_) { it.rule = was; draw(); toast('Not saved. Try again.'); }
      }
      draw();
      return box;
    }
    // V8: the story of a mistake, one node per event
    function timeline(it) {
      const box = h('section', { class: 'rv-story rv-keyed', 'aria-label': 'The story of this mistake' });
      const row = h('ol', { class: 'rv-story-l' });
      it.story.forEach(nd => {
        const st = nd.result === 'right' || nd.event === 'fixed' || nd.event === 'check_ok' || nd.event === 'pip' ? 'correct'
          : nd.event === 'relapse' ? 'incorrect' : nd.result === 'wrong' || nd.event === 'miss' || nd.event === 'open' ? 'incorrect' : nd.event === 'due' ? 'future' : 'answered';
        const txt = [nd.at ? (UI.date ? UI.date(nd.at, 'short') : nd.at) : null, nd.source, nd.label].filter(Boolean).join(' · ');
        const inner = [UI.cell ? UI.cell(st, '', { static: true, size: 'sm' }) : null, h('span', { class: 'rv-story-t', text: txt })].filter(Boolean);
        const li = h('li', { class: 'rv-story-n' + (nd.event === 'relapse' ? ' relapse' : '') });
        if (nd.attempt && on.story) {
          const b = h('button', { type: 'button', class: 'rv-story-b' }, inner);
          b.addEventListener('click', async () => {
            const got = await call('story', it, nd);
            if (!got) return;
            const back = h('button', { type: 'button', class: 'quiet', text: 'Back to the timeline', onclick: () => rebuild() });
            const x = rvPrep(got, at);
            const sub = build(x);
            col.replaceChildren(h('div', { class: 'rv-sub' }, back), sub.el);
            if (ws) ws.destroy();
            ws = sub.ws;
          });
          li.append(b);
        } else li.append(...inner);
        row.append(li);
      });
      box.append(row);
      const s = it.summary;
      if (s && (s.days_to_fix !== undefined || s.held_days !== undefined)) {
        box.append(h('p', { class: 'meta', text: [s.days_to_fix !== undefined ? `Fixed in ${s.days_to_fix} day${s.days_to_fix === 1 ? '' : 's'}${s.answers ? ` with ${s.answers} answers` : ''}` : null, s.held_days ? `held ${s.held_days} days` : null].filter(Boolean).join(' · ') }));
      }
      return box;
    }
    // V14: one cell per row of the list, the current one ringed; rows opened this visit get a dot
    function resultStrip() {
      const box = h('div', { class: 'rv-rstrip', role: 'group', 'aria-label': 'Every row in this list' });
      const shown = items.slice(0, 60);
      shown.forEach((x, i) => {
        const s = x.strip || {};
        const st = s.status || x.status;
        const lab = `${label(x)}, ${s.label || RV_WORD[st] || st}${seenNow.has(keyOf(x)) ? ', seen' : ''}`;
        const c = UI.cell ? UI.cell(st, i + 1, { current: i === at, flag: x.flag || null, size: 'sm', label: lab, onClick: () => go(i) })
          : h('button', { type: 'button', class: 'cell', 'data-status': st, 'aria-label': lab, onclick: () => go(i) });
        if (s.owed !== undefined && UI.pips) { c.classList.add('has-pips'); c.append(UI.pips(s.owed, s.of || 2)); }
        if (seenNow.has(keyOf(x))) c.dataset.seen = '';
        box.append(c);
      });
      if (items.length > 60) box.append(h('button', { type: 'button', class: 'cell rv-more', 'aria-label': `${items.length - 60} more`, onclick: () => go(60) }, h('span', { class: 'n', text: `+${items.length - 60}` })));
      if (!UI.legend) return box;
      const counts = {};
      items.forEach(x => { const st = (x.strip && x.strip.status) || x.status; counts[st] = (counts[st] || 0) + 1; });
      const wrap = h('div', { class: 'rv-rstrip-w' }, box);
      UI.legend(wrap, [...Object.keys(counts).map(kk => ({ key: kk, label: RV_WORD[kk] || cap(kk) })), 'current'], counts, { label: 'What the cells show' });
      return wrap;
    }

    /* the action row (G4, R49) plus the player's and the pane's own */
    function twinBody(it) {
      if (o.twinBody) return o.twinBody(it);
      if (it.twin_body) return it.twin_body;
      const q = it.q;
      if (pane) return { list: 'templates', ids: [q.template], count: 1, source: 'review', want: it.norm ? { [q.template]: it.norm } : undefined };
      if (it.session || o.session) return { from_session: it.session || o.session, only: [q.id], each: 5, source: 'twin' };
      return { templates: [q.template], source: 'twin' };
    }
    function actionRow(slot, it, fb, b) {
      const q = it.q;
      const base = o.actions || {};
      const onx = Object.assign({}, base.on || {});
      delete onx.save; delete onx.mark;                            // the top bar holds Save and Mark (B, M), so one control owns each state
      if (!onx.history) onx.history = () => openHistory(it);
      if (!onx.again && q.template && q.seed !== undefined) onx.again = () => startInline(it, b, { body: it.again_body || { list: 'items', ids: [[q.template, q.seed]], count: 1, source: 'review' }, caption: 'The very same question', again: true });
      if (!onx.report) onx.report = () => report(it);
      if (on.note && !onx.note) onx.note = () => call('note', it);
      const trapMiss = miss(it) && (!it.cause || ['trap', 'gap'].includes(it.cause.cause) || (it.mistake && ['stuck', 'relapsed'].includes(it.mistake.status)));
      const stuck = !!(it.mistake && it.mistake.status === 'stuck');
      const ctx = Object.assign({ axes: o.axes, subject: q.subject }, base, {
        surface: pane ? 'pane' : 'player', session: it.session || o.session, question_id: q.id, template: q.template, seed: q.seed,
        trap_id: it.trap_id || (it.mistake && it.mistake.trap_id) || null, live: false, revealed: true, missed: miss(it) && !stuck, fb,
        saved: !!it.saved, marked: !!(it.flag || it.marked), rule: it.rule, hasNote: !!it.note, body: twinBody(it),
        inline: to => startInline(it, b, to), onSolved: trapMiss && q.template ? () => solved(it, b) : null, on: onx,
      });
      const qa = UI.questionActions(slot, q, ctx);
      syncTwin(slot);                       // the slot is not in the player yet: look in it too
      const extra = h('div', { class: 'q-actions rv-extra', role: 'group', 'aria-label': 'More for this question' });
      const slug = q.topic;
      // V11: a stuck trap is learned, not hammered: Learn it leads, the twin follows
      if (stuck && q.template) {
        const lb = UI.verb ? UI.verb('learn', { primary: true, sm: true }) : h('button', { type: 'button', class: 'pill sm', text: 'Learn this type' });
        lb.addEventListener('click', async () => {
          if (on.learn) return call('learn', [it]);
          lb.setAttribute('aria-busy', 'true');
          try { const d = await UI.api('/drill', { method: 'POST', body: { source: 'learn', templates: [q.template], example: true, count: 3 } }); location.href = `/practice/session/?id=${encodeURIComponent(d.id)}`; }
          catch (e) { lb.removeAttribute('aria-busy'); toast((e && e.message) || 'That didn’t start. Try again.'); }
        });
        slot.prepend(h('div', { class: 'q-actions rv-lead' }, lb));
      }
      if (pane && trapMiss && q.template) extra.append(h('button', { type: 'button', class: 'btn sm', text: 'See one solved', onclick: () => solved(it, b) }));
      if (!pane && slug) extra.append(h('a', { class: 'btn sm', href: `/practice/?topics=${encodeURIComponent(slug)}` }, 'Practise this skill'));
      if (on.share && !pane) extra.append(h('button', { type: 'button', class: 'btn sm', text: 'Share', title: 'Send a question like this', onclick: () => call('share', it) }));
      if (pane) {
        if (on.help) extra.append(h('button', { type: 'button', class: 'btn sm', text: 'Ask for help', onclick: () => call('help', it) }));
        const hb = slot.querySelector('.qa-history');
        if (hb) { hb.style.display = 'none'; extra.append(h('button', { type: 'button', class: 'btn sm', text: 'History', title: 'Attempt history (Y)', onclick: () => qa.run('history') })); }
        // Note, History, Report and Share are rarely needed: they live in the ⋯ menu (their keys still work)
        const menuItems = [];
        [['note', 'Note'], ['report', 'Report']].forEach(([id, dflt]) => {
          const bt = slot.querySelector('.qa-' + id);
          if (!bt) return;
          bt.style.display = 'none';
          const l = bt.querySelector('.qa-l');
          menuItems.push({ label: (l && l.textContent) || dflt, onClick: () => qa.run(id) });
        });
        // C3: Save as card joins them here (question.js draws it as Card in the row)
        const cardBt = slot.querySelector('.qa-card');
        if (cardBt) { cardBt.style.display = 'none'; menuItems.push({ label: 'Save as card', sub: 'the question as an image', onClick: () => qa.run('card') }); }
        if (on.share) menuItems.push({ label: 'Share', sub: 'send a question like this', onClick: () => call('share', it) });
        if (on.addRedo && it.status === 'correct') menuItems.push({ label: 'Add to Redo', onClick: () => call('addRedo', it) });
        if (on.dismiss && it.mistake && it.mistake.status && it.mistake.status !== 'fixed') {
          menuItems.push({ label: 'Dismiss', onClick: async () => {
            const ok = UI.confirm ? await UI.confirm({ title: 'Dismiss this mistake?', text: 'Remove this mistake without fixing it? It stays in your history.', confirm: 'Dismiss', destructive: true }) : true;
            if (ok) call('dismiss', it);
          } });
        }
        if (menuItems.length && UI.menu) {
          const mb = h('button', { type: 'button', class: 'btn sm icon', 'aria-label': 'More actions', 'aria-haspopup': 'menu' }, icon('more', 16));
          mb.addEventListener('click', () => UI.menu(mb, menuItems, { label: 'More actions' }));
          extra.append(mb);
        }
      }
      if (extra.children.length) slot.append(extra);
    }
    // R23: the twin (and Again, exactly) answered in the player; the pane swaps the numbers in place (V14)
    function startInline(it, b, to) {
      if (!b || !b.el.isConnected) b = { el: col.querySelector('.rv-item'), qb: col.querySelector('.qbody'), twinHost: col.querySelector('.rv-twinhost') };
      const existing = twinRuns.find(r => r._axis === (to.axis || 'same') && r._again === !!to.again && r.el.isConnected);
      if (existing && !pane) { existing.el.scrollIntoView({ block: 'start', behavior: still() ? 'auto' : 'smooth' }); return existing; }
      twinRuns.forEach(r => { try { r.destroy(); } catch (_) {} });
      twinRuns = [];
      const oldStem = it.q.stem;
      let stem = null;
      if (pane && !to.again && ws) {
        stem = ws.el.querySelector('.q-stem');
        ws.el.hidden = true;
      }
      const capN = ls.get('satf.review.swapcap', 0) || 0;
      const run = UI.twinInline(pane && !to.again ? b.qb : b.twinHost, {
        body: to.body || twinBody(it), axis: to.axis, prefs: o.prefs, prepend: pane && !to.again, finish: !pane,
        caption: to.caption || (pane && capN >= 3 ? false : it.q && it.q.text ? 'Same question type, another passage' : 'Same question type, new numbers'),
        backLabel: pane ? 'Back to the question you missed' : 'Back to the original',
        onBack: () => (pane ? rebuild() : b.el.scrollIntoView({ block: 'start', behavior: still() ? 'auto' : 'smooth' })),
        wsOpts: stem ? (q, n) => (n === 0 && UI.stemDiff ? { stemEl: stem, spans: UI.stemDiff(oldStem, q.stem) } : {}) : null,
        onAnswer: (fb, q, n) => {
          if (pane && !to.again) ls.set('satf.review.swapcap', capN + 1);
          const m = it.mistake;
          if (m && m.status && m.status !== 'fixed' && fb.correct && !fb.repeat) { m.owed = Math.max(0, (m.owed ?? 2) - 1); if (m.owed === 0) { m.status = 'fixed'; m.fixed_at = new Date().toISOString(); } paintHead(); }
          if (fb.closed && fb.closed.length) call('closed', it, fb);
          call('twinAnswer', it, fb, n);
        },
      });
      run._axis = to.axis || 'same';
      run._again = !!to.again;
      twinRuns.push(run);
      if (!pane || to.again) setTimeout(() => run.el.scrollIntoView({ block: 'start', behavior: still() ? 'auto' : 'smooth' }), 30);
      return run;
    }
    // SR16, V11: See one solved first: your miss beside a worked twin with your trap outlined
    async function solved(it, b) {
      if (!UI.sheet) return;
      let ex = null;
      const q = it.q, fb = it.fb || {};
      const norm = it.norm || null;
      try {
        ex = on.example ? await on.example(it)
          : await UI.api(`/types/${encodeURIComponent(q.template)}/example?${new URLSearchParams(Object.assign({}, norm ? { want: norm } : {}, q.difficulty ? { tier: q.difficulty } : {}))}`);
      } catch (e) { toast(e && e.status === 409 ? 'No worked example of this type is left for you.' : (e && e.message) || 'No worked example for this type yet.'); return; }
      if (!ex) return;
      const exQ = ex.question || ex, exFb = Object.assign({}, ex.feedback || ex, { correct: null, given: null });
      const g = Number.isInteger(fb.given) ? fb.given : null;
      const left = h('div', { class: 'rv-solved-col qbody' }, h('p', { class: 'k', text: 'You missed' }));
      const right = h('div', { class: 'rv-solved-col qbody' }, h('p', { class: 'k', text: q.text ? 'Worked · another passage' : 'Worked · new numbers' }));
      const wrap = h('div', { class: 'rv-solved' }, left, right);
      let seg = null;
      const s = UI.sheet({ title: 'See one solved', size: 'full', className: 'rv-solved-sheet', body: bd => {
        if (phone() && UI.seg) {
          seg = UI.seg(bd, [{ value: 'miss', label: 'You missed' }, { value: 'worked', label: 'Worked' }], { value: 'worked', label: 'Show', onChange: v => { left.hidden = v !== 'miss'; right.hidden = v !== 'worked'; } });
          left.hidden = true;
        }
        bd.append(wrap);
      }, actions: [{ label: pane ? 'Now you: a new one' : 'Your turn', primary: true, onClick: () => { setTimeout(() => startInline(it, b, { body: twinBody(it) }), 0); } }] });
      const lw = h('div'), rw = h('div');
      left.append(lw); right.append(rw);
      UI.workspace(lw, q, { mode: 'review', fb, bar: false, head: false });
      UI.workspace(rw, exQ, { mode: 'example', fb: exFb, bar: false, head: false });
      const ti = Number.isInteger(ex.trap_index) ? ex.trap_index : null;
      if (ti !== null) {
        const row = rw.querySelectorAll('.opt-row')[ti];
        if (row) { row.classList.add('rv-trapout'); const cp = row.querySelector('.opt-cap'); if (cp) cp.textContent = 'Your mistake lands here'; }   // the value is the option right above, rendered
        const why = g !== null && fb.reasons ? fb.reasons[g] : fb.mistake;
        right.append(h('p', { class: 'rv-trapline' }, h('b', { text: `Same trap as your ${letterOf(q, g) || 'answer'}` }), why ? `: ${why}. ` : '. ',
          'Here it gives ', UI.tex ? UI.tex(h('span'), (exQ.choices || [])[ti] ?? '', (exQ.latex || [])[ti]) : String((exQ.choices || [])[ti] ?? ''), '.'));   // the options' formatter, not raw w^2
      }
      return s;
    }

    /* ---------------- Hide answers: a mode, kept across Previous and Next */
    function hide(on2) {
      hidden = !!on2;
      if (pane) ls.set(HKEY, hidden);
      dropPre();
      if (cur) cur._local = false;
      if (ws && ws.setHidden && !heldBack(cur || {})) ws.setHidden(hidden);
      if (!hidden && keyShown(cur)) markSeen(cur);
      syncAll();
      say(hidden ? 'Answers hidden. Pick an answer to check yourself.' : 'Answers shown');
    }

    /* ---------------- Details (V) */
    function details() {
      const it = cur;
      if (!it || !UI.pop) return;
      if (pair) return;
      const q = it.q || {};
      const d = it.details || {};
      const t = UI.TOPIC && UI.TOPIC[q.topic];
      const row = (kk, v) => (v ? [h('dt', { text: kk }), h('dd', {}, v)] : []);
      const idText = q.template ? `${q.template} · ${q.seed ?? ''}`.trim() : q.id || '';
      const copy = (text, msg) => h('button', { type: 'button', class: 'quiet sm', text: 'Copy', onclick: () => (UI.copyText ? UI.copyText(text, { toast: msg }) : null) });
      const exact = (it.links && it.links.exact) || (q.template ? (pane ? `${location.origin}/review/?open=q:${q.template}:${q.seed ?? ''}` : `${location.origin}/practice/session/?q=${encodeURIComponent(q.template)}:${q.seed ?? ''}`) : null);
      const fresh = it.links && it.links.fresh;
      const od = it.odds, cr = it.crowd;
      const dl = h('dl', { class: 'rn-details' },
        row('Question ID', h('span', {}, h('span', { class: 'mono', text: idText }), ' ', idText ? copy(idText, 'Copied') : null)),
        row('Domain', t ? t.domain : q.domain || null),
        row('Skill', [t ? t.short : q.topic_name || (q.topic && UI.topicName ? UI.topicName(q.topic) : q.topic) || '', q.name || q.skill ? ` · ${q.name || q.skill}` : ''].join('')),
        row('Difficulty', q.difficulty ? cap(q.difficulty) : null),
        row('Format', q.type === 'spr' ? 'Grid-in (student-produced response)' : 'Multiple choice'),
        row('Time on it', it.ms ? `${msx(it.ms)}${it.budget_ms ? ` · budget ${msx(it.budget_ms)}` : ''}` : null),
        row('Sitting', it.sitting ? (it.sitting.href ? h('a', { class: 'qlink', href: it.sitting.href, text: it.sitting.label }) : it.sitting.label) : o.title || null),
        row('Position', label(it)),
        row('Your odds', od && od.you !== undefined ? `${Math.round(od.you * 100)}%${d.ratings ? `: ${d.ratings}` : ''}` : null),
        row('Students', cr && cr.n >= 20 && cr.rate !== undefined ? `${Math.round(cr.rate * 100)}% of ${fmtN(cr.n)} get this type right` : od && od.avg ? `About ${Math.round(od.avg * 100)}% get this type right (estimated)` : null),
        row('You on this type', d.you || (it.family && it.family.seen ? `${it.family.right ?? 0} of ${it.family.seen} right` : null)),
        row('Worth here', it.worth ? `≈ +${Math.round(it.worth)} pts` : null),
        row('Modelled on', d.cb ? `College Board question ${d.cb}` : null),
        row('Link to a fresh one', fresh ? copy(fresh, 'Link copied: it opens a new question like this one') : null),
        row('Link to exactly this question', exact ? copy(exact, pane ? 'Link copied (it opens only for you)' : 'Link copied') : null));
      UI.pop(detB, h('div', { class: 'rn-detpop' }, h('div', { class: 'popover-head', text: 'Details' }), dl), { label: 'Details' });
    }
    function report(it, extra = {}) {
      if (!it || !it.q) return;
      if (on.report) return call('report', it, extra);
      const q = it.q;
      const ctx = Object.assign({ kind: 'question', source: o.source || 'review', session: it.session || o.session, question_id: q.id, template: q.template, seed: q.seed,
        revealed: !hidden, live: false, title: `${label(it)} · ${(UI.TOPIC && UI.TOPIC[q.topic] || {}).short || q.topic_name || ''}`,
        given: it.fb ? it.fb.given : null }, extra);
      if (!UI.report) return null;
      if (!hidden && keyShown(it)) markSeen(it);
      return UI.report(ctx);
    }
    function openHistory(it) {
      if (on.history) return call('history', it);
      const q = it.q || {};
      return historySheet(q.template ? { template: q.template, skill: q.name || q.skill, seed: q.seed, norm: it.norm } : { session: it.session || o.session, question_id: q.id }, { onOpen: o.historyOpen });
    }
    // the action row's buttons, reached by key
    function act(id) {
      const row = col.querySelector('.ws-actions .q-actions:not(.rv-extra):not(.rv-lead)');
      if (!row || hidden && !(cur && cur._local)) return false;
      const sel = { twin: '.split.twin > :first-child', twin_menu: '.split.twin .split-caret', again: '.qa-again, [data-verb="again"]', history: '.qa-history' }[id];
      const b = sel && row.querySelector(sel);
      if (b) { b.click(); return true; }
      if (id === 'history' && cur) { openHistory(cur); return true; }
      return false;
    }

    /* ---------------- Second look (SR3): re-answer the misses cold, then see the key */
    let conf = null;
    const cold = q => Object.assign({}, q, { watch_for: null, ask_span: null, slip_line: null, check_anyway: null, rungs: null });
    function secondBody(it, b) {
      const q = it.q;
      const first = it.fb ? it.fb.given : it.given;
      const shownPick = h('p', { class: 'rv-firstpick', hidden: true, text: first !== null && first !== undefined ? `You picked ${letterOf(q, first)} the first time` : 'You left it blank the first time' });
      const tog = h('button', { type: 'button', class: 'quiet', 'aria-expanded': 'false', text: 'Show what I picked' });
      tog.addEventListener('click', () => { shownPick.hidden = !shownPick.hidden; tog.setAttribute('aria-expanded', String(!shownPick.hidden)); tog.textContent = shownPick.hidden ? 'Show what I picked' : 'Hide what I picked'; });
      const watch = h('span', { class: 'rv-watch meta', 'aria-hidden': 'true' });
      const tick = () => { if (!watch.isConnected) return; watch.textContent = ws && ws.elapsed ? msx(ws.elapsed()) : ''; setTimeout(tick, 1000); };
      setTimeout(tick, 0);
      const confRow = h('div', { class: 'choices rv-conf', role: 'group', 'aria-label': 'How sure are you? (K)' });
      [['sure', 'Sure'], ['unsure', 'Unsure'], ['guess', 'Guess']].forEach(([v, lab]) => {
        const x = h('button', { type: 'button', 'data-v': v, 'aria-pressed': String(conf === v), text: lab });
        x.addEventListener('click', () => { conf = conf === v ? null : v; paintConf(); });
        confRow.append(x);
      });
      b.pre.append(h('div', { class: 'rv-2row' }, tog, watch), shownPick);
      if (it._second) {
        b.ws = UI.workspace(b.qb, q, { mode: 'review', fb: Object.assign({}, it._second.fb), bar: false, head: false });
        if (!it._second.shown) b.pre.append(verdictLine(it));
        return;
      }
      b.ws = UI.workspace(b.qb, cold(q), {
        mode: 'practice', feedback: 'instant', prefs: { confidence: 'off', option_reasons: true, open_explanations: true }, coverTool: false, readAloud: false, head: false,
        onCheck: async (a, m) => {
          const fb = await on.second(it, a, { conf, ms: m.ms });
          if (!fb) return null;
          it._second = { answer: a, correct: !!fb.correct, conf, fb: Object.assign({ given: a }, fb) };
          it.seen = true;
          setTimeout(() => { b.pre.append(verdictLine(it)); paintNav(); paintFoot(); }, 0);
          return Object.assign({ given: a }, fb);
        },
      });
      b.qb.after(confRow);
    }
    function paintConf() { col.querySelectorAll('.rv-conf [data-v]').forEach(x => x.setAttribute('aria-pressed', String(x.dataset.v === conf))); }
    function verdictLine(it) {
      const s = it._second, fb = s.fb || {};
      const first = it.fb ? it.fb.given : it.given;
      const lab = fb.mistake || (fb.reasons && Number.isInteger(s.answer) ? fb.reasons[s.answer] : null);
      const text = fb.verdict || (s.correct ? (s.conf === 'guess' ? 'Right, but a guess: counted as a gap' : 'Right on a second look: you knew this (a slip)')
        : s.answer === first ? `The same answer again: a trap you believe${lab ? ' · ' + lab : ''}` : `A different wrong answer · ${lab || 'not a named mistake'}`);
      return h('p', { class: 'rv-2v' + (s.correct ? ' ok' : ''), role: 'status' }, h('b', { text }));
    }
    async function justShow() {
      const it = cur;
      if (!it || !it.q || it._second) return;
      let got = null;
      try { got = await (on.seen ? on.seen(it) : null); } catch (_) { got = null; }
      it._shown = true;
      it._second = { answer: null, correct: false, shown: true, fb: Object.assign({}, it.fb || {}, got && got.fb ? got.fb : got || {}) };
      rebuild();
    }
    function endCard() {
      const all = items;
      const looked = all.filter(x => x._second && !x._second.shown);
      const slips = looked.filter(x => x._second.correct && x._second.conf !== 'guess').length;
      const gaps = looked.filter(x => x._second.correct && x._second.conf === 'guess').length;
      const same = looked.filter(x => !x._second.correct && x._second.answer === (x.fb ? x.fb.given : x.given)).length;
      const other = looked.filter(x => !x._second.correct).length - same;
      const blank = all.filter(x => !x._second && (x.status === 'unanswered' || x.status === 'blank')).length;
      const still2 = all.filter(x => !(x._second && x._second.correct));
      if (ws) { ws.destroy(); ws = null; }
      cur = null;
      const box = h('section', { class: 'rv-end', 'aria-label': 'Second look done' },
        h('p', { class: 'k', text: 'Second look' }),
        h('p', { class: 'rv-end-sum', text: [`Right on a second look ${slips} (slips)`, gaps ? `Right on a guess ${gaps} (gaps)` : null, `Same trap again ${same}`, `A different wrong answer ${other}`, blank ? `Still blank ${blank}` : null].filter(Boolean).join(' · ') }),
        h('div', { class: 'rv-end-acts' },
          still2.length && on.twins ? h('button', { type: 'button', class: 'btn', text: `Twins of the ${still2.length} still wrong`, onclick: () => call('twins', still2) }) : null,
          on.learn ? h('button', { type: 'button', class: 'btn', text: 'Learn it · the gap types', onclick: () => call('learn', still2) }) : null,
          h('button', { type: 'button', class: 'quiet', text: 'See the full report', onclick: () => close() })));
      col.replaceChildren(box);
      nextB.disabled = true;
      call('done', { slips, gaps, same, other, blank });
    }

    /* ---------------- the walk (V2): try again, what happened, the trap, prove it */
    const steps = new Map();
    const stepOf = it => steps.get(it) || (it.try && !it.blank ? 1 : 2);
    if (walk && Number.isInteger(o.step) && items[at]) steps.set(items[at], o.step);
    function walkDots() {
      // a dot each while they fit at a glance; past 12, one thin bar of how far the walk has come
      if (items.length > 12) {
        const bar = h('span', { class: 'rv-walkbar', 'aria-hidden': 'true' }, h('i'));
        bar.firstChild.style.width = `${Math.round(((at + 1) / items.length) * 100)}%`;
        return bar;
      }
      const d = h('span', { class: 'rv-walkdots', 'aria-hidden': 'true' });
      items.forEach((x, i) => d.append(h('i', { 'data-on': i === at ? '' : null, 'data-done': x._proven ? '' : x._walked ? 'half' : null })));
      return d;
    }
    function walkBody(it, b) {
      const s = stepOf(it);
      const q = it.q;
      const title = { 1: 'Try again', 2: 'What happened?', 3: 'The trap', 4: 'Prove it' }[s];
      b.pre.append(h('p', { class: 'rv-step' }, h('span', { class: 'meta', text: `Step ${s} of 4` }), ' ', h('b', { text: title }), it.blank ? h('span', { class: 'rv-tag', text: 'Didn’t answer' }) : null));
      const g = it.fb ? it.fb.given : it.given;
      if (s === 1) {
        if (g !== null && g !== undefined) b.pre.append(h('p', { class: 'rv-tag', text: `You picked ${letterOf(q, g)}` }));
        b.ws = UI.workspace(b.qb, cold(q), {
          mode: 'practice', feedback: 'instant', prefs: { confidence: 'off' }, coverTool: false, readAloud: false, head: false,
          onCheck: async (a, m) => {
            try { it._try = await (on.walkAnswer ? on.walkAnswer(it, a, m) : null); } catch (_) { it._try = null; }
            setStep(it, 2);
            return undefined;
          },
        });
      } else if (s === 2) {
        b.ws = UI.workspace(b.qb, q, { mode: 'review', fb: null, bar: false, head: false });
        const wh = whatHappened(it, id => { setStep(it, 3, id); });
        b.post.append(wh);
        b._what = wh;
      } else if (s === 3) {
        b.ws = reviewWs(b.qb, it, b);
        markSeen(it);
        it._walked = true;
      } else {
        b.ws = UI.workspace(b.qb, q, { mode: 'review', fb: it.fb, bar: false, head: false });
        b.ws.el.classList.add('rv-dim');
        const run = UI.twinInline(b.twinHost, {
          body: o.proveBody ? o.proveBody(it) : { list: 'templates', ids: [q.template], count: 1, source: 'review', tiers: [q.difficulty], want: it.norm ? { [q.template]: it.norm } : undefined },
          caption: q.text ? 'Prove it on another one' : 'Prove it on new numbers', session: false,
          onAnswer: fb => { if (fb.correct) it._proven = true; paintNav(); },
        });
        twinRuns.push(run);
        setTimeout(() => run.el.scrollIntoView({ block: 'start', behavior: still() ? 'auto' : 'smooth' }), 30);
      }
    }
    function setStep(it, s, diag) {
      steps.set(it, s);
      call('at', at, s, diag);
      rebuild();
    }
    function walkNext() {
      const it = items[at];
      if (!it) return false;
      const s = stepOf(it);
      if (s === 1) { setStep(it, 2); return true; }
      if (s === 2) { const w = col.querySelector('.rv-what-skip'); if (w) w.click(); return true; }
      if (s === 3) { setStep(it, 4); return true; }
      if (at < items.length - 1) { at++; call('at', at, stepOf(items[at])); show('l'); return true; }
      return walkEnd();
    }
    function walkBack() {
      const it = items[at];
      const s = stepOf(it);
      if (s > (it.try && !it.blank ? 1 : 2)) { setStep(it, s - 1); return true; }
      if (at > 0) { at--; show('r'); return true; }
      return false;
    }
    function walkSkip() {
      if (at < items.length - 1) { at++; call('at', at, stepOf(items[at])); show('l'); return true; }
      return walkEnd();
    }
    function walkEnd() {
      twinRuns.forEach(r => { try { r.destroy(); } catch (_) {} });
      if (ws) { ws.destroy(); ws = null; }
      const n = items.length;
      const named = items.filter(x => x._called && x._called.called).length;
      const proven = items.filter(x => x._proven).length;
      const blanks = items.filter(x => x.blank).length;
      const open = items.filter(x => !x._proven);
      const box = h('section', { class: 'rv-end', 'aria-label': 'Walk done' },
        h('p', { class: 'k', text: 'Walk done' }),
        h('p', { class: 'rv-end-sum', text: [`${n} reviewed`, `you named ${named} of ${n - blanks}`, `${proven} proven on ${items.some(x => x.q && x.q.text) ? 'another one' : 'new numbers'}`, `${open.length} still open`, blanks ? `${blanks} blanks` : null, o.checkins ? `first check-ins ${o.checkins}` : null].filter(Boolean).join(' · ') }),
        h('div', { class: 'rv-end-acts' },
          open.length && on.again ? h('button', { type: 'button', class: 'btn', text: `Walk the ${open.length} still open`, onclick: () => call('again', open) }) : null,
          h('button', { type: 'button', class: 'pill sm', text: 'Done', onclick: () => close() })));
      col.replaceChildren(box);
      nextB.disabled = true;
      call('done', { n, named, proven, open: open.length, blanks });
      return true;
    }

    /* ---------------- Then vs now (SR7): two bodies side by side, both read-only */
    function buildPair(p) {
      const el = h('article', { class: 'rv-item rv-pairwrap' });
      const grid = h('div', { class: 'rv-pairgrid' });
      el.append(grid);
      const out = { el, ws: null, extra: [] };
      [['Then', p.then], ['Now', p.now]].forEach(([lab, x0]) => {
        if (!x0) { grid.append(h('div', { class: 'qbody rv-pair-col' }, h('p', { class: 'k', text: lab }), h('p', { class: 'meta', text: 'Not in this sitting' }))); return; }
        const x = rvPrep(x0, 0);
        const g = x.fb ? x.fb.given : null;
        const colEl = h('div', { class: 'qbody rv-pair-col' },
          h('p', { class: 'rv-pair-h' }, h('b', { text: lab }), x.sitting ? ` · ${x.sitting.label}` : '', ` · ${g === null || g === undefined ? 'not answered' : `you picked ${letterOf(x.q, g)}`}`, x.ms ? ` · ${msx(x.ms)}` : '',
            h('span', { class: 'rv-status', 'data-status': x.status }, RV_WORD[x.status] || x.status)));
        const wsHost = h('div');
        colEl.append(wsHost);
        grid.append(colEl);
        if (x.q) {
          const w = heldBack(x) ? UI.workspace(wsHost, x.q, { mode: 'review', fb: null, bar: false, head: false }) : UI.workspace(wsHost, x.q, { mode: 'review', fb: x.fb, bar: false, head: false });
          if (heldBack(x)) colEl.append(h('p', { class: 'meta', text: 'Hidden until your second look' }));
          out.extra.push(w);
          if (!out.ws) out.ws = w;
        }
      });
      const w0 = out.ws;
      if (w0) { const d = w0.destroy; w0.destroy = () => { out.extra.forEach(w => { if (w !== w0) try { w.destroy(); } catch (_) {} }); d(); }; }
      return out;
    }

    /* ---------------- keys (2.8's player map, R43; SR3 and V2's own) */
    const onKey = e => {
      if (dead || o.keys === false || e.defaultPrevented || e.isComposing || e.metaKey || e.ctrlKey || e.altKey) return;
      const topM = UI.sheet && UI.sheet.top ? UI.sheet.top() : null;
      if (asDialog ? topM !== dlg : !!topM) return;                  // a sheet over the player takes the keys
      const t = e.target;
      if (t && t.closest && t.closest('[role=menu], [role=listbox], .popover, .calc')) return;
      const inField = typing(t);
      if (e.key === 'Escape') { if (asDialog) { e.preventDefault(); close(); } return; }
      try { if (UI.prefs && UI.prefs.now && (UI.prefs.now() || {}).keys === false) return; } catch (_) {}   // §2.8: shortcuts off (Esc aside)
      if (inField && e.key !== 'Enter') return;
      const key = e.key.length === 1 ? e.key.toUpperCase() : e.key;
      const done = () => e.preventDefault();
      // the question takes its own keys first: What happened?'s 1–6, picks while hidden, and Second look's and the walk's check
      const wh = !inField && col.querySelector('.rv-what');
      if (wh && /^[1-6]$/.test(e.key)) { if (wh._pick(+e.key - 1)) done(); return; }
      if (walk && !inField) {
        const s = cur ? stepOf(cur) : 0;
        if (s === 1 && ws && ws.key(e)) { done(); return; }
        if (e.key === 'Enter' && !(t && t.closest && t.closest('button, a'))) { done(); walkNext(); return; }
      }
      if (second && ws && !(cur && cur._second)) {
        if (key === 'K' && !e.shiftKey) { const ord = [null, 'sure', 'unsure', 'guess']; conf = ord[(ord.indexOf(conf) + 1) % ord.length]; paintConf(); done(); return; }
        if (ws.key(e)) { done(); return; }
      }
      if (inField) return;
      if (hidden && !second && !walk && ws && !(cur && cur._local) && ws.key(e)) { done(); return; }
      if (e.key === 'Enter' && second && cur && cur._second && !(t && t.closest && t.closest('button, a'))) { done(); next(); return; }
      if (e.shiftKey) {
        if (key === 'T' && act('twin_menu')) done();
        return;
      }
      const map = {
        ArrowLeft: prev, ArrowRight: next, J: next, K: second ? null : prev,
        N: () => (o.nKey === 'unseen' ? nextUnseen() : nextMiss()), U: nextUnseen,
        H: () => (second ? justShow() : walk || pair ? false : hide(!hidden)),
        T: () => act('twin'), E: () => act('again'), Y: () => act('history') || (cur && cur.q ? openHistory(cur) : false),
        B: () => (on.save && !pair ? toggle('save') : false), M: () => (on.mark && !pair ? toggle('mark') : false), V: () => (pair ? false : details()),
        R: () => (pair ? false : report(cur)), G: calcToggle, F: refOpen,
      };
      const f = map[key];
      if (!f) return;
      if (f() !== false) done();
    };
    doc.addEventListener('keydown', onKey);                        // on the document: focus can land on body when a node it sat on is replaced

    /* ---------------- swipe (SR16, V14): left and right move within the filter, down on the header closes */
    (() => {
      let s = null;
      scroll.addEventListener('pointerdown', e => {
        if (e.pointerType !== 'touch') return;
        if (e.clientX < 24 || e.clientX > innerWidth - 24) return;
        if (e.target.closest('.q-table, .q-figure, .tex, .table-wrap, input, textarea, .calc, .rv-segs, .twin-tile')) return;
        s = { x: e.clientX, y: e.clientY };
      });
      scroll.addEventListener('pointerup', e => {
        if (!s) return;
        const dx = e.clientX - s.x, dy = e.clientY - s.y;
        s = null;
        if (Math.abs(dx) < 60 || Math.abs(dy) > Math.abs(dx) * Math.tan(Math.PI / 6)) return;
        if (dx < 0) next(); else prev();
      });
      scroll.addEventListener('pointercancel', () => { s = null; });
      let t0y = null;
      top.addEventListener('pointerdown', e => { if (e.pointerType === 'touch' && asDialog && !e.target.closest('button')) t0y = e.clientY; });
      top.addEventListener('pointerup', e => { if (t0y !== null && e.clientY - t0y > 80) close(); t0y = null; });
    })();

    /* ---------------- Review's bar: one orange on the screen. While its action bar shows, the pane's Twin is a .btn */
    const rhBar = pane && !asDialog ? doc.querySelector('.rh-bar') : null;
    function syncTwin(scope) {
      const bar = !!(rhBar && rhBar.firstElementChild);
      const roots = scope && scope.querySelectorAll ? [scope, root] : [root];   // the observer passes its records: ignore them
      new Set(roots.flatMap(r => [...r.querySelectorAll('.split.twin')])).forEach(sp => {
        if (sp.dataset.lead === undefined) sp.dataset.lead = sp.classList.contains('primary') ? '1' : '0';
        const lead = sp.dataset.lead === '1' && !bar;
        sp.classList.toggle('primary', lead);
        [...sp.children].forEach(b => { b.classList.toggle('pill', lead); b.classList.toggle('btn', !lead); });
      });
    }
    const barWatch = rhBar && typeof MutationObserver === 'function' ? new MutationObserver(syncTwin) : null;
    if (barWatch) barWatch.observe(rhBar, { childList: true });

    /* ---------------- close */
    function close(how) {
      if (dead) return;
      dead = true;
      if (barWatch) barWatch.disconnect();
      twinRuns.forEach(r => { try { r.destroy(); } catch (_) {} });
      if (ws) { try { ws.destroy(); } catch (_) {} }
      dropPre();
      if (dlg && UI.calc && UI.calc.isOpen) UI.calc.close();
      doc.removeEventListener('keydown', onKey);
      removeEventListener('popstate', onPop);
      if (pushed && how !== 'pop') { ignorePop = true; try { history.back(); } catch (_) {} }
      if (dlg) { try { dlg.close(); } catch (_) {} dlg.remove(); doc.documentElement.classList.remove('rv-open'); }
      else root.remove();
      call('close', at, { ms: Math.round(performance.now() - t0) });
      if (asDialog && opener && opener.isConnected && typeof opener.focus === 'function') opener.focus({ preventScroll: true });
    }

    /* ---------------- start */
    show();
    if (dlg) (col.querySelector('.rv-what-c') || col).focus({ preventScroll: true });
    return {
      el: root,
      get at() { return at; },
      get item() { return cur; },
      get ws() { return ws; },
      get hidden() { return hidden; },
      go, next, prev, nextMiss, hide, close, destroy: () => close('destroy'),
      update(i, patch) { if (!items[i]) return; items[i] = rvPrep(Object.assign({}, items[i], patch, { _rv: false }), i); dropPre(); if (i === at) rebuild(); else syncAll(); },
      setItems(list, i) { items = (list || []).map(rvPrep); computeOrder(); dropPre(); at = Math.max(0, Math.min(items.length - 1, i ?? at)); rebuild(); },
      setFilter(f, lab) { filter = f || null; filterLabel = lab || ''; computeOrder(); dropPre(); if (!order.includes(at)) go(order[0]); else syncAll(); },
    };
  }
  review.at = rvAt;

  /* ------------------------------------------------------------ UI.history (R23; Review 9, P9, V8)
     The whole question type, on every set of numbers: a sheet (560px; full screen on a phone).
     UI.history(ctx, o) -> sheet api
       ctx  {template} | {session, question_id}, plus skill, seed (this question), norm (the pane's
            trap: the This mistake only toggle), lock: 'answer' (before answering in practice:
            rows show, Open waits) | 'live' (a live test or an unanswered challenge: nothing opens)
       o    load(params) -> family   default GET /api/review/family?template= | ?session=&question_id=
                                     [&norm=][&cursor=]
            onOpen(row)              the Review pane loads the row; default a read-only review sheet
                                     from GET /api/review/item?template=&seed=
       family {template, skill, name, summary {seen, right, mixed, repaired, repeats, median_ms},
               trend {first: ['wrong', 'right', ...], median_first, median_last, ready},
               open [{trap_id, label, owed, of}], verdict {kind, text, label, start {body} | href},
               attempts [{id, at, source, sitting, href, tier, result, given_label, mistake, norm, ms,
                          flagged, seed, template, tries [{given_label, correct, ms, reason}], openable}],
               next} */
  const H_RESULT = { right: ['correct', 'Right'], wrong: ['incorrect', 'Wrong'], repaired: ['repaired', 'Repaired'], repeat: ['repeat', 'Repeat'], mixed: ['mixed', 'Mixed'], blank: ['blank', 'Blank'] };
  const H_VERDICT = { same_trap: 'Learn it', slow: 'Speed drill · 8', fluent: 'Keep warm · 3', faster: 'Another like this', held: 'Check in now' };
  function historySheet(ctx = {}, o = {}) {
    if (!UI.sheet) return null;
    if (ctx.lock === 'live') { toast('After the test'); return null; }
    let rows = [], next = null, fam = null, onlyNorm = false, allSeen = null, loading = false;
    const headEl = h('div', { class: 'hist-head' });
    const bodyEl = h('div', { class: 'hist-body', 'aria-busy': 'true' });
    const moreB = h('button', { type: 'button', class: 'btn sm hist-more', text: 'Load more', hidden: true });
    moreB.addEventListener('click', () => load(true));
    const sheet = UI.sheet({ title: `History · ${ctx.skill || 'this question type'}`, size: 'm', className: 'hist-sheet', body: b => {
      b.append(h('p', { class: 'meta hist-sub', text: UI.subjectOf(ctx.template) === 'rw' ? 'This kind of question, on every passage.' : 'This kind of question, on every set of numbers.' }));
      if (ctx.lock === 'answer') b.append(h('p', { class: 'help hist-lock', text: 'Open after you answer: reading a solved one first would make this answer unclean.' }));
      b.append(headEl, bodyEl, moreB);
      if (UI.skel) UI.skel(bodyEl, 'rows:5');
    } });
    const params = cursor => {
      const p = {};
      if (ctx.template) p.template = ctx.template; else { p.session = ctx.session; p.question_id = ctx.question_id; }
      if (onlyNorm && ctx.norm) p.norm = ctx.norm;
      if (cursor) p.cursor = cursor;
      return p;
    };
    async function load(more) {
      if (loading) return;
      loading = true;
      moreB.setAttribute('aria-busy', 'true');
      try {
        const p = params(more ? next : null);
        const d = o.load ? await o.load(p) : await UI.api(`/review/family?${new URLSearchParams(p)}`);
        fam = more ? Object.assign({}, fam, { next: d.next }) : d;
        rows = more ? rows.concat(d.attempts || []) : (d.attempts || []);
        next = d.next || null;
        if (!onlyNorm && d.summary) allSeen = d.summary.seen;
        if (!more && (d.skill || d.name) && sheet.setTitle) sheet.setTitle(`History · ${d.name || d.skill}`);
        draw();
      } catch (e) {
        bodyEl.removeAttribute('aria-busy');
        const msg = e && e.status === 409 ? 'After the test: its questions stay closed until then.' : 'Couldn’t load this history.';
        bodyEl.replaceChildren(h('p', { class: 'error', text: msg }), e && e.status === 409 ? null : h('button', { type: 'button', class: 'btn sm', text: 'Try again', onclick: () => load(more) }));
      } finally { loading = false; moreB.removeAttribute('aria-busy'); }
    }
    function draw() {
      bodyEl.removeAttribute('aria-busy');
      headEl.replaceChildren();
      const s = fam.summary || {};
      // P9: the type's trend in one line
      const tr = fam.trend;
      if (tr && tr.first && tr.first.length) {
        const g = h('span', { class: 'hist-trend', 'aria-label': `First tries: ${tr.first.map(x => (x === 'right' || x === true ? 'right' : 'wrong')).join(', ')}` });
        tr.first.forEach(x => g.append(h('span', { class: 'hist-g ' + (x === 'right' || x === true ? 'ok' : 'no'), 'aria-hidden': 'true', text: x === 'right' || x === true ? '✓' : '✕' })));
        headEl.append(h('p', { class: 'hist-trendline' }, g, tr.median_first && tr.median_last ? ` · median ${msx(tr.median_first)} → ${msx(tr.median_last)}` : '', tr.ready ? ` · ${tr.ready}` : ''));
      }
      headEl.append(h('p', { class: 'hist-sum meta', text: [`seen ${s.seen ?? rows.length}`, `right ${s.right ?? 0}`, s.mixed ? `mixed ${s.mixed}` : null, s.repaired ? `repaired ${s.repaired}` : null,
        s.repeats ? `repeats ${s.repeats}` : null, s.median_ms ? `median ${msx(s.median_ms)}` : null].filter(Boolean).join(' · ') }));
      (fam.open || []).forEach(m => headEl.append(h('p', { class: 'hist-open' }, UI.pips ? UI.pips(m.owed ?? 2, m.of ?? 2) : null, ' ', m.label)));
      // V8: a verdict with its one next step, and This mistake only
      const v = fam.verdict;
      if (v && v.text) {
        const btn = v.start || v.href ? h(v.href ? 'a' : 'button', { class: 'btn sm', type: v.href ? null : 'button', href: v.href || null, text: v.label || H_VERDICT[v.kind] || 'Start' }) : null;
        if (btn && v.start && v.start.body) btn.addEventListener('click', async () => {
          btn.setAttribute('aria-busy', 'true');
          try { const d = await UI.api('/drill', { method: 'POST', body: v.start.body }); location.href = `/practice/session/?id=${encodeURIComponent(d.id)}`; }
          catch (e) { btn.removeAttribute('aria-busy'); toast((e && e.message) || 'That didn’t start.'); }
        });
        headEl.append(h('p', { class: 'hist-verdict' }, h('span', { class: 'chip on', text: v.text }), ' ', btn));
      }
      if (ctx.norm) {
        const id = uid('hn');
        const cb = h('input', { type: 'checkbox', id, checked: onlyNorm ? true : null });
        cb.addEventListener('change', () => { onlyNorm = cb.checked; load(false); });
        headEl.append(h('label', { class: 'check-inline hist-only', for: id }, cb, ' This mistake only', onlyNorm && allSeen !== null ? h('span', { class: 'meta', text: ` · ${s.seen ?? rows.length} of ${allSeen}` }) : null));
      }
      if (!rows.length) {
        bodyEl.replaceChildren(h('p', { class: 'hist-empty', text: 'No attempts yet. This is your first question of this kind.' }));
        moreB.hidden = true;
        return;
      }
      const tb = h('tbody');
      const tbl = h('table', { class: 'table compact hist-t' },
        h('caption', { class: 'sr', text: 'Every attempt on this question type, newest first' }),
        h('thead', {}, h('tr', {}, ['#', 'When and where', 'Difficulty', 'Result and mistake', 'Time', ''].map(c => h('th', { scope: 'col', text: c })))), tb);
      rows.forEach((r, i) => {
        const [st, word] = H_RESULT[r.result] || [r.result || 'answered', cap(r.result || '')];
        const mine = ctx.seed !== undefined && ctx.seed !== null && r.seed === ctx.seed && (!ctx.template || r.template === undefined || r.template === ctx.template);
        const can = r.openable !== false && ctx.lock !== 'answer';
        const openB = h('button', { type: 'button', class: 'quiet sm', text: 'Open', disabled: can ? null : true, title: can ? `Open this exact question` : 'Open after you answer' });
        openB.addEventListener('click', () => open(r));
        const when = r.at ? `${UI.date ? UI.date(r.at, 'short') : r.at}${/T\d/.test(r.at) ? ' ' + new Date(r.at).toTimeString().slice(0, 5) : ''}` : '';
        const res = h('td', { class: 'hist-res' },
          h('span', { class: 'hist-res1' }, UI.cell ? UI.cell(st, '', { static: true, size: 'sm', flag: r.flagged || null }) : null,
            h('span', { text: `${word}${r.given_label && st !== 'correct' && st !== 'repaired' ? ` · picked ${r.given_label}` : ''}${r.flagged ? ' · flagged' : ''}` })),
          r.mistake ? h('span', { class: 'hist-mis', text: r.mistake }) : null);
        const tr2 = h('tr', { class: mine ? 'hist-this' : null },
          h('td', { class: 'mono', text: String(i + 1) }),
          h('td', {}, h('span', { class: 'hist-when mono', text: when }), mine ? h('span', { class: 'rv-tag', text: 'this question' }) : null,
            h('span', { class: 'hist-src' }, r.href ? h('a', { class: 'qlink', href: r.href, text: r.sitting || cap(r.source || '') }) : r.sitting || cap(r.source || ''))),
          h('td', {}, r.tier && UI.dbars ? UI.dbars(r.tier) : cap(r.tier || '')),
          res,
          h('td', { class: 'mono', text: r.ms ? msx(r.ms) : '–' }),
          h('td', {}, openB));
        tb.append(tr2);
        // V8: every try inside the answer it belongs to
        if (r.tries && r.tries.length > 1) {
          const sub = h('tr', { class: 'hist-tries', hidden: true }, h('td', { colspan: '6' }, h('ol', {}, r.tries.map((x, j) => h('li', { text: `#${j + 1} · ${x.given_label ?? '–'} · ${x.ms ? msx(x.ms) : '–'} · ${x.correct ? 'Right' : 'Wrong'}${!x.correct && x.reason ? ' · ' + x.reason : ''}` })))));
          const tg = h('button', { type: 'button', class: 'quiet sm hist-tg', 'aria-expanded': 'false' }, `${r.tries.length} tries`, icon('caret_down', 14));
          tg.addEventListener('click', () => { sub.hidden = !sub.hidden; tg.setAttribute('aria-expanded', String(!sub.hidden)); });
          res.append(tg);
          tb.append(sub);
        }
      });
      bodyEl.replaceChildren(h('div', { class: 'table-wrap hist-wrap' }, tbl));
      moreB.hidden = !next;
    }
    async function open(r) {
      if (o.onOpen) { sheet.close(); return o.onOpen(r); }
      if (ctx.onOpen) { sheet.close(); return ctx.onOpen(r); }
      let d = null;
      try { d = await UI.api(`/review/item?${new URLSearchParams({ template: r.template || ctx.template, seed: r.seed })}`); }
      catch (e) { toast((e && e.message) || 'That question is not open to you.'); return null; }
      const q = d.question || d;
      const fb = { correct: r.result === 'right' || r.result === 'repaired', given: r.given ?? null, answer: d.answer, answer_index: d.answer_index, reasons: d.reasons, rationale: d.rationale, accepted: d.accepted, steps: d.steps, about: d.about };
      return UI.sheet({ title: `${q.name || ctx.skill || 'Question'} · ${r.at ? (UI.date ? UI.date(r.at, 'short') : r.at) : ''}`, size: 'l', className: 'hist-q', body: b => { UI.workspace(b, q, { mode: 'review', fb, bar: false }); } });
    }
    load(false);
    return sheet;
  }

  Object.assign(UI, { runner, timer, saveQueue, navigator: navPanel, checkYourWork, annotate, scratch, refDock, directions: directionsSheet, between, predictSheet, rdp,
    review, history: historySheet });
  if (location.pathname.startsWith('/dev/') && !rdp.__test()) console.error('runner.js self-test failed: rdp');
})();
