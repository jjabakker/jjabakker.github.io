#!/usr/bin/env python3
"""Puts the website online: checks it, shows what changes, asks, and publishes.

    python3 help-tools/publish.py             everything that is waiting
    python3 help-tools/publish.py colander    only the pages of this app; the rest keeps waiting

It publishes what is committed here, by a push to the branch main on GitHub. Without the answer yes it changes
nothing, so it also tells you what is waiting. The scripts in help-tools always go along; they are not pages.
LinguaMorpha publishes its own site: see its web/WORKFLOW.md.
"""
import os
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
from build_help import SITE
from check_site import check_app

ONLINE = "origin/main"
APPS = sorted(f.stem for f in (SITE / "help-tools").glob("*.json"))
WORDS = {"A": "new", "D": "gone"}


def git(*command, **more):
    done = subprocess.run(["git", *command], cwd=SITE, capture_output=True, text=True, **more)
    if done.returncode:
        sys.exit(f"git {command[0]} went wrong, and nothing more was done:\n{done.stderr.strip()}")
    return done.stdout


def belongs(path, app):
    return path.startswith((f"{app}/", f"assets/{app}/")) or path == f"assets/icons/{app}.png"


def commit_with(changes, message):
    """A commit on top of what is online, with only these files as they are here. Leaves the folder alone."""
    with tempfile.TemporaryDirectory() as folder:
        own = {**os.environ, "GIT_INDEX_FILE": os.path.join(folder, "index")}
        git("read-tree", ONLINE, env=own)
        for what, path in changes:
            if what == "gone":
                git("update-index", "--force-remove", "--", path, env=own)
            else:
                mode, _, blob = git("ls-tree", "HEAD", "--", path).split("\t")[0].split()
                git("update-index", "--add", "--cacheinfo", f"{mode},{blob},{path}", env=own)
        tree = git("write-tree", env=own).strip()
    return git("commit-tree", tree, "-p", ONLINE, "-m", message).strip()


def main():
    asked = sys.argv[1:]
    if len(asked) > 1 or set(asked) - set(APPS):
        sys.exit(f"Name one app: {', '.join(APPS)}. Without a name everything is published.")
    app = asked[0] if asked else None
    if git("status", "--porcelain").strip():
        sys.exit("Some changes aren't committed. Commit them first, or put them aside.")
    git("fetch", "--quiet", "origin", "main")
    if subprocess.run(["git", "merge-base", "--is-ancestor", ONLINE, "HEAD"], cwd=SITE).returncode:
        sys.exit(f"The site online has changes that you don't have here. First run: git merge {ONLINE}")

    changes = []
    for line in git("-c", "core.quotepath=off", "diff", "--name-status", "--no-renames", ONLINE, "HEAD").splitlines():
        what, path = line.split("\t", 1)
        changes.append((WORDS.get(what, "changed"), path))
    tools = [c for c in changes if c[1].startswith("help-tools/")]
    pages = [c for c in changes if c not in tools and (not app or belongs(c[1], app))]
    shared = [c for c in changes if c not in tools and not any(belongs(c[1], a) for a in APPS)]
    if not pages and (app or not tools):
        sys.exit(f"{app or 'The website'}: nothing is waiting.")

    wrong = [f"{a}: {line}" for a in ([app] if app else APPS) for line in check_app(a)[0]]
    if wrong:
        sys.exit("Correct this first:\n    " + "\n    ".join(wrong))

    print("This changes online:" if pages else "No page changes online, only the scripts in help-tools.")
    for what, path in pages:
        print(f"    {what:8} /{path.removesuffix('index.html')}")
    print(f"To see the words that change: git diff {ONLINE} HEAD" + (f" -- {app}" if app else ""))
    if app and shared:
        print("Note: these files are for all apps, and keep waiting: " + ", ".join(path for _, path in shared) +
              f".\nIf the pages of {app} need them, publish everything.")
    try:
        answer = input(f"Put {'only ' + app if app else 'all of this'} online? Type yes: ")
    except EOFError:
        answer = ""
    if answer.strip().lower() != "yes":
        sys.exit("\nNothing was published.")

    if app:
        commit = commit_with(pages + tools, f"Publish {app}")
        git("push", "--quiet", "origin", f"{commit}:refs/heads/main")
        git("fetch", "--quiet", "origin", "main")
        git("merge", "--quiet", "--no-edit", ONLINE)   # so that the next time starts from here
    else:
        git("push", "--quiet", "origin", "HEAD:refs/heads/main")
    print(f"\nPublished. In a few minutes it is at https://hansbakkerapps.nl/{app + '/' if app else ''}")


if __name__ == "__main__":
    main()
