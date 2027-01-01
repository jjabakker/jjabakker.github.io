#!/usr/bin/env python3
"""Makes an app's help pages from the help in the app's own project: a folder of Markdown topics, one page
each, one HTML guide or the app's own help screen in Swift, which stay one page, or
one Markdown manual with numbered sections, cut into topics as its .json says.

    python3 help-tools/build_help.py colander           write /colander/help/
    python3 help-tools/build_help.py colander --check   fail if the pages aren't what the topics give

Never edit a page under /<app>/help/: change the topic in the app's project and run this again.
help-tools/<app>.json has the topic groups (without them, a folder's index.md gives them), and where each clip goes: after the block that holds "after".
Needs: pip3 install markdown
"""
import html
import json
import re
import sys
from pathlib import Path

import markdown

SITE = Path(__file__).resolve().parent.parent
LIST = re.compile(r"(- |\d+\. )")


def prepare(text):
    """The app's renderer starts a list or table without an empty line before it; Markdown needs one."""
    out, code, kind = [], False, None
    for line in text.splitlines():
        if line.startswith("```"):
            code = not code
            out.append(line)
            continue
        if code:
            out.append(line)
            continue
        now = ("list" if LIST.match(line) else "table" if line.startswith("|") else
               None if not line.strip() else (kind or "text") if line.startswith("  ") else "text")
        if now in ("list", "table") and kind == "text":
            out.append("")
        # Tags in the text are words, not HTML; inside `code` Markdown takes care of it.
        parts = re.split(r"(`[^`]*`)", line)
        line = "".join(p if p.startswith("`") else p.replace("<", "&lt;") for p in parts)
        out.append(re.sub(r"~~(.+?)~~", r"<del>\1</del>", line))
        kind = now
    return "\n".join(out)


def clip_html(slug, clip):
    name, caption = clip["clip"], html.escape(clip["caption"])
    folder = f"/assets/{slug}/clips"
    upright = clip.get("upright")
    width, height = (1080, 1920) if upright else (1920, 1080)
    return (f'<figure class="clip{" upright" if upright else ""}" id="clip-{name}">'
            f'<video controls muted playsinline preload="none" width="{width}" height="{height}" poster="{folder}/{name}.jpg" '
            f'aria-label="Clip without sound. {caption}"><source src="{folder}/{name}.mp4" type="video/mp4"></video>'
            f'<figcaption>{caption}</figcaption></figure>')


def add_clip(body, slug, clip):
    at = body.find(clip["after"])
    if at < 0 or body.find(clip["after"], at + 1) >= 0:
        sys.exit(f'{clip.get("topic", slug)}: "{clip["after"]}" must be there exactly once (for the clip {clip["clip"]})')
    for file in (f'{clip["clip"]}.mp4', f'{clip["clip"]}.jpg'):
        if not (SITE / "assets" / slug / "clips" / file).is_file():
            sys.exit(f"assets/{slug}/clips/{file} is missing")
    # The end of the outermost block: a clip never lands inside a list or table.
    end = min((m.end() for m in re.finditer(r"^</(?:ul|ol|div)>$|</p>$", body, re.M)
               if m.end() > at and not inside(body, m.end())), default=len(body))
    return body[:end] + "\n" + clip_html(slug, clip) + body[end:]


def inside(body, position):
    before = body[:position]
    return any(len(re.findall(rf"<{t}[ >]", before)) > before.count(f"</{t}>") for t in ("ul", "ol", "div"))


def nav(setup, help_current=None, page_current=None):
    """The menu at the top, the same on every page of every app. check_site.py compares the pages with it."""
    app, slug = setup["app"], setup["slug"]
    def link(name, place, current):
        return f'<a href="/{slug}/{place}/"' + (f' aria-current="{current}"' if current else "") + f">{name}</a>"
    return (f'<header class="nav"><span class="home"><a href="/">Hans Bakker Apps</a> <span class="app">· <a class="app" href="/{slug}/">{app}</a></span></span>\n'
            f'<nav aria-label="{app}">' + link("Help", "help", help_current)
            + link("Support", "support", "page" if page_current == "support" else None)
            + link("Privacy", "privacy", "page" if page_current == "privacy" else None)
            + f'<a class="get" href="{setup["get"]}">{setup.get("get_label", "Get " + app)}</a></nav></header>')


