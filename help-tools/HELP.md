# Working on the help of an app

What to do, step by step. Why it is so, and how it is built, is in [STANDARD.md](STANDARD.md).
Every command starts from the folder `Website`:

```bash
cd /Users/hans/HansBakkerApps/Website
```

## In short

1. You change the text in **one place**: the folder `Help` in the app's own project.
2. The **app** gets it with its next version.
3. The **website** gets it when you make its pages and publish them. That is when testers get the version, not when it is in the App Store.

| App | Help text | Short help behind the ? |
|---|---|---|
| Colander | `Colander/Help` | – |
| Shelfellows | `Shelfellows/Help` | `Shelfellows/App/Views/HelpView.swift` |
| MiceFrailty | `MiceFrailty/Help` | `MiceFrailty/Sources/Shared/Help/ScreenHelp.swift` |
| Days per Country | `CountryDays/Help` | – |
| LinguaMorpha | `LinguaMorpha/App/Resources/Help`: see [the end](#linguamorpha) | |

Never change these, they are made from the source: `Website/<app>/help/`, and the folder `AppHelp` in an app.

## Change a text

1. Open the topic in the app's `Help` folder and change it. Say only what the app really does.
2. Does the short help behind the ? say the same thing? Change that too.
3. [Test it](#test-the-help).
4. Commit it in the app's project, together with the change in the app that it describes.

When a screen changes, its help belongs to the same piece of work.

## Add a topic

1. Make a file in `Help`, such as `saving-your-work.md`. Small letters and hyphens: the name becomes the web address.
2. Begin with `# Saving your work`. Use `## headings`, because the search opens at them.
3. Put it in `Help/index.md`, in the right group, with exactly the same title: `- [Saving your work](saving-your-work.md)`.
4. Link to it where people need it: `[Saving your work](saving-your-work.md)`, or to a heading, `(saving-your-work.md#autosave)`.
5. Test it and commit it.

## Rename or remove a topic

- **Only another title:** change it in the topic and in `index.md`. The file name stays, so links and the web address keep working.
- **Another heading:** links to that heading change too. The test finds them in the topics.
- **Remove a topic, or change its file name:** the app itself can open it, from a button or the ?. Look for the name first:

```bash
grep -rn "saving-your-work" ../Colander --include='*.swift' --include='*.md'
```

  Later, `build_help.py` names the old web page. Remove that page yourself, and correct links to it on the marketing and support pages.

## Test the help

Each test checks that every topic is in the index and that every link works.

Colander:

```bash
cd ../Colander && xcodebuild test -project Colander.xcodeproj -scheme Colander -destination 'platform=macOS' -only-testing:ColanderTests/HelpTests
```

Shelfellows:

```bash
cd ../Shelfellows && xcodebuild test -project Shelfellows.xcodeproj -scheme ShelfellowsTests -destination 'platform=macOS' -only-testing:NoordeindeTests/HelpTests
```

MiceFrailty:

```bash
cd ../MiceFrailty && xcodebuild test -project MiceFrailty.xcodeproj -scheme MiceFrailty-macOS -destination 'platform=macOS' -only-testing:MiceFrailtyTests-macOS/HelpTests CODE_SIGN_IDENTITY=- CODE_SIGN_STYLE=Manual DEVELOPMENT_TEAM= CODE_SIGN_ENTITLEMENTS=
```

Days per Country:

```bash
cd ../CountryDays && xcodebuild test -project CountryDays.xcodeproj -scheme CountryDaysTests -destination 'platform=macOS'
```

Then open the app, go to its help, and read your topic there once.

## Put the web help online

The web help follows **the newest version that testers have** in TestFlight: they are its main readers now. So publish it together
with a test version. Where it matters to someone with the App Store version, say "from version 1.1.0".

1. Make the pages (`colander`, `countrydays`, `micefrailty` or `shelfellows`):

```bash
python3 help-tools/build_help.py colander
```

2. Look at them: start this, and open <http://localhost:8765/colander/help/>. Ctrl-C stops it.

```bash
python3 -m http.server 8765
```

3. Does the support page or the marketing page say something that has changed? Correct it, and commit everything in `Website`.
4. Publish everything that is waiting:

```bash
python3 help-tools/publish.py
```

Or only one app, and the rest keeps waiting:

```bash
python3 help-tools/publish.py colander
```

It checks the pages, shows what changes online, and asks. Only after **yes** it puts them online.
Is something wrong? Then it says what, and publishes nothing.

Shelfellows' web help is still the single page of version 1.1. For the topics, first move `help-tools/next/shelfellows.json` over
`help-tools/shelfellows.json`, and correct the links to the help on its other pages.

## What is online, and what is waiting?

Run `publish.py` and don't answer yes: it shows what is waiting, and changes nothing.
If it says "the help isn't up to date", the `Help` of that app is newer than its web pages: make the pages.

## Change the help window itself

The window (the list, the search, how the text looks) is the same code in every app.

1. Change it in `help-tools/app-help/`, never in an app.
2. Copy it to all apps:

```bash
python3 help-tools/app_help.py
```

3. Test the help of all four apps, and look at it on a Mac and on an iPhone.
4. Commit in `Website` and in each app. Each app gets it with its own next version.

## Add a clip

Put the clip (`.mp4`) and its still picture (`.jpg`) in `assets/<app>/clips`. In `help-tools/<app>.json` say in which topic it goes, and after which words.
Clips are only on the website, not in the app.

## A new app

Follow "A new app" in STANDARD.md, or tell Claude "do it as before". Then add the app to the table at the top, and its test.

## LinguaMorpha

It has 21 long guides, `UserGuide_<course>_<en|nl|es>.md`, instead of topics, and its own window.

1. Change the guide in **English, Dutch and Spanish**.
2. Make its web pages:

```bash
cd ../LinguaMorpha && python3 Scripts/generate_web_guide.py
```

3. The checks and the way to publish are in `LinguaMorpha/web/WORKFLOW.md`.
