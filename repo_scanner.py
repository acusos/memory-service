#!/usr/bin/env python3

from pathlib import Path

from config import (
    PROJECT_ROOT,
    IGNORE_DIRS,
    IGNORE_EXTENSIONS,
    SOURCE_EXTENSIONS,
    IMPORTANT_FILES,
)

from git_context import changed_files
from source_analyser import analyse, markdown


##############################################################################


def ignored(path: Path):

    for part in path.parts:
        if part in IGNORE_DIRS:
            return True

    if path.suffix.lower() in IGNORE_EXTENSIONS:
        return True

    return False


##############################################################################


def important_files():

    files = []

    for name in IMPORTANT_FILES:

        f = PROJECT_ROOT / name

        if f.exists():
            files.append(f)

    return files


##############################################################################


def changed_source_files():

    files = []

    for f in changed_files():

        p = PROJECT_ROOT / f

        if not p.exists():
            continue

        if ignored(p):
            continue

        if p.suffix.lower() not in SOURCE_EXTENSIONS:
            continue

        files.append(p)

    return sorted(files)


##############################################################################


def read_file(path: Path):

    try:

        return path.read_text(
            encoding="utf-8",
            errors="ignore",
        )

    except Exception:

        return ""


##############################################################################


def repository_snapshot():

    snapshot = {}

    #
    # README / compose / requirements
    #

    snapshot["important"] = {

        str(f): read_file(f)

        for f in important_files()

    }

    #
    # Changed files
    #

    snapshot["changed"] = {}

    for f in changed_source_files():

        #
        # Python
        #

        if f.suffix == ".py":

            try:

                summary = analyse(f)

                snapshot["changed"][str(f)] = markdown(summary)

            except Exception as e:

                snapshot["changed"][str(f)] = f"Unable to analyse: {e}"

        #
        # Everything else
        #

        else:

            snapshot["changed"][str(f)] = read_file(f)

    return snapshot


##############################################################################

if __name__ == "__main__":

    s = repository_snapshot()

    print()

    print("Important")

    for k in s["important"]:

        print(" ", k)

    print()

    print("Changed")

    for k in s["changed"]:

        print(" ", k)

