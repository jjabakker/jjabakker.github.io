#!/usr/bin/env python3
"""Says where the apps don't follow STANDARD.md. Changes nothing.

    python3 help-tools/check_site.py             all apps
    python3 help-tools/check_site.py colander    one app
"""
import json
import re
import sys

sys.dont_write_bytecode = True
from app_help import different
from build_help import SITE, build, nav

LINGUA = SITE.parent / "LinguaMorpha" / "web"


def read(path):
    return path.read_text(encoding="utf-8")


def check_links(name, text, wrong):
    for address in sorted(set(re.findall(r'(?:href|src|poster|data-index)="((?:/|#)[^"]*)"', text))):
        path, _, part = address.partition("#")
        if path.startswith("/linguamorpha/"):   # its own system; check_web_links.py
            continue
        file = SITE / path.lstrip("/") if path else SITE / name
        if path.endswith("/"):
            file /= "index.html"
        if not file.is_file():
            wrong.append(f"{name}: {address} isn't there")
        elif part and f'id="{part}"' not in read(file):
            wrong.append(f"{name}: {address} has no such place")


def check_app(slug):
    wrong, notes = [], []
    setup = json.loads(read(SITE / "help-tools" / f"{slug}.json"))
    if "TODO" in json.dumps(setup):
        wrong.append(f"help-tools/{slug}.json: still says TODO")
    for place in ("", "support/", "privacy/"):
        name = f"{slug}/{place}index.html"
        if not (SITE / name).is_file():
            wrong.append(f"{name} is missing")
            continue
        text = read(SITE / name)
        if nav(setup, page_current=place.strip("/")) not in text:
            wrong.append(f"{name}: the menu isn't the shared one")
        left = len(re.findall("TODO", text))
        if left:
            wrong.append(f"{name}: {left} × TODO")
        if "<style" in text or re.search(r' style="', text):
            wrong.append(f"{name}: has a style of its own; it belongs in assets/site.css")
        if re.search(r"\bfilms?\b", text, re.I):
            wrong.append(f"{name}: says “film”; the word is “clip”")
        if 'name="description"' not in text:
            wrong.append(f"{name}: no description for search engines")
        check_links(name, text, wrong)
        if not place:
            for need, what in (('class="hero"', "the opening with icon and headline"), ('id="get"', "the part “get”"), ('class="shots', "pictures")):
                if need not in text:
                    wrong.append(f"{name}: {what} is missing")
            on_front = text.count('<figure class="clip')
    for tag in re.findall(r"<img [^>]*>", "".join(read(f) for f in (SITE / slug).rglob("*.html"))):
        if "alt=" not in tag:
            wrong.append(f"{slug}: a picture without a description: {tag[:80]}")
    try:
        pages = build(setup)
        old = [p for p, t in pages.items() if not (SITE / p).is_file() or read(SITE / p) != t]
        if old:
            wrong.append(f"the help isn't up to date ({len(old)} files): run build_help.py {slug}")
        for name, text in pages.items():
            if name.endswith(".html"):
                check_links(name, text, wrong)
    except (SystemExit, OSError, KeyError, AttributeError) as error:
        wrong.append(f"the help can't be made: {error}")
    for app, name in different():
        if app == slug:
            wrong.append(f"the app's copy of the help window differs ({name}): run app_help.py")
    placed = {c["clip"] for c in setup["clips"]} | {"intro"}   # the introduction clip is only on the marketing page
    stored = {f.stem for f in (SITE / "assets" / slug / "clips").glob("*.mp4")}
    for clip in sorted(stored - placed):
        wrong.append(f"the clip {clip} has no place in the help")
    for clip in sorted(stored):
        if not (SITE / "assets" / slug / "clips" / f"{clip}.jpg").is_file():
            wrong.append(f"the clip {clip} has no still picture")
    front = read(SITE / slug / "index.html")
    if 'class="button" href="https://apps.apple.com' in front:
        wrong.append("the marketing page must have Apple's App Store badge, not a button")
    if 'class="badge"' not in front:
        notes.append("no App Store badge")
    for page in [SITE / "index.html", *(SITE / slug).rglob("*.html")]:
        if re.search(r"coming soon|in the next version", read(page), re.I):
            wrong.append(f"{page.relative_to(SITE)}: says that something is still to come")
    if 'class="badge"' in front and "trademarks of Apple" not in front:
        wrong.append("the marketing page has a badge, but no trademark line in its footer")
    if not stored:
        notes.append("no clips yet")
    elif (SITE / slug / "index.html").is_file() and not on_front:
        notes.append("no clip on the marketing page")
    if "intro" not in stored or 'class="intro-clip"' not in read(SITE / slug / "index.html"):
        notes.append("no introduction clip")
    home = read(SITE / "index.html")
    card = next((c for c in home.split('<section class="app-card">') if f'href="/{slug}/"' in c), "")
    if re.findall(r'href="([^"]*)"', card.split("</section>")[0]) != [f"/{slug}/"]:
        wrong.append(f"the card on the home page must have one link, to /{slug}/")
    if "TODO" in card:
        wrong.append("the card on the home page still says TODO")
    return wrong, notes, len(stored)


