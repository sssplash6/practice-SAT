/* ============================================================================
   SAT Freshman -- the mock-test portal for new leads, /mock/ (server/api_lead.py)

   One GET /api/lead/me decides the screen:
     signup   no token on this device: name, phone, email, grade
     rules    signed up, nothing begun: the shape of the test and its rules
     runner   a module's clock is running: UI.runner in exam mode, answers through one
              UI.saveQueue, integrity events straight to /api/lead/event
     between  module 1 handed in: UI.between (60 s, then module 2 begins, as on the day)
     break    Reading and Writing handed in: up to 10 minutes, then Math
     done     the score (when the server sends it) and what happens next
   A lead is never a student: no X-Learner, no site chrome, no link into the practice site.
   The server owns the clock; a module's questions arrive only at its Begin.
   ========================================================================== */
(() => {
  const h = UI.h, $ = s => document.querySelector(s);
  const view = $('#view'), runHost = $('#run');
  const mmss = s => UI.mmss(Math.max(0, Math.round(s || 0)));
  const toast = t => (UI.toast ? UI.toast(t) : null);
  const SUBJ = { rw: 'Reading and Writing', math: 'Math' };
  const ls = {
    get(k) { try { return localStorage.getItem(k); } catch (_) { return null; } },
    set(k, v) { try { if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch (_) {} },
  };
  const TOKEN = 'satf.lead';
  // a link from our team (/mock/?t=...) moves the test to this device
  const linked = new URLSearchParams(location.search).get('t');
  if (linked) { ls.set(TOKEN, linked); try { history.replaceState(null, '', location.pathname); } catch (_) {} }

  const FIELD = { name: 'Enter your full name.', phone: 'Enter your phone number.', email: 'Check your email.', grade: 'Check your grade.' };
  async function api(path, body) {
    let r;
    try {
      r = await fetch('/api/lead' + path, { method: body === undefined ? 'GET' : 'POST',
        headers: { 'content-type': 'application/json', 'X-Lead': ls.get(TOKEN) || '' },
        body: body === undefined ? undefined : JSON.stringify(body) });
    } catch (_) { throw Object.assign(new Error('Can’t reach the server. Check your connection.'), { status: 0, offline: true }); }
    let data = null;
    try { data = await r.json(); } catch (_) {}
    if (!r.ok) {
      const d = data && data.detail;
      const msg = typeof d === 'string' ? d : Array.isArray(d) && d[0] ? FIELD[(d[0].loc || []).slice(-1)[0]] || 'Check the form.' : `Something went wrong (HTTP ${r.status}).`;
      throw Object.assign(new Error(msg), { status: r.status, offline: [502, 503, 504].includes(r.status) });
    }
    return data;
  }

  let D = null, run = null, queue = null, handing = false, breakT = 0, seenT = 0, lastCount = null;

  /* ---------------- screens */
  function frame() {
    destroyRun();
    clearInterval(breakT);
    runHost.hidden = true;
    view.hidden = false;
    const body = h('div', { class: 'mk-body' });
    view.replaceChildren(h('header', { class: 'mk-top' }, h('img', { src: '/assets/mark.svg', alt: '' }),
      h('span', { text: 'SAT Freshman' }), h('span', { class: 'soft', text: '· Mock test' })), body);
    window.scrollTo(0, 0);
    return body;
  }
  function card(...kids) {
    const c = h('section', { class: 'mk-card', tabindex: '-1' }, ...kids);
    frame().append(c);
    setTimeout(() => c.focus({ preventScroll: true }), 0);
    return c;
  }
  function problem(text, retry) {
    card(h('p', { class: 'mk-lead', role: 'alert', 'data-nofold': '', text }),
      h('div', { class: 'mk-acts' }, h('button', { type: 'button', class: 'pill', text: 'Try again', onclick: retry || boot })));
  }
  const first = () => String((D && D.name) || '').split(' ')[0];
  const fullscreen = () => { try { const p = document.documentElement.requestFullscreen && document.documentElement.requestFullscreen(); if (p && p.catch) p.catch(() => {}); } catch (_) {} };

  function signup() {
    const err = h('p', { class: 'field-err', role: 'alert', 'data-nofold': '', hidden: true });
    const input = (name, label, attrs) => {
      const f = h('input', Object.assign({ class: 'field', name, id: `f-${name}` }, attrs));
      return [f, h('div', { class: 'fld' }, h('label', { class: 'label', for: `f-${name}`, text: label }), f)];
    };
    const [name, nameF] = input('name', 'Full name', { type: 'text', autocomplete: 'name', required: true, maxlength: 80 });
    const [phone, phoneF] = input('phone', 'Phone', { type: 'tel', autocomplete: 'tel', required: true, maxlength: 24, placeholder: '+998 90 123 45 67' });
    const [email, emailF] = input('email', 'Email (optional)', { type: 'email', autocomplete: 'email', maxlength: 120, spellcheck: 'false' });
    const grade = h('select', { class: 'field', name: 'grade', id: 'f-grade' },
      ['', '8', '9', '10', '11', 'Finished school', 'Other'].map(g => h('option', { value: g, text: g ? (/^\d+$/.test(g) ? `Grade ${g}` : g) : 'Choose' })));
    const go = h('button', { type: 'submit', class: 'pill', text: 'Continue' });
    const form = h('form', { class: 'mk-form', novalidate: true }, nameF, phoneF, emailF,
      h('div', { class: 'fld' }, h('label', { class: 'label', for: 'f-grade', text: 'Grade' }), grade), err, h('div', { class: 'mk-acts' }, go));
    form.addEventListener('submit', async e => {
      e.preventDefault();
      err.hidden = true;
      if (name.value.trim().length < 2) { err.textContent = FIELD.name; err.hidden = false; name.focus(); return; }
      if (phone.value.replace(/\D/g, '').length < 9) { err.textContent = FIELD.phone; err.hidden = false; phone.focus(); return; }
      go.disabled = true;
      try {
        const r = await api('/start', { name: name.value, phone: phone.value, email: email.value, grade: grade.value });
        ls.set(TOKEN, r.token);
        boot();
      } catch (x) { err.textContent = x.message; err.hidden = false; go.disabled = false; }
    });
    card(h('h1', { class: 'h1', text: 'SAT mock test' }),
      h('p', { class: 'mk-lead', 'data-nofold': '', text: 'It takes about 2 hours 25 minutes.' }),
      form, h('p', { class: 'help', 'data-nofold': '', text: 'Our team uses these only to contact you about your result and our classes.' }));
    setTimeout(() => name.focus(), 0);
  }

  function rules() {
    const s = D.steps;
    const begin = h('button', { type: 'button', class: 'pill', text: 'Begin the test' });
    begin.addEventListener('click', () => { fullscreen(); beginModule(begin); });
    card(h('h1', { class: 'h1', text: `Before you begin, ${first()}` }),
      h('ul', { class: 'mk-facts' },
        h('li', {}, h('span', { text: 'Reading and Writing' }), h('span', { class: 'v', text: `2 modules · ${s[0].n} questions · ${mmss(s[0].seconds)} each` })),
        h('li', {}, h('span', { text: 'Break' }), h('span', { class: 'v', text: `up to ${Math.round(D.break_s / 60)} minutes` })),
        h('li', {}, h('span', { text: 'Math' }), h('span', { class: 'v', text: `2 modules · ${s[2].n} questions · ${mmss(s[2].seconds)} each` }))),
      h('div', { class: 'mk-sec' }, h('p', { class: 'k', text: 'Rules' }), h('ul', { class: 'mk-rules', 'data-nofold': '' },
        h('li', { text: 'Use a computer and set aside two and a half hours. Calculator and reference sheet are built in for Math.' }),
        h('li', { text: 'Module 2 of each section is harder or easier depending on module 1, as on the real SAT.' }),
        h('li', { text: 'The test runs in fullscreen. Leaving the window, switching tabs, copying and pasting are recorded and shown to our team.' }),
        h('li', { text: 'Once a module begins, its clock keeps running even if you close the page.' }),
        h('li', { text: 'You can sit the test once.' }))),
      h('div', { class: 'mk-acts' }, begin));
  }

  async function beginModule(btn) {
    if (btn) btn.disabled = true;
    try { D = await api('/begin', {}); }
    catch (e) { if (btn) btn.disabled = false; toast(e.message); return; }
    route(true);
  }

  function between() {
    const s = D.steps[D.step];
    const b = frame();
    const api2 = UI.between(b, { conditions: 'test_day', seconds: 60, title: 'Module 1 is in',
      next: `${SUBJ[s.subject]} · Module 2 · ${s.n} questions · ${mmss(s.seconds)}`,
      onBegin: async () => {
        try { D = await api('/begin', {}); route(true); }
        catch (e) { api2.busy(false); toast(e.message); }
      } });
    // the shared screen's meta line counts time away, which this page doesn't track: how many were answered instead
    const meta = api2.el.querySelector('.rn-between-tiles');
    if (meta) { if (lastCount) meta.textContent = `${lastCount.answered} of ${lastCount.of} answered`; else meta.remove(); }
  }

  function pause() {
    const clock = h('p', { class: 'mk-clock', role: 'timer' });
    const line = h('p', { class: 'mk-lead', 'data-nofold': '' });
    const begin = h('button', { type: 'button', class: 'pill', text: 'Begin Math' });
    begin.addEventListener('click', () => { fullscreen(); beginModule(begin); });
    card(h('h1', { class: 'h1', text: 'Reading and Writing is done' }), clock, line,
      h('p', { class: 'mk-lead', text: `Math: 2 modules, ${D.steps[2].n} questions and ${mmss(D.steps[2].seconds)} each, with the calculator and reference sheet.` }),
      h('div', { class: 'mk-acts' }, begin));
    const end = Date.now() + (D.break_left || 0) * 1000;
    const tick = () => {
      const left = Math.max(0, (end - Date.now()) / 1000);
      clock.textContent = mmss(left);
      line.textContent = left > 0 ? 'Your break. Math starts when you press Begin.' : 'Your break is over. Begin Math when you’re ready.';
    };
    tick();
    breakT = setInterval(tick, 1000);
  }

  function done() {
    try { if (document.fullscreenElement) document.exitFullscreen().catch(() => {}); } catch (_) {}
    const s = D.score;
    const range = b => `${b.low}–${b.high}`;
    card(h('h1', { class: 'h1', text: `Thank you, ${first()}` }),
      s ? h('div', { class: 'mk-card' }, h('p', { class: 'k', text: 'Your estimated total score' }), h('p', { class: 'mk-total', text: range(s.total) }),
        h('ul', { class: 'mk-facts' },
          h('li', {}, h('span', { text: 'Reading and Writing' }), h('span', { class: 'v', text: range(s.rw) })),
          h('li', {}, h('span', { text: 'Math' }), h('span', { class: 'v', text: range(s.math) })))) : null,
      h('p', { class: 'mk-lead', 'data-nofold': '', text: s
        ? 'This is an estimate from one mock test. Our team will call you to go through it and talk about classes.'
        : 'Your test is in. Our team will call you with your result and to talk about classes.' }));
  }

  /* ---------------- the runner */
  function destroyRun() {
    clearInterval(seenT);
    if (run) { try { run.destroy(); } catch (_) {} run = null; }
    if (queue) { try { queue.destroy(); } catch (_) {} queue = null; }
    runHost.replaceChildren();
  }

  function start(fresh) {
    const m = D.module, step = D.step, s = D.steps[step];
    const sid = `mock.${(ls.get(TOKEN) || '').slice(0, 8)}.${step}`;
    view.hidden = true;
    view.replaceChildren();
    clearInterval(breakT);
    destroyRun();
    runHost.hidden = false;
    queue = UI.saveQueue(sid, it => (it.kind === 'answer'
      ? api('/answer', { question_id: it.qid, answer: it.body.value ?? null }) : Promise.resolve()), {
      onConflict: e => { if (/time is up/.test(e.message)) timeUp(); },
      onDrop: (e, it) => { if (it.kind === 'answer') toast('One answer couldn’t be saved: ' + e.message); },
    });
    // Mark for review stays on this device (it never counts)
    const MARKS = `satf.mock.marks.${sid}`;
    let marked = {};
    try { marked = JSON.parse(ls.get(MARKS) || '{}') || {}; } catch (_) {}
    const cells = [], items = [];
    m.questions.forEach((q, i) => {
      const p = queue.pendingFor(q.id), a = p !== undefined ? p : m.answers[q.id];
      const has = a !== null && a !== undefined && a !== '';
      cells.push({ n: i + 1, qid: q.id, status: has ? 'answered' : 'unanswered', flag: !!marked[q.id] });
      items.push({ q: Object.assign({}, q, { number: i + 1 }), marked: !!marked[q.id], marks: [], note: '',
        state: { selected: q.type === 'spr' ? undefined : (has ? a : undefined), value: q.type === 'spr' ? (has ? a : '') : undefined, struck: [] } });
    });
    // when this device last had the module open: a reopened page reports the gap, so Leave or a closed tab is timed
    const SEEN = `satf.mock.seen.${sid}`, seen = Number(ls.get(SEEN)) || 0;
    const stamp = () => ls.set(SEEN, String(Date.now()));
    const last = step === D.steps.length - 1;
    run = UI.runner(runHost, {
      mode: 'exam', sid, title: `${SUBJ[s.subject]} · Module ${s.module} of 2`, short: `M${s.module}`, cells, total: cells.length, items,
      at: fresh ? 0 : undefined, clock: { secondsLeft: m.left }, conditions: 'test_day', subject: s.subject,
      calc: s.subject === 'math', ref: s.subject === 'math', annotate: true, scratch: true, directions: true,
      prefs: { test_pace: false }, queue, who: D.name, source: 'test', fullscreen: true, guardLeave: true,
      exitLabel: 'Leave', exitText: 'The clock keeps running while you’re away, and leaving is recorded. Your answers are saved.',
      resumed: !fresh && Object.keys(m.answers).length > 0,
      finishLabel: s.module === 1 ? 'Move on to module 2' : last ? 'Hand in' : 'Hand in this section',
      on: {
        select: (i, a) => queue.push('answer', m.questions[i].id, { value: a ?? null }),
        mark: (i, on) => { const id = m.questions[i].id; if (on) marked[id] = 1; else delete marked[id]; ls.set(MARKS, JSON.stringify(marked)); },
        integrity: e => api('/event', { kind: e.kind, ms: Math.min(3600000, Math.round(e.ms || 0)), q: String((e.at ?? -1) + 1) }).catch(() => {}),
        exit: () => leave(),
        finish: () => handIn(),
        timeUp: () => timeUp(),
      },
    });
    if (!fresh) api('/event', { kind: 'reload', q: '', ms: seen ? Math.min(3600000, Math.max(0, Date.now() - seen)) : 0 }).catch(() => {});
    stamp();
    seenT = setInterval(stamp, 5000);
    if (fresh && step === 0 && run.directions) setTimeout(() => run && run.directions(true), 60);
  }

  async function leave() {
    if (queue) await Promise.race([queue.wait(), new Promise(r => setTimeout(r, 5000))]);
    const back = h('button', { type: 'button', class: 'pill', text: 'Back to the test', onclick: () => { fullscreen(); boot(); } });
    card(h('h1', { class: 'h1', text: 'Your clock is still running' }),
      h('p', { class: 'mk-lead', 'data-nofold': '', text: 'Your answers are saved. Come back before the module’s time runs out.' }), h('div', { class: 'mk-acts' }, back));
  }

  function timeUp() {
    if (run) { try { run.done(); } catch (_) {} }
    handIn();
  }

  // the runner and its save queue stay alive (hidden) until the hand-in is accepted, so a retry still sends what waits
  async function handIn() {
    if (handing || !D || !D.module) return;
    handing = true;
    const step = D.step;
    if (run) lastCount = { answered: run.cells.filter(c => c.status === 'answered').length, of: run.cells.length };
    const box = h('div', { class: 'mk-card', 'aria-busy': 'true' }, h('p', { class: 'mk-lead', text: 'Saving your answers…' }));
    runHost.hidden = true;
    view.hidden = false;
    view.replaceChildren(h('div', { class: 'mk-body' }, box));
    const fail = text => {
      handing = false;
      box.removeAttribute('aria-busy');
      box.replaceChildren(h('p', { class: 'mk-lead', role: 'alert', 'data-nofold': '', text }),
        h('div', { class: 'mk-acts' }, h('button', { type: 'button', class: 'pill', text: 'Try again', onclick: handIn })));
    };
    if (queue) {
      queue.retry();
      await Promise.race([queue.wait(), new Promise(r => setTimeout(r, 15000))]);
      if (queue.size) return fail('Some answers are still saving. Check your connection, then try again. They are kept on this device.');
    }
    try { D = await api('/submit', { step }); }
    catch (e) { return fail(e.offline ? 'You’re offline. Your answers are kept on this device; hand in when you’re back.' : `Couldn’t hand in: ${e.message}`); }
    handing = false;
    route(false);
  }

  /* ---------------- boot */
  function route(fresh) {
    if (D.done) return done();
    if (D.module) return start(fresh);
    if (D.step === 0) return rules();
    if (D.step === 2) return pause();
    return between();
  }
  async function boot() {
    if (!ls.get(TOKEN)) return signup();
    const b = frame();
    if (UI.skel) { UI.skel(b, 'lines:3'); UI.skel(b, { w: 160, h: 42, r: 10 }); }
    try { D = await api('/me'); }
    catch (e) {
      if (e.status === 401) { ls.set(TOKEN, null); return signup(); }
      return problem(e.message);
    }
    route(false);
  }
  boot();
})();
