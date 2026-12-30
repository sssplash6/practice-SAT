"""Explain (beta, 2026-11-03): one math question solved step by step by an AI tutor, then drawn on the
page by a hand (web/assets/explain.js). Not in tests while they run, not in contests or the challenge.

  POST /api/explain                       {session, question_id} in a live practice set, or {template, seed}
                                          for a question this learner has answered; the steps, cached per item
  GET  /api/explain/demo                  the demo page's skills and question types (/drawinghand/)
  GET  /api/explain/demo/{t}/{seed}       one question and its key; .../steps its explanation (made on first ask)

The model gets the item's verified key, rationale and wrong-choice reasons, so it explains, never solves
blind. A reply is checked (shape, LaTeX subset, the key it lands on) and asked again once with what was wrong.
Before the answer, in practice, Explain counts as a hint on that question (half credit, no rating).
OPENROUTER_API_KEY in the environment; SATF_EXPLAIN_MODEL overrides the model.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import ssl
import time
import urllib.request
from fractions import Fraction

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from pydantic import BaseModel, Field

from satbank.registry import generate, topic_of

from . import db, deps, drill, practice, progress, scoring
from .reports import admin

router = APIRouter()
MODEL = os.environ.get("SATF_EXPLAIN_MODEL", "anthropic/claude-haiku-5.5")
DAILY = 40          # fresh explanations per learner per day; a cached one is free
DEMO_DAILY = 300    # fresh ones from the open demo page (/drawinghand/), everyone together
LETTERS = "ABCD"

PROMPT = r"""You are a calm, clear SAT Math tutor explaining one question at a whiteboard. A hand writes your steps
in the space beside the question and marks up the question itself while it goes. You get the question, its
verified correct answer, a short official explanation and why each wrong choice is wrong. Never change the
answer. Teach HOW to get it, the way a great tutor would.

Steps: 2 to 5 (2 or 3 for an easy question). Each step has:
- "why": one short plain sentence, at most 14 words (a hard limit: it is handwritten), saying what we do and why. Plain words, no LaTeX; write
  symbols as unicode (π, ², √, ≤).
- "work": the math line for this step in LaTeX without $ signs, one line, at most about 40 characters.
  Use only: \frac{}{} \sqrt{} ^{} _{} \pi \theta \times \cdot \div \pm \le \ge \ne \approx ^\circ \% \$
  \text{} \Rightarrow \angle \triangle \sim \cong \parallel \perp \sin \cos \tan \overline{} \bar{}
  \left( \right) \, \quad. Every line must be correct:
  check the arithmetic and the algebra. Prefer short lines; split long work into two steps.
- "mark" (optional, at most one per step): something to mark in the question as the step is said:
  {"do": "underline" | "circle" | "highlight", "quote": "..."}. The quote is copied character for character
  from the question text or a table cell, 1 to 6 words, and appears only once there. Step 1 usually
  underlines what is asked; circle a given number when a step uses it.

"result": {"say": "one short sentence with the final value", "work": "the final value in LaTeX",
"choice": "the correct letter" for a multiple-choice question, or null for a grid-in}.
"traps" (multiple choice only): for each wrong choice letter, a 2 to 4 word note (at most 24 characters)
naming the mistake that gives it, taken from the wrong-choice reasons, e.g. {"A": "forgot to square"}.

