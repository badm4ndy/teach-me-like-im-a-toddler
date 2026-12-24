#!/usr/bin/env python3
"""Teach Me Like I'm a Toddler: turn a small JSON file into a picture book that explains one thing.

    python3 build.py story.json           opens the book, waits, then prints their guesses and what they want next
    python3 build.py story.json --file    makes story.html instead, a book you can keep or send to somebody

Needs Python 3.8 or newer and nothing else. The JSON format is in SKILL.md.
The drawings come from OpenMoji. With no internet, the book uses the computer's own emoji.
"""
import base64
import json
import secrets
import sys
import threading
import urllib.request
import webbrowser
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
DRAWINGS = "https://cdn.jsdelivr.net/npm/openmoji@17.0.0/color/svg/"
LONGEST = 130        # letters on one page. More than this stops being a picture book.
MOST_PAGES = 16      # more than this is two books
WAIT = 2 * 60 * 60   # seconds to keep the book open before giving up
SIZES = ("small", "medium", "big")


class Oops(Exception):
    """Something in the story needs fixing. The message says what."""


def short(text, where, limit=LONGEST):
    if not isinstance(text, str) or not text.strip():
        raise Oops(f"{where} needs some words.")
    if len(text) > limit:
        raise Oops(f"{where} is {len(text)} letters. Keep it under {limit}, or split it up.")
    return text.strip()


def drawings(raw, where):
    if not isinstance(raw, list) or not 1 <= len(raw) <= 5:
        raise Oops(f"{where}: draw needs 1 to 5 pictures, like [\"🏠\", \"🌳\"].")
    done = []
    for one in raw:
        one = {"pic": one} if isinstance(one, str) else one
        if not isinstance(one, dict) or not isinstance(one.get("pic"), str) or not one["pic"].strip():
            raise Oops(f"{where}: a picture should look like \"🏠\" or {{\"pic\": \"🏠\", \"size\": \"big\"}}.")
        if one.get("size", "medium") not in SIZES:
            raise Oops(f"{where}: a picture can be small, medium or big.")
        done.append({"pic": one["pic"].strip(), "size": one.get("size", "medium"), "up": bool(one.get("up"))})
    return done


def choices(raw, where, fewest):
    if not isinstance(raw, list) or not fewest <= len(raw) <= 3 or not all(isinstance(c, dict) for c in raw):
        raise Oops(f"{where} needs {fewest} to 3 boxes, like {{\"text\": \"In the sky\", \"pic\": \"☁️\"}}.")
    return [{"text": short(c.get("text"), f"{where}, box {n}", 40), "pic": str(c.get("pic", "")).strip()}
            for n, c in enumerate(raw, 1)]


def read_story(data):
    if not isinstance(data, dict) or not isinstance(data.get("pages"), list) or not data["pages"]:
        raise Oops("The story needs a title and some pages.")
    if len(data["pages"]) > MOST_PAGES:
        raise Oops(f"That's {len(data['pages'])} pages. Keep it to {MOST_PAGES}, and save the rest for another chapter.")
    pages = []
    for i, raw in enumerate(data["pages"], 1):
        where = f"Page {i}"
        if not isinstance(raw, dict):
            raise Oops(f"{where} should look like {{\"say\": \"One sentence.\", \"draw\": [\"🏠\"]}}.")
        page = {"say": short(raw.get("say"), where), "draw": drawings(raw.get("draw"), where), "night": bool(raw.get("night"))}
        if raw.get("again"):
            page["again"] = short(raw["again"], f"{where}, again")
        if "guess" in raw:
            page["guess"] = choices(raw["guess"], f"{where}, guess", 2)
            for n, (box, given) in enumerate(zip(page["guess"], raw["guess"]), 1):
                box["right"] = given.get("right") is True
                box["then"] = short(given.get("then"), f"{where}, box {n}, then")
            if sum(box["right"] for box in page["guess"]) != 1:
                raise Oops(f"{where}: exactly one guess should be marked right.")
        pages.append(page)
    sources = data.get("sources")
    if not isinstance(sources, list) or not sources:
        raise Oops("The story needs sources: where you checked that it's true.")
    for source in sources:
        if not isinstance(source, dict) or not source.get("title"):
            raise Oops("A source should look like {\"title\": \"Red Hat\", \"url\": \"https://...\"}.")
        if source.get("url") and not str(source["url"]).startswith(("https://", "http://")):
            raise Oops(f"The link for {source['title']} should start with https://")
    return {"title": short(data.get("title"), "The title", 60), "cover": drawings(data.get("cover"), "The cover"),
            "pages": pages, "remember": short(data.get("remember"), "remember"),
            "more": choices(data.get("more"), "more", 1),
            "sources": [{"title": str(s["title"]), "url": str(s.get("url", ""))} for s in sources]}


