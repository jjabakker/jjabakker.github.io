#!/usr/bin/env python3
"""Starts the pages of a new app, as STANDARD.md says. What you still have to write says TODO.

    python3 help-tools/new_app.py <address> "<Name>" --help-source ../<Project>/Help --icon <picture> [--app-store <id>]

--help-source: a folder of Markdown topics, a Markdown manual, an HTML guide or a help screen in Swift.
Without --app-store the app is "Coming soon".
"""
import argparse
import html
import json
import re
import subprocess
import sys

sys.dont_write_bytecode = True
from build_help import SITE, nav


def document(title, about, path, body, wide=False):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{about}">
<link rel="canonical" href="https://hansbakkerapps.nl/{path}">
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
{body}
<footer>© 2026 Hans Bakker · <a href="/">Hans Bakker Apps</a></footer>
</body>
</html>
"""


def main():
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("slug"), ask.add_argument("name")
    ask.add_argument("--help-source", required=True), ask.add_argument("--icon", required=True), ask.add_argument("--app-store")
    a = ask.parse_args()
    slug, app = a.slug, html.escape(a.name)
    if not re.fullmatch(r"[a-z0-9]+", slug):
        sys.exit("The address is lowercase letters and digits only.")
    config = SITE / "help-tools" / f"{slug}.json"
    if (SITE / slug).exists() or config.exists():
        sys.exit(f"{slug} is there already.")
    source = (SITE / a.help_source).resolve()
    if not source.exists():
        sys.exit(f"{source} isn't there. A path starts from {SITE}.")

    setup = {"app": a.name, "slug": slug, "source": a.help_source, "title": f"{a.name} Help",
             "description": f"How to use {a.name}. TODO: what the help is about.", "intro": "TODO: one or two sentences above the topics.",
             "get": f"/{slug}/#get"}
    if not a.app_store:
        setup["get_label"] = "Coming soon"
    if source.is_dir():
        index = source / "index.md"
        if not (index.is_file() and "\n## " in index.read_text(encoding="utf-8")):   # otherwise that has the groups
            setup["groups"] = {"TODO: put the topics in groups": sorted(f.stem for f in source.glob("*.md") if f.stem != "index")}
    elif source.suffix == ".md":
        setup |= {"leave_out": [], "groups": {}, "topics": {}}   # micefrailty.json shows how
    elif source.suffix == ".swift":
        setup["numbers"] = "TODO: the folder with the Swift files whose numbers the help names, or remove this line"
    setup["clips"] = []

    get = (f'<p><a class="button" href="https://apps.apple.com/app/id{a.app_store}">TODO: App Store for iPhone, iPad and Mac</a></p>'
           if a.app_store else "<p><b>Coming soon to the App Store, TODO: for iPhone, iPad and Mac</b></p>")
    shots = "\n".join(f'<img class="shot" src="/assets/{slug}/TODO_{n}.webp" width="660" height="1434" loading="lazy" alt="TODO: what you see">' for n in (1, 2, 3))
    front = f"""{nav(setup)}
<main class="wide pitch">
<div class="hero">
<img class="app-icon" src="/assets/icons/{slug}.png" alt="" width="88" height="88">
<h1>TODO: what you get, not the name</h1>
<p class="lead">TODO: one sentence that says what the app does for you.</p>
{get}
<p class="small">TODO: the price, in one line.</p>
</div>
<div class="shots three">
{shots}
</div>

<h2 id="clips">TODO: the best thing you can do with it</h2>
<p>TODO: two or three sentences, with a clip and a link to the help.</p>

<h2>TODO: another thing</h2>
<div class="tiles">
<div class="tile"><h3>TODO</h3><p>TODO</p></div>
<div class="tile"><h3>TODO</h3><p>TODO</p></div>
<div class="tile"><h3>TODO</h3><p>TODO</p></div>
</div>

<h2 id="get">Get {app}</h2>
<p>TODO: the price, and what you can try first.</p>
{get}
<p class="small">TODO: what you need: the devices and their systems.</p>
</main>"""
    support = f"""{nav(setup, page_current="support")}
<main>
<h1>{app} — Support</h1>
<p>TODO: what the app is, in one sentence. How everything works is in the <a href="/{slug}/help/">help</a>.</p>

<h2>Common questions</h2>

<h3>TODO: a question</h3>
<p>TODO</p>

<h2>Contact support</h2>
<p>Questions, problems or suggestions: <a href="mailto:{slug}@hansbakkerapps.nl?subject={app.replace(" ", "%20")}">{slug}@hansbakkerapps.nl</a>. TODO: make this address.</p>
<p>Please include your device and its system version, the app version, and what happened. A screenshot helps.</p>

<h2>Privacy</h2>
<p>See the <a href="/{slug}/privacy/">privacy policy</a>.</p>
</main>"""
    privacy = f"""{nav(setup, page_current="privacy")}
<main>
<h1>{app} — Privacy Policy</h1>
<p class="updated">Last updated: TODO</p>
<p>TODO: what the app stores, where, and what it sends. Check it in the code; don't copy it from another app.</p>
</main>"""
    home = SITE / "index.html"
    text, end = home.read_text(encoding="utf-8"), "  </section>\n</div>\n</main>"
    if text.count(end) != 1:
        sys.exit("The end of the cards on the home page isn't where it was.")
    store = f'<a href="https://apps.apple.com/app/id{a.app_store}">App Store</a> · ' if a.app_store else ""
    card = f"""  </section>

  <section class="app-card">
    <img class="app-icon" src="/assets/icons/{slug}.png" alt="" width="88" height="88">
    <div>
      <h2>{app}</h2>
      <p class="platforms">TODO: iPhone · iPad · Mac{"" if a.app_store else " · Coming soon"}</p>
      <p>TODO: what it does, in one or two sentences.</p>
      <p class="links">{store}<a href="/{slug}/">Website</a> · <a href="/{slug}/help/">Help</a> · <a href="/{slug}/support/">Support</a> · <a href="/{slug}/privacy/">Privacy</a></p>
    </div>
"""
    icon = SITE / "assets" / "icons" / f"{slug}.png"
    subprocess.run(["sips", "-s", "format", "png", "-Z", "256", a.icon, "--out", str(icon)], check=True, capture_output=True)
    config.write_text(json.dumps(setup, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for place, title, body in (("", f"{app} — TODO", front), ("support/", f"{app} — Support", support), ("privacy/", f"{app} — Privacy Policy", privacy)):
        folder = SITE / slug / place
        folder.mkdir(parents=True)
        (folder / "index.html").write_text(document(title, "TODO: one sentence for search engines", f"{slug}/{place}", body), encoding="utf-8")
    (SITE / "assets" / slug / "clips").mkdir(parents=True, exist_ok=True)
    home.write_text(text.replace(end, card + end), encoding="utf-8")
    print(f"Started {slug}. Next: the steps under “A new app” in help-tools/STANDARD.md; check_site.py {slug} says what is left.")


if __name__ == "__main__":
    main()