Reply with JSON only:
{"steps": [{"why": "...", "work": "...", "mark": {"do": "underline", "quote": "..."}}],
 "result": {"say": "...", "work": "...", "choice": "B"}, "traps": {"A": "...", "C": "...", "D": "..."}}"""

TEX_OK = {"frac", "dfrac", "tfrac", "sqrt", "pi", "theta", "alpha", "beta", "times", "cdot", "div", "pm", "le",
          "leq", "ge", "geq", "ne", "neq", "approx", "circ", "text", "mathrm", "Rightarrow", "implies", "to",
          "rightarrow", "angle", "triangle", "overline", "left", "right", "quad", "qquad", "infty", "degree", "sin", "cos",
          "tan", "sim", "cong", "parallel", "perp", "bar", "ldots", "cdots", "dots", "lvert", "rvert", "mid", "lt", "gt",
          "Delta"}
TEX_CMD = re.compile(r"\\([A-Za-z]+)")
NORM = str.maketrans({"\u2212": "-", "\u2013": "-", "\u2014": "-", "\u00a0": " ", "\u2019": "'", "\u2018": "'",
                      "\u201c": '"', "\u201d": '"'})


def _norm(s: str) -> str:
    """One char for one char (the page maps a match back onto its own text the same way)."""
    return (s or "").translate(NORM)


def _init() -> None:
    db.conn().executescript("""
      CREATE TABLE IF NOT EXISTS explains (template TEXT, seed INTEGER, body TEXT, model TEXT, ms INTEGER,
        cost REAL, at TEXT, PRIMARY KEY(template, seed));
      CREATE TABLE IF NOT EXISTS explain_log (learner TEXT, template TEXT, seed INTEGER, fresh INTEGER, at TEXT);
      CREATE INDEX IF NOT EXISTS explain_log_day ON explain_log(learner, at);
    """)


def init() -> None:
    _init()


def _item(template: str, seed: int):
    try:
        return generate(template, seed)
    except KeyError:
        raise HTTPException(404, "no such question") from None


def _table_text(table) -> list[str]:
    """A table is rows of cells, the header row first."""
    return [str(c) for r in table or [] for c in (r if isinstance(r, (list, tuple)) else [r])]


def _brief(it) -> str:
    lines = [f"Question: {it.stem}"]
    cells = _table_text(it.table)
    if cells:
        lines.append(f"Table: {json.dumps(it.table, ensure_ascii=False)}")
    if getattr(it, "figure_alt", None):
        lines.append(f"Figure: {it.figure_alt}")
    if it.fmt == "mcq":
        lines += [f"{LETTERS[i]}) {c}" for i, c in enumerate(it.choices)]
        lines.append(f"Correct answer: {it.answer}) {it.choices[LETTERS.index(it.answer)]}")
        wrong = [f"{LETTERS[i]}: {r}" for i, r in enumerate(it.reasons) if r and LETTERS[i] != it.answer]
        if wrong:
            lines.append("Why the wrong choices are wrong (each is what a student gets if they...): " + "; ".join(wrong))
    else:
        lines.append(f"This is a grid-in (the student types the value). Correct answer: {it.answer}")
    lines.append(f"Official explanation: {it.rationale}")
    return "\n".join(lines)


def _number(s: str) -> Fraction | None:
    s = re.sub(r"\\[dt]?frac\{([^{}]+)\}\{([^{}]+)\}", r"(\1)/(\2)", s or "")
    s = re.sub(r"\\text\{[^{}]*\}|\\[,;!]|\\quad|[{}\s$]", "", s).replace("\u2212", "-").replace(",", "")
    s = s.split("=")[-1]
    m = re.fullmatch(r"\(?(-?\d+(?:\.\d+)?)\)?(?:/\(?(-?\d+(?:\.\d+)?)\)?)?", s)
    if not m:
        return None
    a = Fraction(m.group(1))
    return a / Fraction(m.group(2)) if m.group(2) else a


def check(it, data) -> tuple[dict, list[str]]:
    """The reply cleaned for the page, and what is wrong with it (empty: use it)."""
    bad: list[str] = []
    if not isinstance(data, dict) or not isinstance(data.get("steps"), list):
        return {}, ["reply is not {steps: [...], result: {...}}"]
    text = _norm("\n".join([it.stem, *_table_text(it.table)]))
    steps = []
    for i, s in enumerate(data["steps"][:6], 1):
        if not isinstance(s, dict):
            bad.append(f"step {i} is not an object")
            continue
        why, work = str(s.get("why") or "").strip(), str(s.get("work") or "").strip()
        if not why or not work:
            bad.append(f"step {i} needs both why and work")
        if len(why) > 130:
            bad.append(f"step {i} why is too long: at most 14 words")
        if len(work) > 90:
            bad.append(f"step {i} work is too long ({len(work)} chars): split it")
        unknown = sorted(set(TEX_CMD.findall(work)) - TEX_OK)
        if unknown:
            bad.append(f"step {i} uses LaTeX the board cannot write: " + ", ".join("\\" + u for u in unknown))
        if work.count("{") != work.count("}"):
            bad.append(f"step {i} work has unbalanced braces")
        out = {"why": why[:200], "work": work}
        m = s.get("mark")
        if isinstance(m, dict) and m.get("do") in ("underline", "circle", "highlight"):
            q = _norm(str(m.get("quote") or "")).strip()
            if q and q in text:                # a quote that is not there is dropped, not a reason to ask again
                out["mark"] = {"do": m["do"], "quote": q}
        steps.append(out)
    if not 1 <= len(steps) <= 6:
        bad.append("give 2 to 5 steps")
    r = data.get("result") if isinstance(data.get("result"), dict) else {}
    result = {"say": str(r.get("say") or "").strip()[:200], "work": str(r.get("work") or "").strip(), "choice": None}
    if not result["say"] or not result["work"]:
        bad.append("result needs say and work")
    if it.fmt == "mcq":
        choice = str(r.get("choice") or "").strip().upper()[:1]
        if choice != it.answer:
            bad.append(f"result.choice must be {it.answer}, the verified answer")
        result["choice"] = it.answer
    else:
        # a grid-in with several right answers keys them as "33, 37, 39" (a thousands comma has no space)
        wants = [w for w in (_number(a) for a in [str(it.answer), *str(it.answer).split(", ")]) if w is not None]
        got = _number(result["work"])
        if wants and got is not None and not any(abs(float(w - got)) <= 1e-6 * max(1, abs(float(w))) for w in wants):
            bad.append(f"result.work must equal the verified answer {it.answer}")
    traps = {}
    if it.fmt == "mcq" and isinstance(data.get("traps"), dict):
        for k, v in data["traps"].items():
            k = str(k).strip().upper()[:1]
            v = str(v).strip().rstrip(".")
            if k in LETTERS[:len(it.choices)] and k != it.answer and 0 < len(v) <= 30:   # a longer note is left off
                traps[k] = v
    return {"steps": steps, "result": result, "traps": traps}, bad


def _key() -> str:
    k = os.environ.get("OPENROUTER_API_KEY")
    if not k:
        raise HTTPException(503, "Explain is not set up on this server (no OPENROUTER_API_KEY)")
    return k


def _ask(messages: list[dict]) -> tuple[str, float]:
    req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", method="POST",
                                 headers={"Authorization": f"Bearer {_key()}", "Content-Type": "application/json"},
                                 # it thinks first (most of the tokens); the cap keeps a hard item from running out before the JSON
                                 data=json.dumps({"model": MODEL, "messages": messages, "max_tokens": 4000,
                                                  "reasoning": {"max_tokens": 2000},
                                                  "response_format": {"type": "json_object"},
                                                  "usage": {"include": True}}).encode())
    with urllib.request.urlopen(req, timeout=45, context=_tls()) as r:
        out = json.load(r)
    return out["choices"][0]["message"]["content"] or "", float((out.get("usage") or {}).get("cost") or 0)


def _tls():
    """certifi's roots when it is there (a python.org Python on a Mac has none of its own)."""
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        return None