def fetch(pic):
    """One OpenMoji drawing as a data link, or None. Some file names keep the invisible FE0F mark and some don't."""
    full = "-".join(f"{ord(c):04X}" for c in pic)
    for name in dict.fromkeys([full.replace("-FE0F", ""), full]):
        try:
            with urllib.request.urlopen(f"{DRAWINGS}{name}.svg", timeout=10) as answer:
                svg = answer.read(300_000)
            if b"<svg" in svg:
                return "data:image/svg+xml;base64," + base64.b64encode(svg).decode()
        except OSError:
            pass
    return None


def collect(story):
    wanted = [d["pic"] for d in story["cover"]] + [c["pic"] for c in story["more"]]
    for page in story["pages"]:
        wanted += [d["pic"] for d in page["draw"]] + [g["pic"] for g in page.get("guess", [])]
    wanted = [pic for pic in dict.fromkeys(wanted) if pic]
    with ThreadPoolExecutor(8) as pool:
        found = dict(zip(wanted, pool.map(fetch, wanted)))
    missing = [pic for pic, svg in found.items() if not svg]
    if missing:
        print(f"Using this computer's own emoji for: {' '.join(missing)}", flush=True)
    return {pic: svg for pic, svg in found.items() if svg}


def render(story, live):
    data = json.dumps({**story, "pics": story.get("pics", {}), "live": live}, ensure_ascii=False).replace("<", "\\u003c")
    return (HERE / "page.html").read_text(encoding="utf-8").replace("/*STORY*/null", data, 1)


def as_text(story, answers):
    """answers: {"guesses": [number or None, one per guessing page], "again": [page numbers], "more": number or None}"""
    def pick(number, options):
        if number is not None and not (type(number) is int and 0 <= number < len(options)):
            raise ValueError("not one of the boxes")
        return None if number is None else options[number]

    asked = [p for p in story["pages"] if "guess" in p]
    if not isinstance(answers, dict) or not isinstance(answers.get("guesses"), list) or len(answers["guesses"]) != len(asked):
        raise ValueError("wrong number of guesses")
    if not isinstance(answers.get("again"), list):
        raise ValueError("again should be a list")
    lines = [f"They read all of: {story['title']}"]
    for page, number in zip(asked, answers["guesses"]):
        box = pick(number, page["guess"])
        said = "no idea" if box is None else f"{box['text']} ({'right' if box['right'] else 'not quite'})"
        lines.append(f"Guess: {page['say']} -> {said}")
    for number in answers["again"]:
        lines.append(f"Needed it said another way: {pick(number, story['pages'])['say']}")
    wanted = pick(answers.get("more"), story["more"])
    lines.append(f"Next chapter, please: {wanted['text']}" if wanted else "That's enough for now.")
    return "\n".join(lines)


def tell(story, wait=WAIT, open_page=webbrowser.open):
    """Show the book on this computer only, and wait for the end. Returns the answers, or None if nobody finished."""
    key, finished, result = secrets.token_urlsafe(16), threading.Event(), {}
    page = render(story, live=True).encode()

    class Handler(BaseHTTPRequestHandler):
        def reply(self, code, body=b"", kind="text/plain"):
            self.send_response(code)
            self.send_header("Content-Type", f"{kind}; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            self.reply(200, page, "text/html") if self.path == f"/{key}" else self.reply(404)

        def do_POST(self):
            size = int(self.headers.get("Content-Length") or 0)
            if self.path != f"/{key}" or not 0 < size < 10_000:
                return self.reply(404)
            try:
                result["text"] = as_text(story, json.loads(self.rfile.read(size)))
            except (ValueError, AttributeError, TypeError):
                return self.reply(400)
            self.reply(200, b"ok")
            finished.set()

        def log_message(self, *_):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    link = f"http://127.0.0.1:{server.server_port}/{key}"
    print(f"The book is open at {link}", flush=True)
    open_page(link)
    try:
        finished.wait(wait)
    finally:
        server.shutdown()
        server.server_close()
    return result.get("text")


def main(args):
    files = [a for a in args if not a.startswith("--")]
    if len(files) != 1 or set(args) - set(files) - {"--file"}:
        print(__doc__)
        return 2
    source = Path(files[0]).resolve()
    try:
        story = read_story(json.loads(source.read_text(encoding="utf-8")))
    except FileNotFoundError:
        print(f"Can't find {source}")
        return 1
    except json.JSONDecodeError as problem:
        print(f"{source.name} has a typo on line {problem.lineno}: {problem.msg}")
        return 1
    except Oops as problem:
        print(problem)
        return 1
    story["pics"] = collect(story)
    if "--file" in args:
        out = source.with_suffix(".html")
        out.write_text(render(story, live=False), encoding="utf-8")
        print(out)
        return 0
    answers = tell(story)
    if answers is None:
        print("Nobody finished the book, so there are no answers.")
        return 1
    print(f"\n{answers}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
