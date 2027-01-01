# The standard for an app on hansbakkerapps.nl

Every app has the same pages, the same menu and the same help style. Only the words,
pictures and clips differ. `python3 help-tools/check_site.py` says what doesn't follow this.

## The pages

| Address | What it is |
|---|---|
| `/<app>/` | Marketing: why you'd want the app. Not a manual |
| `/<app>/help/` | How everything works, made from the app's own help. Never edit these pages |
| `/<app>/support/` | Common questions, and how to reach us |
| `/<app>/privacy/` | The privacy policy. The App Store links to it |

The app also has a card on the home page. An address that was ever published keeps working:
when a page moves, a redirect stays in its place.

## The marketing page

1. Icon, a headline that says what you get (not the app's name), one sentence, the App Store button,
   and the price in a small line.
2. Three pictures of the app, side by side, with made-up data. Never somebody's real data.
3. Four to six short parts, each about one thing you can do, each with a link to its help.
   Two or three of them have a clip.
4. `id="get"`: the price, what you need, the App Store button.

About 500 words. Nothing the app in the App Store can't do yet, and no version numbers.
An app that isn't out yet says "Coming soon" where the button would be.

## The help

The app's own help is the only source. `help-tools/<app>.json` says where it is, and
`build_help.py <app>` makes the pages. It reads four kinds:

| Help in the app | On the web | Example |
|---|---|---|
| A folder with a Markdown file per topic | A page per topic, with search | Colander |
| One Markdown manual with numbered sections | Cut into topics, with search | MiceFrailty |
| One HTML guide | One page | Shelfellows |
| A help screen in Swift, `part("Title", "symbol", [...])` | One page | Days per Country |

For a new app with much to explain, take the folder of topics. Wrong text? Change it in the app and build again.

## The clips

Every app gets ample clips: one for each thing that is easier to see than to read. Always called "clips".

- There is no page with only clips. Each clip is in the help, right after the text it shows
  (`clips` in `<app>.json`). The best two or three are on the marketing page too.
- A clip is stored once: `/assets/<app>/clips/<name>.mp4`, with `<name>.jpg` as the still picture.
- 1920 × 1080, or 1080 × 1920 for an iPhone (`"upright": true`). No sound, captions in the clip, 15 to 30 seconds,
  a caption under it, and it only plays when you press play.
- They are made by `Scripts/clips/render.swift` in the app's project, from pictures of made-up data.
  A new app starts with a copy of Colander's (Mac) or Shelfellows' (iPhone).

## The look

`/assets/site.css` has the font, the colours (light and dark) and every block. No styles in a page, no fonts from elsewhere.

## LinguaMorpha

Six courses and a site in three languages, so it is made by its own system, in the project LinguaMorpha under `web/`.
It follows this standard in its own way:

- The same look: `web/docs/assets/css/extra.css` has the colours of `site.css`. Change both.
- The same menu: `web/overrides/partials/header.html`, in English, Dutch and Spanish.
- Each course (Latin, Spanish, French, Italian, Portuguese, Dutch) has the same set of pages, in every site language.
  The Spanish course isn't on the Spanish site: it is for people who don't speak Spanish.
- Help is at `/linguamorpha/user-guide/`, privacy at `/linguamorpha/privacy-policy/`.
- A new course also goes into the list in `web/docs/assets/js/nav-expand.js`.
- Before publishing: `mkdocs build --strict`, `check_web_links.py` and `check_web_translations.py`.

## A new app

    python3 help-tools/new_app.py <address> "<Name>" --help-source ../<Project>/Help --icon <picture> [--app-store <id>]

This makes all pages, the menu, the help settings and the card on the home page. Everything that still has to be
written says TODO, and the check fails until none is left. Then:

1. Write the marketing page, support and privacy from what the app really does: its code, its store texts.
2. Put the topics in groups in `help-tools/<app>.json`, and run `build_help.py <app>`.
3. Make the pictures and the clips, and give each clip its place.
4. Run `check_site.py`. Look at the pages with `safari_look.swift` at 1200, 1000 and 375.
5. Add the pages to `site` in `release-tools/apps/<app>.json`.
6. Publish only when Hans says so.

Something new that works well for one app becomes part of this standard, and then every app gets it.