def _parse(txt: str):
    m = re.search(r"\{.*\}", txt or "", re.S)
    try:
        return json.loads(m.group(0)) if m else None
    except ValueError:
        return None


def make(it) -> tuple[dict, float, int]:
    """Ask, check, ask once more with the problems; the second reply is used if it is clean."""
    t0, cost = time.monotonic(), 0.0
    messages = [{"role": "system", "content": PROMPT}, {"role": "user", "content": _brief(it)}]
    for _ in range(2):
        try:
            txt, c = _ask(messages)
        except Exception as e:                      # network, quota, a 5xx: one more try, then give up
            txt, c = f"ERROR {e}", 0.0
        cost += c
        clean, bad = check(it, _parse(txt))
        if not bad:
            return clean, cost, int((time.monotonic() - t0) * 1000)
        messages += [{"role": "assistant", "content": txt},
                     {"role": "user", "content": "Fix these and reply with the whole JSON again: " + "; ".join(bad)}]
    raise HTTPException(502, "the explanation did not come out right; try again")


def get(template: str, seed: int, learner: str | None = None, cap: int = DAILY) -> dict:
    row = db.one("SELECT body FROM explains WHERE template=? AND seed=?", template, seed)
    if row:
        if learner:
            db.run("INSERT INTO explain_log VALUES (?,?,?,0,?)", learner, template, seed, _now())
        return json.loads(row["body"])
    if learner:
        day = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
        n = db.one("SELECT COUNT(*) AS n FROM explain_log WHERE learner=? AND fresh=1 AND at>=?", learner, day)["n"]
        if n >= cap:
            raise HTTPException(429, f"That's today's {cap} explanations. More tomorrow.")
    it = _item(template, seed)
    body, cost, ms = make(it)
    db.run("INSERT OR REPLACE INTO explains VALUES (?,?,?,?,?,?,?)", template, seed, json.dumps(body), MODEL, ms,
           cost, _now())
    if learner:
        db.run("INSERT INTO explain_log VALUES (?,?,?,1,?)", learner, template, seed, _now())
    return body


def _now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def _math(template: str) -> None:
    if deps.subject_of(template) == "rw":
        raise HTTPException(400, "Explain is for math questions")


def _unmoved(was: dict | None, template: str, seed: int) -> None:
    """The steps are written for today's question at this seed: none for a student who was given other options or
    other numbers. A sentence reworded since is still the same problem."""
    it = _item(template, seed)
    numbers = lambda stem: sorted(re.findall(r"\d+", stem or ""))
    if was and (list(was.get("choices") or []) != list(it.choices) or numbers(was.get("stem")) != numbers(it.stem)):
        raise HTTPException(409, "This question has been replaced since you answered it, so Explain can't open it.")


