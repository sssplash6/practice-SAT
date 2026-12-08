"""Explain (beta): a voice for a few demo questions, the October video's voice (ElevenLabs "brian" via OpenRouter).

    set -a; source ~/.config/satbank-openrouter.env; set +a
    PYTHONPATH=. python3 tools/explain_voice.py TEMPLATE [TEMPLATE ...]

For each template's seed-1 explanation (the explains cache), Haiku writes one spoken line per step, one for the
result and one for the crossed choices (math said for the ear), then each line is read into an mp3 under
web/drawinghand/voice/<template>/. web/drawinghand/voice/index.json lists them; /drawinghand/ plays a line while
the hand draws its step.
"""
import json
import pathlib
import sys

from server import api_explain as ex, db

OUT = pathlib.Path(__file__).resolve().parent.parent / "web" / "drawinghand" / "voice"
TTS, VOICE = "elevenlabs/eleven-v4-turbo", "brian"
PROMPT = """You write the voiceover for a tutor's hand that is solving an SAT Math question on screen. You get the
question, the written steps (a "why" sentence and a math line each), the result and the trap notes. For each written
step write what the tutor says while writing it: one or two short spoken sentences, at most 28 words, warm and direct,
second person. Say the math line for the ear ("r equals 36 over 2, which is 18"; "x squared"; "the square root of 324
pi"), never symbols or LaTeX. Never add facts or change any number. Then "result": one sentence with the answer and,
for multiple choice, its letter. Then "choices" (multiple choice only, else null): one sentence while the wrong
choices are crossed out, naming what makes them traps, at most 22 words.
Reply JSON only: {"steps": ["...", ...], "result": "...", "choices": "..." | null}"""


def lines(template: str, it, body: dict) -> dict:
    brief = {"question": it.stem, "choices": list(it.choices), "answer": it.answer, "steps": body["steps"],
             "result": body["result"], "traps": body.get("traps") or {}}
    for _ in range(2):
        txt, _cost = ex._ask([{"role": "system", "content": PROMPT}, {"role": "user", "content": json.dumps(brief, ensure_ascii=False)}])
        d = ex._parse(txt)
        if d and len(d.get("steps") or []) == len(body["steps"]) and d.get("result"):
            return d
    raise SystemExit(f"{template}: no usable narration")


def speak(text: str, path: pathlib.Path) -> None:
    import urllib.request
    req = urllib.request.Request("https://openrouter.ai/api/v1/audio/speech", method="POST",
                                 headers={"Authorization": f"Bearer {ex._key()}", "Content-Type": "application/json"},
                                 data=json.dumps({"model": TTS, "input": text, "voice": VOICE, "response_format": "mp3"}).encode())
    with urllib.request.urlopen(req, timeout=90, context=ex._tls()) as r:
        path.write_bytes(r.read())


def main(templates: list[str]) -> None:
    db.init()
    index_path = OUT / "index.json"
    index = json.loads(index_path.read_text()) if index_path.exists() else {}
    for t in templates:
        row = db.one("SELECT body FROM explains WHERE template=? AND seed=1", t)
        if not row:
            raise SystemExit(f"{t}: no seed-1 explanation (run tools/explain_samples.py)")
        body, it = json.loads(row["body"]), ex._item(t, 1)
        say = lines(t, it, body)
        folder = OUT / t
        folder.mkdir(parents=True, exist_ok=True)
        entry, chars = {"seed": 1, "steps": [], "result": None, "choices": None, "text": say}, 0
        for i, text in enumerate(say["steps"]):
            speak(text, folder / f"{i + 1}.mp3"); chars += len(text)
            entry["steps"].append(f"/drawinghand/voice/{t}/{i + 1}.mp3")
        speak(say["result"], folder / "result.mp3"); chars += len(say["result"])
        entry["result"] = f"/drawinghand/voice/{t}/result.mp3"
        if it.fmt == "mcq" and say.get("choices"):
            speak(say["choices"], folder / "choices.mp3"); chars += len(say["choices"])
            entry["choices"] = f"/drawinghand/voice/{t}/choices.mp3"
        index[t] = entry
        index_path.write_text(json.dumps(index, ensure_ascii=False, indent=1))
        print(f"{t}: {len(say['steps'])} steps, {chars} chars (~${chars * 0.00004:.3f})")


if __name__ == "__main__":
    main(sys.argv[1:])