def page(setup, title, description, path, topics, body, current=None, sections=None):
    app, slug, body = setup["app"], setup["slug"], widen(body)
    menu, label = [], "On this page" if sections else "Help topics"
    search = "" if sections else (f'<input type="search" placeholder="Search Help" aria-label="Search Help" data-index="/{slug}/help/search.json">\n'
                                  '<ul class="results" aria-live="polite" hidden></ul>\n')
    if sections:
        menu.append("<h2>On this page</h2><ul>" + "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in sections) + "</ul>")
    for group, names in setup.get("groups", {}).items():
        items = "".join(f'<li><a href="/{slug}/help/{n}/"{" aria-current=\"page\"" if n == current else ""}>'
                        f'{html.escape(topics[n])}</a></li>' for n in names)
        menu.append(f"<h2>{html.escape(group)}</h2><ul>{items}</ul>")
    return f"""<!DOCTYPE html>
<!-- Made by help-tools/build_help.py from the help in the app. Don't edit this page. -->
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="https://hansbakkerapps.nl/{path}">
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
{nav(setup, "page" if current is None else "true")}
<main class="help">
<details class="topics" open><summary>{label}</summary>
{search}<div class="menu">{"".join(menu)}</div>
</details>
<article>
{body}
</article>
</main>
<footer>© 2026 Hans Bakker · <a href="/">Hans Bakker Apps</a></footer>
<script src="/assets/help.js" defer></script>
</body>
</html>
"""


def widen(body):
    """Gives the first column of each table room for its words: Safari makes it as narrow as it can."""
    def one(match):
        rows = re.findall(r"<tr>\s*<t[hd][^>]*>(.*?)</t[hd]>", match[0], re.S)
        longest = max((len(plain(r)) for r in rows), default=0)
        columns = len(re.findall(r"<t[hd][ >]", match[0].split("</tr>")[0]))
        return match[0].replace("<table>", f'<table style="--first: {min(longest, 24 if columns < 4 else 15)}ch">', 1)
    return re.sub(r"<table>.*?</table>", one, body, flags=re.S)


def plain(body):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", body)).split())


def build_guide(setup, source):
    """One HTML guide: one page, with its sections at the left."""
    slug = setup["slug"]
    body = (swift_screen(setup, source) if source.suffix == ".swift" else
            re.search(r"<main>\n(.*?)\n?</main>", source.read_text(encoding="utf-8"), re.S).group(1))
    body = re.sub(r'<div class="summary">.*?</div>\n', "", body, flags=re.S)  # its own list of sections
    body = re.sub(r"<h1>.*?</h1>", f"<h1>{setup['title']}</h1>", body, count=1)
    sections = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body)
    for clip in setup["clips"]:
        body = add_clip(body, slug, clip)
    path = f"{slug}/help/"
    return {path + "index.html": page(setup, setup["title"], setup["description"], path, {}, body, sections=sections)}


def swift_screen(setup, source):
    """The help screen of an app: part("Title", "symbol", ["line", ...]) becomes a section with its paragraphs."""
    def number(match):  # \\(Tally.defaultLimit) is the number in the app's own Tally.swift
        kind, name = match[1].split(".")
        found = re.search(rf"static let {name}\b[^=\n]*= (\d+)", (SITE / setup["numbers"] / f"{kind}.swift").read_text(encoding="utf-8"))
        return found[1] if found else sys.exit(f"{match[1]} has no number in {kind}.swift")

    out = [f"<h1>{setup['title']}</h1>", f"<p>{setup['intro']}</p>"]
    for title, lines in re.findall(r'part\("([^"]+)", "[^"]+", \[\n(.*?)\n\s*\]\)', source.read_text(encoding="utf-8"), re.S):
        out.append(f'<h2 id="{re.sub(r"[^a-z]+", "-", title.lower())}">{html.escape(title)}</h2>')
        for line in re.findall(r'^\s*"(.*)",?$', lines, re.M):
            text = html.escape(re.sub(r"\\\((\w+\.\w+)\)", number, line), quote=False)
            out.append("<p>" + re.sub(r"^(Seen|Inferred|Edited):", r"<b>\1:</b>", text) + "</p>")
    return "\n".join(out)


