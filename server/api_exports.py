"""Exports (/exports/): anyone holding the exports right (server/rights.py: the owner token, or a signed-in
admin given Exports on the Admins page) prints or downloads
any of the material with its key. A full test, a practice set from chosen skills, a fixed form (the
diagnostics and the Math shelf sections) or a word list.

Questions are built on a Builder of their own with nothing seen, so an export is new every time and
touches no student's history; nothing is stored. Every route answers 403 to anyone without the right,
since the questions carry their answers and explanations.
"""

from __future__ import annotations

import secrets

from fastapi import APIRouter, Depends, HTTPException

from . import blueprint, deps, practice, words
from .api_tests import FORM_IDS, FORMS, MOCKS, m2_avoid
from .rights import Who, need

router = APIRouter()

TIERS = ("easy", "medium", "hard")
SET_MAX = 120
MODULE_NAME = {"module1": "Module 1", "module2_upper": "Module 2 (harder)", "module2_lower": "Module 2 (easier)"}


EXPORTS = need("exports")


def _builder(who: Who) -> practice.Builder:
    return practice.Builder(f"export:{who.learner or 'owner'}:{secrets.token_hex(4)}", set(), set())


def _subjects(subject: str) -> tuple[str, ...]:
    return deps.SUBJECTS[::-1] if subject == "both" else (deps.subject_param(subject),)   # R&W first, as on test day


@router.get("/api/exports")
def catalogue(who: Who = Depends(EXPORTS)) -> dict:
    """What the page's pickers offer."""
    topics = practice.catalogue()["topics"]
    skills = {s: [] for s in deps.SUBJECTS}
    for slug in practice.catalogue()["by_topic"]:
        skills[deps.subject_of(slug)].append({"slug": slug, "name": topics[slug].name, "domain": topics[slug].domain})
    forms = [{"id": f"d{i}", "name": f"{'Math' if s == 'math' else 'Reading and Writing'} diagnostic {n}"}
             for s in deps.SUBJECTS for n, i in enumerate(FORM_IDS[s], 1)]
    forms += [{"id": f"m{k}", "name": f"Math shelf section {k}"} for k in MOCKS]
    lists = [{"id": c["id"], "name": c["name"], "count": c["count"]}
             for g in words.content()["collections"] for c in g["collections"] if "select" in c]
    return {"skills": skills, "forms": forms, "words": [{"id": "all", "name": "Every word", "count": len(words.content()["entries"])}] + lists}


@router.get("/api/exports/test")
def full_test(subject: str = "both", route: str = "upper", who: Who = Depends(EXPORTS)) -> dict:
    """A full section per subject: module 1 and the module 2 of the route (upper, lower or both)."""
    b = _builder(who)
    if route not in ("upper", "lower", "both"):
        raise HTTPException(422, "route is upper, lower or both")
    forms = ["module1"] + [f"module2_{r}" for r in ("upper", "lower") if route in (r, "both")]
    sections = [{"subject": s, "modules": [{"name": MODULE_NAME[f], "questions": qs}
                                           for f, qs in zip(forms, section_modules(s, forms, b))]}
                for s in _subjects(subject)]
    return {"kind": "test", "sections": sections}


def section_modules(subject: str, forms: list[str], b: practice.Builder) -> list[list[dict]]:
    """Module 1, then each module 2, from one Builder: a Math module 2 repeats none of module 1's
    template families, stems or questions (as a sitting's module 2 does, api_tests.m2_avoid)."""
    out = [blueprint.module(forms[0], b, subject=subject)]
    avoid = m2_avoid(out[0], subject)
    return out + [blueprint.module(f, b, subject=subject, avoid=avoid) for f in forms[1:]]


@router.get("/api/exports/set")
def practice_set(subject: str = "math", topics: str = "", n: int = 20, tiers: str = "easy,medium,hard",
                 formats: str = "both", order: str = "mixed", who: Who = Depends(EXPORTS)) -> dict:
    """A practice set from chosen skills (all of the subject's when none), under custom-test rules."""
    b = _builder(who)
    subject = deps.subject_param(subject)
    known = [t for t in practice.catalogue()["by_topic"] if deps.subject_of(t) == subject]
    picked = [t for t in topics.split(",") if t] or known
    tier_list = [t for t in tiers.split(",") if t]
    if (set(picked) - set(known) or not tier_list or set(tier_list) - set(TIERS) or not 1 <= n <= SET_MAX
            or formats not in ("both", "mcq", "spr") or order not in ("mixed", "ladder")):
        raise HTTPException(422, "check the skills, count (1-120), difficulty, format and order")
    qs = blueprint.custom(picked, n, tier_list, order, "mcq" if subject == "rw" else formats, b)
    return {"kind": "set", "sections": [{"subject": subject, "modules": [{"name": "", "questions": qs}]}]}


@router.get("/api/exports/form/{fid}")
def fixed_form(fid: str, who: Who = Depends(EXPORTS)) -> dict:
    """A diagnostic (d{id}) or a Math shelf section (m{id}, its three modules) as stored.
    meeting 2026-12-08: REPLACED. As a new sitting serves it: a retired parent's position is its corrected
    sibling (blueprint.fixed), so a printed form never carries a trap the review retired."""
    if fid[:1] == "d" and fid[1:].isdigit() and int(fid[1:]) in FORMS:
        qs = blueprint.fixed(FORMS[int(fid[1:])])
        return {"kind": "form", "sections": [{"subject": deps.subject_of(qs[0]["topic"]), "modules": [{"name": "", "questions": qs}]}]}
    m = MOCKS.get(fid[1:]) if fid[:1] == "m" else None
    if m is None:
        raise HTTPException(404, "no such form")
    return {"kind": "form", "sections": [{"subject": "math", "modules": [{"name": MODULE_NAME[f], "questions": blueprint.fixed(m[f])}
                                                                         for f in MODULE_NAME]}]}


def _plain(text: str) -> str:
    return text.replace("[[", "").replace("]]", "")


@router.get("/api/exports/words")
def word_list(list_id: str = "all", level: str = "", who: Who = Depends(EXPORTS)) -> dict:
    """A word list's rows: word, part of speech, meaning, an example, same and opposite. Roots list their
    forms and example words instead."""
    c = words.content()
    if list_id == "roots":
        return {"kind": "words", "rows": [{"word": " / ".join(r["forms"]), "pos": r["kind"], "meaning": r["meaning"],
                                           "example": ", ".join(f"{w['slug']} ({w.get('gloss', '')})" for w in r["words"]),
                                           "same": "", "opposite": "", "level": ""} for r in c["roots"].values()]}
    sel = next((x["select"] for g in c["collections"] for x in g["collections"]
                if x["id"] == list_id and "select" in x), None)
    if sel is None and list_id != "all":
        raise HTTPException(404, "no such list")
    pool = c["sat"] + c["transitions"] if sel is None else c[sel["file"]]
    rows = [w for w in pool if (not sel or (sel.get("collection") in (None, w.get("collection"))
                                            and sel.get("lists") in (None, *w.get("lists", ()))))
            and (not level or w.get("level") == level)]
    return {"kind": "words", "rows": [{"word": w["word"], "pos": w.get("pos", ""), "meaning": w.get("meaning", ""),
                                       "example": _plain((w.get("examples") or [""])[0]),
                                       "same": ", ".join(w.get("same", ())), "opposite": ", ".join(w.get("opposite", ())),
                                       "level": w.get("level", "")} for w in sorted(rows, key=lambda w: w["word"].lower())]}
