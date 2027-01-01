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

The app also has a card on the home page. The whole card is one link, to the app's page; the menu there leads to
help, support and privacy. The card has the name and what the app does; the devices are on the
app's page. An address that was ever published keeps working:
when a page moves, a redirect stays in its place.

## The marketing page

1. Icon, a headline that says what you get (not the app's name), one sentence, the App Store badge,
   and the price in a small line.
2. The introduction clip: see "The clips".
3. Three pictures of the app, side by side, with made-up data. Never somebody's real data.
4. Four to six short parts, each about one thing you can do, each with a link to its help.
   Two or three of them have a clip.
5. `id="get"`: the price, what you need, the App Store badge.

About 500 words. Nothing the app in the App Store can't do yet, and no version numbers.
Write as if the app is in the App Store, on every device it is made for. So never "coming soon" or "in the next version",
also when it isn't out yet.

The badge is Apple's own picture, black, from `/assets/badges/`. Apple doesn't allow a drawn or changed one. With two,
the App Store comes before the Mac App Store. The badge doesn't name the devices, so the small line below it does.
LinguaMorpha has them in its three languages. Every page with a badge has Apple's trademark line in its footer.
Source and rules: https://developer.apple.com/app-store/marketing/guidelines/

## The help

How to change, test and publish it, step by step: [HELP.md](HELP.md).

The app's own help is the only source. `help-tools/<app>.json` says where it is, and
`build_help.py <app>` makes the pages. Each topic is a page, with search over all of them.

A new app always gets the folder of topics, with the shared help window (next part). Wrong text? Change it in the app and build again.

## The help in the app

One help window for all apps, on Mac, iPhone and iPad: topics in groups at the left, a search above them that shows
where the words are, the topic at the right. On iPhone the list comes first. It is called "<App> Help" everywhere,
never "User Guide" or "Manual".

- The code is in `help-tools/app-help/`. `python3 help-tools/app_help.py` copies it to the apps in its list `APPS`;
  never change the copy in an app. `check_site.py` says when a copy differs.
- The text is the folder `Help` at the top of the app's project, in every app at that same place, and in git there. The pages
  under `/<app>/help/` are made from it. It has `index.md` with `## Group` and `- [Title](topic.md)`, and a Markdown file per
  topic that starts with `# Title`. Use headings: the search opens at them,
  and a link can too, `[Save As](saving.md#save-as)`. The website uses the same files and groups.
- In `project.yml` the folder is a source: `- path: Help` with `type: folder`.
- Mac: `Window("<App> Help", id: HelpWindow.id) { HelpWindow(title: "<App> Help") }`, opened from the Help menu, ⌘?.
  iPhone and iPad: `.helpSheet("<App> Help", isPresented:)`, from Help in the settings.
- There are two helps, and they must not look like the same one. The whole help is "<App> Help". A question mark on a
  screen gives the short help with that screen: titled "Help with This Page", with the screen's name above the list, and
  at the bottom "More in <App> Help", which opens the topic about that screen:
  `HelpNavigation.shared.open("topic")`, or `"topic#heading"`, then open the window or sheet. Shelfellows' `HelpView.swift` is the example.
- A welcome or first screen has Help too, which opens "Getting started": people have the most questions there.
- Test that every file is in the index and every link opens a topic: copy Shelfellows' `Tests/HelpTests.swift`.

| App | Help in the app |
|---|---|
| Shelfellows | The shared window, in the version after 1.1 |
| Colander | The shared window, in the version after 1.2.0. Mac only: the viewer for iPhone and iPad leads to the website |
| MiceFrailty | The shared window, in version 1.1.0 |
| Days per Country | The shared window |
| LinguaMorpha | Its own code, because of its three languages and six courses, with the same layout |

The web help follows the newest version that testers have, so it may be ahead of the App Store.

## The clips

Every app gets ample clips: one for each thing that is easier to see than to read. Always called "clips".

- There is no page with only clips. Each clip is in the help, right after the text it shows
  (`clips` in `<app>.json`). The best two or three are on the marketing page too.
- A clip is stored once: `/assets/<app>/clips/<name>.mp4`, with `<name>.jpg` as the still picture.
- 1920 × 1080, or 1080 × 1920 for an iPhone (`"upright": true`). No sound, captions in the clip, 15 to 30 seconds,
  a caption under it, and it only plays when you press play.
- They are made by `Scripts/clips/render.swift` in the app's project, from pictures of made-up data.
  A new app starts with a copy of Colander's (Mac) or Shelfellows' (iPhone).

Every app also has one **introduction clip**, `intro`, right under the title and the App Store badge. It impresses
and doesn't explain:

- 15 to 20 seconds, three or four of the app's best moments, and the icon with the name at the end.
- Results, not buttons: no "tap here". Few words, so large that you can read them on a phone.
- It starts by itself without sound, and repeats. A button pauses it, and it stays still for people who have asked for
  less motion: `/assets/intro-clip.js`. The other clips only play when you press play.
- What it says must be true, and what it shows is the app, with made-up data.
- It is made by `Scripts/clips/intro.swift` in the app's project. A new app starts with a copy of MiceFrailty's.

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

Its help text is in `LinguaMorpha/App/Resources/Help`, not in a `Help` folder at the top of the project as in the other apps.
It differs because it is 21 long guides, a general one and one per course, each in English, Dutch and Spanish, and not a file per
topic; many scripts use that path. Leave it there, unless the guides are ever split into topics.

## A new app

    python3 help-tools/new_app.py <address> "<Name>" --help-source ../<Project>/Help --icon <picture> --app-store <id>

This makes all pages, the menu, the help settings and the card on the home page. Everything that still has to be
written says TODO, and the check fails until none is left. Then:

1. Give the app the shared help window and write its topics ("The help in the app").
2. Write the marketing page, support and privacy from what the app really does: its code, its store texts.
3. Put the topics in groups in the app's `Help/index.md`, and run `build_help.py <app>`.
4. Make the pictures and the clips, and give each clip its place.
5. Run `check_site.py`. Look at the pages with `safari_look.swift` at 1200, 1000 and 375.
6. Add the pages to `site` in `release-tools/apps/<app>.json`.
7. Publish with `publish.py`, only when Hans says so.

Something new that works well for one app becomes part of this standard, and then every app gets it.