def check_lingua():
    wrong, notes = [], []
    if not LINGUA.is_dir():
        return [], ["the project isn't on this Mac, so it wasn't checked"], 0
    css, shared = read(LINGUA / "docs/assets/css/extra.css"), read(SITE / "assets/site.css")
    names = ("navy", "text", "muted", "line", "bg", "card")
    if len(css) < 2000:
        wrong.append("web/docs/assets/css/extra.css is (almost) empty: the site has lost its look")
    for name in names:
        ours, theirs = (re.findall(rf"--{name}:\s*(#\w+);", t) for t in (shared, css))
        if ours[:2] != theirs[:2]:
            wrong.append(f"the colour --{name} isn't that of assets/site.css: {theirs[:2]} and {ours[:2]}")
    header = LINGUA / "overrides/partials/header.html"
    if not header.is_file() or "Hans Bakker Apps" not in read(header):
        wrong.append("the shared menu is missing (web/overrides/partials/header.html)")
    docs = LINGUA / "docs"
    courses = sorted(f.stem.removesuffix("-open-questions") for f in docs.glob("*-open-questions.md"))
    listed = sorted(re.findall(r'"(\w+)"', re.search(r"var langs = \[(.*?)\]", read(docs / "assets/js/nav-expand.js"))[1]))
    if listed != courses:
        wrong.append(f"nav-expand.js lists {', '.join(listed)}; the courses are {', '.join(courses)}")
    for course in courses:
        for end in ("", ".nl", ".es"):
            if (course, end) == ("spanish", ".es"):
                continue
            for kind in ("", "-open-questions"):
                if not (docs / f"{course}{kind}{end}.md").is_file():
                    wrong.append(f"{course}{kind}{end}.md is missing")
        if not (docs / "user-guide" / course / "index.md").is_file():
            wrong.append(f"{course} has no user guide")
    for kind, has in (("Screenshots page", lambda c: (docs / f"{c}-screenshots.md").is_file()), ("Tips", lambda c: (docs / "user-guide" / c / "tips").is_dir())):
        without = [c.capitalize() for c in courses if not has(c)]
        if without:
            notes.append(f"no {kind} for {', '.join(without)}")
    clips = len(list(docs.rglob("*.mp4")))
    if not clips:
        notes.append("no clips yet")
    if 'class="intro-clip"' not in read(docs / "index.md"):
        notes.append("no introduction clip")
    return wrong, notes, clips


def main():
    apps = sorted(f.stem for f in (SITE / "help-tools").glob("*.json")) + ["linguamorpha"]
    asked = sys.argv[1:] or apps
    if set(asked) - set(apps):
        sys.exit(f"Not an app here: {', '.join(set(asked) - set(apps))}. There are {', '.join(apps)}.")
    bad = 0
    for slug in asked:
        wrong, notes, clips = check_lingua() if slug == "linguamorpha" else check_app(slug)
        bad += len(wrong)
        print(f"{'✗' if wrong else '✓'} {slug}: {clips} clips" + (f" ({'; '.join(notes)})" if notes else ""))
        for line in wrong:
            print("    " + line)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