SECTION = re.compile(r"^#{2,3} (\d+(?:\.\d+)?[a-z]?)\.? (.+)$")


def cut_manual(setup, source):
    """A manual with numbered sections: (topic -> Markdown, topic -> title). A reference such as (5.12) becomes a link."""
    parts, now, code = {}, None, False  # number -> [title, lines]
    for line in source.read_text(encoding="utf-8").splitlines():
        code ^= line.startswith("```")
        head = None if code else SECTION.match(line)
        if head:
            now = head.group(1)
            parts[now] = [re.sub(r" \([^)]*\)$", "", head.group(2)), []]
        elif now:
            parts[now][1].append(line)
    place, used = {}, set(setup["leave_out"])
    for name, topic in setup["topics"].items():
        for number in topic["sections"]:
            if number not in parts:
                sys.exit(f"{name}: section {number} isn't in {source.name}")
            title = parts[number][0]
            own = [n for n in parts if n.startswith(number + ".")]  # a chapter brings its sections
            for n in [number] + own:
                used.add(n)
                place[n] = (parts[n][0], name, len(topic["sections"]) + len(own) > 1 and not (n == number and own))
    # A chapter without text of its own, whose sections are in topics, is only a heading.
    left = [n for n in parts if n not in used and "".join(parts[n][1]).strip()]
    if left:
        sys.exit(f"{source.name} has sections that are in no topic: {', '.join(left)}")
    slug = setup["slug"]

    def link(number):
        title, name, part = place[number]
        return f"[{title}](/{slug}/help/{name}/{'#s' + number.replace('.', '-') if part else ''})"

    def refer(line):
        line = re.sub(r"(?<!such as \()(?<![\d.\w])(\d\.\d{1,2}[a-z]?)(?![\w]|\.\d)", lambda m: link(m[1]) if m[1] in place else m[0], line)
        line = re.sub(r"\bsection (\d[a-z]?)\b", lambda m: link(m[1]) if m[1] in place else m[0], line)
        return re.sub(r"(?<=\*, )(\d)(?=[,)])", lambda m: link(m[1]) if m[1] in place else m[0], line)

    def text(number):
        out, code = [], False
        for line in parts[number][1]:
            code ^= line.startswith("```")
            if not code:
                line = re.sub(r"^  (?=\|)", "", line)        # a table in a list stands on its own
                line = re.sub(r"^   (?=\S)", "    ", line)   # a second paragraph in a numbered step
                line = re.sub(r"^###", "##", line) if line.startswith("### ") else line
                line = "".join(p if p.startswith("`") else refer(p) for p in re.split(r"(`[^`]*`)", line))
            out.append(line)
        return "\n".join(out).strip()

    texts = {}
    for name, topic in setup["topics"].items():
        out = [f"# {topic['title']}"]
        for number in topic["sections"]:
            own = [n for n in parts if n.startswith(number + ".")]
            for n in [number] + own:
                if place[n][2]:
                    out.append(f"## {parts[n][0]} {{#s{n.replace('.', '-')}}}")
                out.append(text(n))
        texts[name] = "\n\n".join(p for p in out if p) + "\n"
    return texts