class ExplainIn(BaseModel):
    session: str | None = Field(None, max_length=64)
    question_id: str | None = Field(None, max_length=16)
    template: str | None = Field(None, max_length=120)
    seed: int | None = None


@router.post("/api/explain")
def explain(body: ExplainIn, x_learner: str | None = Header(default=None)) -> dict:
    learner = deps.writer_of(x_learner)
    if body.session and body.question_id:
        row = deps.mine(deps.session_or_404(body.session), learner)
        if row["kind"] != "drill" or ("contest" in row.keys() and row["contest"]):
            raise HTTPException(403, "Explain is not on here")
        cfg, served = drill._cfg(row), drill._served(row)
        q = next((x for x in served if x["id"] == body.question_id and x.get("kind", "question") == "question"), None)
        if q is None:
            raise HTTPException(400, "that question is not in this set")
        template, seed = q["key"], q["seed"]
        _math(template)
        _unmoved(q, template, seed)
        if body.question_id not in db.load_answers(row) and not row["finished"]:
            if cfg.get("feedback") == "end":
                raise HTTPException(409, "Explain opens when the set ends")
            # before the answer it counts as a hint: half credit, no rating (progress.credit, ratings)
            hints = cfg.setdefault("hints", {})
            hints[body.question_id] = max(1, hints.get(body.question_id, 0))
            cfg.setdefault("explained", [])
            if body.question_id not in cfg["explained"]:
                cfg["explained"].append(body.question_id)
            drill._save(row["id"], cfg, served)
    elif body.template and body.seed is not None:
        template, seed = body.template, body.seed
        _math(template)
        if not db.one("SELECT 1 FROM attempts WHERE learner=? AND template=? AND seed=? LIMIT 1",
                      learner, template, seed):
            raise HTTPException(403, "answer it first")
        _unmoved(progress.served(learner, template, seed), template, seed)
    else:
        raise HTTPException(422, "send session and question_id, or template and seed")
    return {"template": template, "seed": seed, **get(template, seed, learner)}


# the demo page (/drawinghand/): skill -> question type -> a question to try Explain on. Open where
# SATF_EXPLAIN_DEMO=1 (a laptop), else behind the admin token. Seed 1 of each type is made ahead
# (tools/explain_samples.py); "New numbers" picks another seed and the steps are made on the spot.
def demo(request: Request, x_admin: str | None = Header(default=None)) -> None:
    if os.environ.get("SATF_EXPLAIN_DEMO") != "1":
        admin(request, x_admin)


def types() -> dict[str, list[str]]:
    """Math skill -> its question types, in the practice map's order."""
    return {topic: list(ts) for topic, ts in practice.catalogue()["by_topic"].items() if deps.subject_of(topic) != "rw"}


@router.get("/api/explain/demo", dependencies=[Depends(demo)])
def demo_list() -> dict:
    return {"model": MODEL, "skills": [{"topic": topic, "types": [{"template": t, "name": drill.type_name(t),
                                                               "about": " ".join((drill._about(t) or "").split())} for t in ts]}
                                       for topic, ts in types().items()]}


@router.get("/api/explain/demo/{template}/{seed}", dependencies=[Depends(demo)])
def demo_question(template: str, seed: int) -> dict:
    """The question and its key (the page checks an answer itself)."""
    _math(template)
    it = _item(template, seed)
    q = {"id": f"x{seed}", "type": it.fmt, "stem": it.stem, "choices": list(it.choices), "latex": list(it.latex_choices),
         "figure": it.figure, "figure_alt": getattr(it, "figure_alt", None), "table": it.table,
         "table_title": getattr(it, "table_title", None), "topic": topic_of(template), "difficulty": it.difficulty,
         "skill": it.skill, "type_name": drill.type_name(template), "template": template, "seed": seed}
    fb = {"answer": it.answer, "answer_index": LETTERS.index(it.answer) if it.fmt == "mcq" else None,
          "rationale": it.rationale, "reasons": [r or None for r in it.reasons], "type_name": q["type_name"]}
    if it.fmt == "spr":
        fb["accepted"] = scoring.accepted_forms(str(it.answer))
    return {"question": q, "fb": fb}


@router.get("/api/explain/demo/{template}/{seed}/steps", dependencies=[Depends(demo)])
def demo_steps(template: str, seed: int) -> dict:
    _math(template)
    return get(template, seed, learner="demo", cap=DEMO_DAILY)
