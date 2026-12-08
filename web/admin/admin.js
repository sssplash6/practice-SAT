/* Admin helpers shared by every admin page: who is asking (the owner token, asked once, kept for this tab and
   sent as X-Admin; or a signed-in admin, whose X-Learner carries their rights: server/rights.py), the admin bar
   (the tabs they hold rights for, and Lock for the token), CSV export and a few formatters. */
window.AD = (() => {
  'use strict';
  const KEY = 'satf.admin';
  function h(tag, attrs = {}, ...kids) {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (v === null || v === undefined || v === false) continue;
      if (k === 'class') e.className = v;
      else if (k === 'text') e.textContent = v;
      else if (k.startsWith('on') && typeof v === 'function') e.addEventListener(k.slice(2), v);
      else e.setAttribute(k, v === true ? '' : v);
    }
    for (const k of kids.flat(3)) if (k !== null && k !== undefined && k !== false) e.append(k instanceof Node ? k : String(k));
    return e;
  }
  const tok = {
    get() { try { return sessionStorage.getItem(KEY) || ''; } catch (_) { return ''; } },
    set(v) { try { if (v) sessionStorage.setItem(KEY, v); else sessionStorage.removeItem(KEY); } catch (_) {} },
  };
  class Gate extends Error {}      // no way in: the token box
  class NoRight extends Error {}   // a signed-in admin without this page's right (or it was just taken away)
  // the token when there is one (it wins on the server), else the signed-in account
  async function headers(extra) {
    const o = { 'X-Tz': String(new Date().getTimezoneOffset()), ...(extra || {}) };
    if (tok.get()) o['X-Admin'] = tok.get();
    else if (window.UI && UI.learner) { try { await UI.ready; } catch (_) {} o['X-Learner'] = UI.learner(); }
    return o;
  }
  // GET by default; a body POSTs it (or `method`). Errors carry the server's own words.
  async function api(path, body, method) {
    const token = !!tok.get();
    const o = { method: method || (body === undefined ? 'GET' : 'POST'), headers: await headers() };
    if (body !== undefined) { o.headers['content-type'] = 'application/json'; o.body = JSON.stringify(body); }
    const r = await fetch('/api/admin' + path, o);
    const swap = r.headers.get('X-Learner-Swap');
    if (swap && /^d:[0-9a-z]{32}$/.test(swap) && window.UI && UI.useLearner) UI.useLearner(swap, { same: true });
    if (r.status === 403 && token) { tok.set(''); me = null; throw new Gate('That token is not right.'); }
    if (r.status === 403) { if (me && me.rights.length) throw new NoRight('no access'); throw new Gate(''); }
    if (r.status === 429) { tok.set(''); me = null; throw new Gate('Too many wrong tokens from here. Wait ten minutes, then try again.'); }
    if (/pdf/.test(r.headers.get('content-type') || '') && r.ok) return r.blob();
    let data = null;
    try { data = await r.json(); } catch (_) {}
    const said = data && typeof data.detail === 'string' ? data.detail : '';
    if (r.status === 404 && said === 'Not Found') throw new Gate('The admin panel is off: set SATF_ADMIN_TOKEN on the server.');
    const told = data && data.detail && typeof data.detail.message === 'string' ? data.detail.message : '';
    if (!r.ok) throw Object.assign(new Error(said || told || `Something went wrong (HTTP ${r.status}).`), { status: r.status, data });
    return data;
  }

  // who is asking (GET /api/admin/me), asked once a page load: {owner, email, name, rights}
  let me = null;
  async function who() {
    if (!me) me = await api('/me');
    return me;
  }
  const can = right => !!(me && me.rights.includes(right));

  // the admin bar, the same on every admin page; the current page is marked. Each tab needs one right
  // (server/rights.py); a signed-in admin sees only theirs, the token box all of them, as before.
  const PAGES = [['/admin/', 'Overview', 'students'], ['/admin/stats/', 'Stats', 'students'], ['/admin/students/', 'Students', 'students'], ['/admin/tests/', 'Tests', 'tests'],
    ['/admin/access/', 'Access', 'access'], ['/admin/reports/', 'Reports', 'reports'], ['/admin/leads/', 'Leads', 'leads'], ['/admin/admins/', 'Admins', 'admins']];
  const here = () => { const p = location.pathname.replace(/index\.html$/, ''); return p === '/admin/student/' ? '/admin/students/' : p; };
  const RIGHT_NAME = { students: 'Students', tests: 'Tests', access: 'Access', reports: 'Reports', exports: 'Exports', admins: 'Admins', leads: 'Leads' };
  const rightHere = () => (PAGES.find(p => p[0] === here()) || [])[2] || 'students';
  function nav() {
    const cur = here();
    const lock = h('button', { type: 'button', class: 'quiet adm-lock', title: 'Forget the token in this tab' }, UI.icon('key', 16), 'Lock');
    lock.addEventListener('click', () => { tok.set(''); location.reload(); });
    const tabs = PAGES.filter(p => !me || me.owner || me.rights.includes(p[2]));
    const first = tabs[0] ? tabs[0][0] : '/admin/';
    return h('header', { class: 'adm-bar' },
      h('a', { class: 'adm-brand', href: me && !me.owner ? first : '/admin/' }, h('img', { src: '/assets/mark.svg', alt: '', width: 22, height: 22 }), h('span', { text: 'Admin' })),
      h('nav', { class: 'adm-nav', 'aria-label': 'Admin' }, tabs.map(([href, label]) =>
        h('a', { href, 'aria-current': href === cur ? 'page' : null, text: label }))),
      tok.get() ? lock : me && me.email ? h('span', { class: 'adm-who', title: 'Signed in as', text: me.name || me.email }) : null);
  }
  // a tab whose right they lack: a plain message, and none of its data is asked for
  // onToken, when given, offers the token box too (the owner may be signed in as an admin with fewer rights)
  function noAccess(root, title, onToken) {
    const tabs = PAGES.filter(p => me && me.rights.includes(p[2]));
    const go = tabs[0] ? [tabs[0][0], `Go to ${tabs[0][1]}`] : can('exports') ? ['/exports/', 'Go to Exports'] : null;
    root.replaceChildren(h('h1', { class: 'h1', text: title }), h('div', { class: 'adm-card adm-noaccess', role: 'status', 'data-nofold': '' },
      h('h2', { text: 'No access' }),
      h('p', { text: `Your account doesn’t have the ${RIGHT_NAME[rightHere()]} right this page needs. The owner, or an admin who holds it, can give it to you on the Admins page.` }),
      h('div', { class: 'adm-acts' }, go ? h('a', { class: 'btn sm', href: go[0], text: go[1] }) : null,
        onToken ? h('button', { type: 'button', class: 'quiet', text: 'Use the admin token', onclick: onToken }) : null)));
  }
  function mountNav(root) {
    const main = root.closest('main') || root.parentNode;
    const old = main.querySelector(':scope > .adm-bar');
    const bar = nav();
    if (old) old.replaceWith(bar); else main.prepend(bar);
  }

  // finds out who is asking, then runs go() when they hold this page's right; with no way in, the token box
  function boot(root, title, go) {
    const ask = msg => {
      mountNav(root);
      const f = h('input', { class: 'field', type: 'password', autocomplete: 'current-password', 'aria-label': 'Admin token', placeholder: 'Admin token' });
      const err = h('p', { class: 'field-err', role: 'alert', hidden: !msg, text: msg || '' });
      const open = () => { if (f.value.trim()) { tok.set(f.value.trim()); me = null; run(); } };
      f.addEventListener('keydown', e => { if (e.key === 'Enter') open(); });
      root.replaceChildren(h('h1', { class: 'h1', text: title }), h('div', { class: 'adm-gate' }, h('label', { class: 'label', text: 'Admin token' }),
        h('div', { class: 'adm-row' }, f, h('button', { type: 'button', class: 'pill sm', text: 'Open', onclick: open })), err,
        h('p', { class: 'help', text: 'It is the SATF_ADMIN_TOKEN on the server. Kept for this tab only.' })));
      f.focus();
    };
    const fail = async e => {
      if (e instanceof NoRight) {      // their rights changed while the page was open: ask again, show what is left
        me = null;
        try { await who(); } catch (e2) { ask(e2 instanceof Gate ? e2.message : ''); return; }
        mountNav(root);
        noAccess(root, title, () => ask(''));
      } else if (e instanceof Gate) ask(e.message);
      else root.replaceChildren(h('p', { class: 'field-err', text: e.message }), h('button', { class: 'btn sm', type: 'button', text: 'Try again', onclick: run }));
    };
    const run = async () => {
      if (!me) root.replaceChildren(h('div', { class: 'adm', 'aria-busy': 'true', 'aria-label': 'Loading' }, UI.skel(null, { w: 220, h: 26 }), UI.skel(null, 'card'), UI.skel(null, 'table:6')));
      try { await who(); } catch (e) { me = null; fail(e instanceof NoRight ? new Gate('') : e); return; }
      mountNav(root);
      if (!can(rightHere())) { noAccess(root, title, () => ask('')); return; }
      root.replaceChildren(h('div', { class: 'adm', 'aria-busy': 'true', 'aria-label': 'Loading' }, UI.skel(null, { w: 220, h: 26 }), UI.skel(null, 'card'), UI.skel(null, 'table:6')));
      try { await go(); } catch (e) { fail(e); }
    };
    run();
  }

  // a spreadsheet of what is on screen. A cell that a spreadsheet would read as a formula gets a leading
  // apostrophe (names and groups are typed by people); the BOM keeps Cyrillic and Uzbek letters readable in Excel.
  function csv(name, cols, rows) {
    const cell = v => {
      let s = v === null || v === undefined ? '' : String(v);
      if (/^[=+\-@\t\r]/.test(s)) s = `'${s}`;
      return /[",\n\r]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
    };
    const text = [cols.map(c => cell(c[0])).join(','), ...rows.map(r => cols.map(c => cell(c[1](r))).join(','))].join('\r\n');
    save(new Blob(['﻿' + text], { type: 'text/csv;charset=utf-8' }), `${name}-${new Date().toISOString().slice(0, 10)}.csv`);
  }
  function save(blob, filename) {
    const url = URL.createObjectURL(blob);
    const a = h('a', { href: url, download: filename, hidden: true });
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 4000);
  }

  // a select of the groups: '' is everyone; keeps the choice in the address (?group=)
  function groupSelect(groups, value, onChange, all = 'All groups') {
    const sel = h('select', { class: 'field', 'aria-label': 'Group' }, h('option', { value: '', text: all }),
      groups.map(g => h('option', { value: g, text: g, selected: g === value || null })));
    sel.addEventListener('change', () => onChange(sel.value));
    return sel;
  }
  // the page's filters in its address, so a link or a reload opens the same view
  const param = (k, v) => {
    const u = new URL(location.href);
    if (v) u.searchParams.set(k, v); else u.searchParams.delete(k);
    history.replaceState(history.state, '', u);
  };
  const arg = k => new URLSearchParams(location.search).get(k) || '';

  const num = n => (n === null || n === undefined ? '-' : Number(n).toLocaleString('en-US'));
  const pct = x => (x === null || x === undefined ? '-' : `${Math.round(x * 100)}%`);
  const dur = m => (m === null || m === undefined ? '-' : m >= 60 ? `${Math.floor(m / 60)} h ${m % 60} min` : `${m} min`);
  const day = s => (s ? new Date(s.length === 10 ? `${s}T12:00:00` : s).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' }) : '-');
  const ago = s => {
    if (!s) return 'never';
    const d = (Date.now() - new Date(s).getTime()) / 864e5;
    return d < 1 / 24 ? 'just now' : d < 1 ? `${Math.round(d * 24)} h ago` : d < 2 ? 'yesterday' : d < 30 ? `${Math.round(d)} days ago` : day(s);
  };
  const tone = x => (x === null || x === undefined ? '' : x >= 0.7 ? 'good' : x >= 0.45 ? 'mid' : 'low');
  const band = b => (b ? `${b[0]}–${b[1]}` : '-');
  // this week against last: "▲ 12%" / "▼ 3 pts" / null when there is nothing to compare
  const change = (now, prev, pts) => {
    if (now === null || now === undefined || prev === null || prev === undefined || (!pts && !prev)) return null;
    const d = pts ? Math.round((now - prev) * 100) : Math.round((now - prev) / prev * 100);
    return `${d > 0 ? '▲' : d < 0 ? '▼' : '='} ${Math.abs(d)}${pts ? ' pts' : '%'} vs last week`;
  };
  // a sitting's integrity in a few words: what the teacher looks for first (Tests page, the student page)
  const mmss = ms => { const t = Math.round((ms || 0) / 1000); return `${Math.floor(t / 60)}:${String(t % 60).padStart(2, '0')}`; };
  const integrity = ig => {
    if (!ig) return '-';
    const bits = [];
    if (ig.left_n) bits.push(`left ${ig.left_n}× · ${mmss(ig.left_ms)}`);
    if (ig.copy_n) bits.push(`copy ${ig.copy_n}`);
    if (ig.paste_n) bits.push(`paste ${ig.paste_n}`);
    if (ig.fs_n) bits.push(`fullscreen off ${ig.fs_n}`);
    return bits.length ? bits.join(' · ') : 'Clean';
  };
  const student = ref => `/admin/student/?s=${encodeURIComponent(ref)}`;

  // The stats filters, the same on Overview, Students and the student page (admin_stats.py reads them):
  // the dates (a preset or From..To), group, subject, status and a search, in the address so a view can be
  // shared. keys picks which show; onChange(values) runs after each change. A phone gets one Filters button.
  const RANGES = [['today', 'Today'], ['7', '7 days'], ['30', '30 days'], ['90', '90 days']];
  const SUBJECTS = [['math', 'Math'], ['rw', 'R&W']];
  const STATUSES = [['active', 'Active this week'], ['quiet', 'Inactive 7+ days'], ['not_started', 'Not started'],
    ['risk', 'Any risk'], ['falling', 'Score falling'], ['plan', 'Behind on plan'], ['flagged', 'Flagged test']];
  const shortDay = s => new Date(`${s}T12:00:00`).toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
  const rangeLabel = v => (v && v.includes('..') ? v.split('..').map(x => (x ? shortDay(x) : '')).join(' to ') : null);
  function filters(host, keys, o = {}) {
    // one options list, shared with the filter bar, so a custom range added here is named there too
    const custom = { value: 'custom', label: 'Custom dates' };
    const ranges = [...RANGES.map(([value, label]) => ({ value, label })), custom];
    const own = v => { if (rangeLabel(v) && !ranges.some(r => r.value === v)) ranges.splice(ranges.length - 1, 0, { value: v, label: rangeLabel(v) }); };
    own(arg('range'));
    const groups = [...(o.groups || []).map(g => ({ value: g, label: g })), { value: '-', label: 'No group' }];
    const defs = {
      q: { key: 'q', type: 'search', label: 'Search students', placeholder: 'Search name or email' },
      range: { key: 'range', type: 'select', label: 'Dates', options: ranges, default: '30' },
      group: { key: 'group', type: 'select', label: 'Group', options: groups, all: 'All' },
      subject: { key: 'subject', type: 'select', label: 'Subject', options: SUBJECTS.map(([value, label]) => ({ value, label })), all: 'Both' },
      status: { key: 'status', type: 'select', label: 'Status', options: STATUSES.map(([value, label]) => ({ value, label })), all: 'Everyone' },
    };
    let last = arg('range') && arg('range') !== 'custom' ? arg('range') : '30';
    const keep = o.keep || ['range'];
    // every filter kept in the row (the student page): no Filters sheet on a phone
    const bar = UI.filterBar(host, keys.map(k => defs[k]), { url: true, label: 'Filters', keep, sheet: keys.every(k => keep.includes(k)) ? false : undefined, onChange: v => {
      if (v.range === 'custom') { setTimeout(pick, 0); return; }     // after the list that picked it has closed
      last = v.range;
      if (o.onChange) o.onChange(v);
    } });
    // Custom dates: two days in a popover by the Dates control; Apply sets FROM..TO, closing keeps the old range
    function pick() {
      const anchor = bar.el.querySelector('[data-fkey="range"]') || bar.el;
      const [a, z] = last.includes('..') ? last.split('..') : ['', ''];
      const today = new Date(Date.now() - new Date().getTimezoneOffset() * 6e4).toISOString().slice(0, 10);
      const from = h('input', { type: 'date', class: 'field sm', value: a, max: today, 'aria-label': 'From' });
      const to = h('input', { type: 'date', class: 'field sm', value: z || today, max: today, 'aria-label': 'To' });
      let done = false;
      UI.pop(anchor, (p, res) => h('div', { class: 'date-form adm-dates' }, h('label', { class: 'label', text: 'From' }), from, h('label', { class: 'label', text: 'To' }), to,
        h('button', { type: 'button', class: 'pill sm', text: 'Apply', onclick: () => {
          if (!from.value && !to.value) return;
          const v = `${from.value}..${to.value}`;
          own(v);
          done = true;
          res.close();
          bar.set('range', v);
        } })), { label: 'Custom dates', onClose: () => { if (!done) bar.set('range', last); } });
    }
    return { el: bar.el, values: () => bar.values(), set: bar.set };
  }
  // the filters as a query string for the API ('' for a default); `only` picks keys
  function query(v, only) {
    const u = new URLSearchParams();
    for (const [k, x] of Object.entries(v || {})) if (x && x !== 'custom' && (!only || only.includes(k)) && !(k === 'range' && x === '30')) u.set(k, x);
    const s = u.toString();
    return s ? `?${s}` : '';
  }
  // the range in words, from the server's filters: "Oct 21 to Nov 19" (a single day: "Nov 19")
  const span = f => (f.from === f.to ? day(f.from) : `${shortDay(f.from)} to ${day(f.to)}`);
  const before = f => (f.days === 1 ? 'the day before' : `the ${f.days} days before`);
  // the range against the one before: "▲ 12%" / "▼ 3 pts"; null when there is nothing to compare
  const delta = (now, prev, pts) => {
    if (now === null || now === undefined || prev === null || prev === undefined || (!pts && !prev)) return null;
    const d = pts ? Math.round((now - prev) * 100) : Math.round((now - prev) / prev * 100);
    return `${d > 0 ? '▲' : d < 0 ? '▼' : '='} ${Math.abs(d)}${pts ? ' pts' : '%'}`;
  };
  const hours = m => (m === null || m === undefined ? '-' : m >= 600 ? `${num(Math.round(m / 60))} h` : dur(m));
  const signed = n => (n === null || n === undefined ? '-' : n > 0 ? `+${n}` : n < 0 ? `−${Math.abs(n)}` : '0');
  // the risk flags, in words, as small tags
  const RISK = { inactive: 'Inactive 7+ days', falling: 'Score falling', plan: 'Behind on plan', flagged: 'Flagged test' };
  const RISK_TIP = { inactive: 'No answer in the last 7 days', falling: 'The latest score is 40 or more points under the one before',
    plan: 'Under half of the planned study days kept so far in this range', flagged: 'A test sitting in this range was flagged for integrity' };
  const riskTags = rs => (rs && rs.length ? h('span', { class: 'adm-risks' }, rs.map(r => h('span', { class: 'adm-tag amber', title: RISK_TIP[r], text: RISK[r] || r }))) : null);
  // weakest skills first, each with its accuracy as an orange meter (Overview for a group, the student page for one);
  // more(s) is the end of the small line under the name: how many students, or when it was last practised
  const weakList = (rows, more, none) => (rows.length ? h('ul', { class: 'adm-list' }, rows.map(s => h('li', {},
    h('div', {}, h('span', { class: 'adm-name', text: s.name }), h('span', { class: 'adm-sm', text: [s.subject === 'rw' ? 'R&W' : 'Math', s.domain, more(s)].filter(Boolean).join(' · ') })),
    h('span', { class: 'fact' }, h('span', { class: 'adm-meter amber' }, h('i', { style: `width: ${Math.round((s.accuracy || 0) * 100)}%` })),
      h('span', { class: tone(s.accuracy), text: pct(s.accuracy) }), h('small', { text: `${num(s.answers)} answers` })))))
    : h('p', { class: 'adm-empty', text: none }));
  return { h, api, boot, nav, csv, save, headers, who, can, noAccess, Gate, NoRight, PAGES, me: () => me, forget: () => { me = null; }, groupSelect, param, arg, num, pct, dur, day, ago, tone, band, change, tok, mmss, integrity, student, weakList,
    filters, query, span, before, delta, hours, signed, RISK, RISK_TIP, riskTags, shortDay };
})();
