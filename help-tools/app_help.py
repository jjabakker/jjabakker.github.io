#!/usr/bin/env python3
"""Copies the help window that all apps share, app-help/*.swift, to each app that has it.

    python3 help-tools/app_help.py           copy
    python3 help-tools/app_help.py --check   fail if an app's copy differs

A new app: add its folder to APPS, run this, and follow "The help in the app" in STANDARD.md.
"""
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
SHARED = SITE / "help-tools" / "app-help"
# The folder for the copy, seen from HansBakkerApps.
APPS = {"colander": "Colander/Colander/AppHelp", "countrydays": "CountryDays/App/AppHelp",
        "micefrailty": "MiceFrailty/Sources/Shared/AppHelp",
        "shelfellows": "Shelfellows/App/AppHelp"}


def different():
    """What differs, as (app, file name); nothing for an app that is not on this Mac."""
    for app, folder in APPS.items():
        place = SITE.parent / folder
        if place.parent.is_dir():
            files = {f.name: f.read_bytes() for f in SHARED.glob("*.swift")}
            there = {f.name: f.read_bytes() for f in place.glob("*.swift")}
            yield from ((app, name) for name in sorted(files.keys() | there.keys()) if files.get(name) != there.get(name))


def main():
    found = list(different())
    if "--check" in sys.argv:
        sys.exit("Differs from help-tools/app-help: " + ", ".join(f"{a} {n}" for a, n in found) if found else 0)
    for app, name in found:
        place = SITE.parent / APPS[app] / name
        if not (SHARED / name).is_file():
            print(f"not shared, remove it yourself: {place}")
            continue
        place.parent.mkdir(exist_ok=True)
        place.write_bytes((SHARED / name).read_bytes())
        print(f"copied: {place}")


if __name__ == "__main__":
    main()