def index_groups(source):
    """The groups in the folder's index.md, the ones the help window in the app shows: ## Group, - [Title](topic.md)."""
    groups = {}
    for line in (source / "index.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            names = groups.setdefault(line[3:].strip(), [])
        elif topic := re.match(r"- \[[^\]]*\]\((.+?)\.md\)", line):
            if not groups:
                sys.exit(f"{source / 'index.md'}: a topic comes before the first ## group")
            names.append(topic[1])
    return groups


def build(setup):
    source = (SITE / setup["source"]).resolve()
    if source.suffix in (".html", ".swift"):
        return build_guide(setup, source)
    if "groups" not in setup and source.is_dir():
        setup["groups"] = index_groups(source)
    slug, pages, search = setup["slug"], {}, []
    order = [n for names in setup["groups"].values() for n in names]
    texts = cut_manual(setup, source) if source.is_file() else {
        f.stem: f.read_text(encoding="utf-8") for f in source.glob("*.md") if f.stem != "index"}
    have = set(texts)
    if have != set(order):
        sys.exit(f"help-tools/{slug}.json and {source} differ in: {', '.join(sorted(have ^ set(order)))}")
    topics = {n: t.splitlines()[0].removeprefix("# ").strip() for n, t in texts.items()}
    for i, name in enumerate(order):
        md = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists", "toc", "attr_list"])
        body = md.convert(prepare(texts[name]))
        words = plain(body)
        for target in re.findall(r'href="([^"/:#]+)\.md"', body):
            if target not in topics:
                sys.exit(f"{name}.md links to {target}.md, which isn't there")
        body = re.sub(r'href="([^"/:#]+)\.md"', rf'href="/{slug}/help/\1/"', body)
        body = body.replace("<table>", '<div class="table"><table>').replace("</table>", "</table>\n</div>")
        for clip in (c for c in setup["clips"] if c["topic"] == name):
            body = add_clip(body, slug, clip)
        heads = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body)
        if len(heads) > 3:
            links = "".join(f'<li><a href="#{i_}">{t}</a></li>' for i_, t in heads)
            body = body.replace("</h1>", f'</h1>\n<div class="onpage"><p>On this page</p><ul>{links}</ul></div>', 1)
        first = re.search(r"<p>(.*?)</p>", md.convert(prepare(texts[name])), re.S)
        about = plain(first.group(1)) if first else topics[name]
        if len(about) > 155:
            about = about[:155].rsplit(" ", 1)[0] + "…"
        onward = (f'<a href="/{slug}/help/{order[i-1]}/">← {html.escape(topics[order[i-1]])}</a>' if i else "<span></span>")
        if i + 1 < len(order):
            onward += f'<a href="/{slug}/help/{order[i+1]}/">{html.escape(topics[order[i+1]])} →</a>'
        body += f'\n<nav class="onward" aria-label="Previous and next topic">{onward}</nav>'
        path = f"{slug}/help/{name}/"
        pages[path + "index.html"] = page(setup, f"{topics[name]} — {setup['title']}", about, path, topics, body, name)
        search.append({"u": f"/{path}", "t": topics[name], "x": words})
    cards = "".join(
        f'<h2>{html.escape(group)}</h2>\n<ul>' + "".join(f'<li><a href="/{slug}/help/{n}/">{html.escape(topics[n])}</a></li>' for n in names) + "</ul>\n"
        for group, names in setup["groups"].items())
    start = f"<h1>{setup['title']}</h1>\n<p>{setup['intro']}</p>\n{cards}"
    pages[f"{slug}/help/index.html"] = page(setup, setup["title"], f"Help for {setup['app']}: {len(order)} topics, with clips and search.",
                                            f"{slug}/help/", topics, start)
    pages[f"{slug}/help/search.json"] = json.dumps(search, ensure_ascii=False)
    return pages


def main():
    names = [a for a in sys.argv[1:] if not a.startswith("-")]
    if len(names) != 1:
        sys.exit(__doc__)
    setup = json.loads((SITE / "help-tools" / f"{names[0]}.json").read_text(encoding="utf-8"))
    pages = build(setup)
    there = {str(p.relative_to(SITE)) for p in (SITE / setup["slug"] / "help").rglob("*") if p.is_file()}
    old = sorted(p for p in there | set(pages)
                 if p not in pages or p not in there or (SITE / p).read_text(encoding="utf-8") != pages[p])
    if "--check" in sys.argv:
        sys.exit("Not up to date: " + ", ".join(old) if old else 0)
    for path, text in pages.items():
        (SITE / path).parent.mkdir(parents=True, exist_ok=True)
        (SITE / path).write_text(text, encoding="utf-8")
    for path in there - set(pages):
        print("no longer made, remove it yourself:", path)
    print(f"{len(pages)} files, {len(old)} changed")


if __name__ == "__main__":
    main()
