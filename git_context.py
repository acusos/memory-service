#!/usr/bin/env python3

import subprocess
from pathlib import Path

from config import PROJECT_ROOT, MAX_COMMITS, MAX_DIFF_LINES


def _run(cmd):
    """
    Execute a command and return stdout.
    Never throws.
    """

    try:

        result = subprocess.run(
            cmd,
            cwd=PROJECT_ROOT,
            text=True,
            capture_output=True,
            check=False,
        )

        if result.returncode != 0:
            return result.stderr.strip()

        return result.stdout.strip()

    except Exception as e:
        return str(e)


##############################################################################
# Git Information
##############################################################################

def branch():

    return _run(
        [
            "git",
            "branch",
            "--show-current",
        ]
    )


def status():
    """
    Compact repository summary.
    """

    return _run(
        [
            "git",
            "diff",
            "--stat",
        ]
    )


def short_status():
    """
    List of modified files only.
    Deleted files are ignored because they add no value to
    continuing development.
    """

    return _run(
        [
            "git",
            "diff",
            "--diff-filter=d",
            "--name-only",
        ]
    )


def log():

    return _run(
        [
            "git",
            "--no-pager",
            "log",
            "--oneline",
            f"-{MAX_COMMITS}",
        ]
    )


##############################################################################
# Diff
##############################################################################

def diff():
    """
    Never send the full git diff to the LLM.
    Just send a compact summary.
    """

    names = _run(
        [
            "git",
            "diff",
            "--diff-filter=d",
            "--name-only",
        ]
    )

    stat = _run(
        [
            "git",
            "diff",
            "--stat",
        ]
    )

    return f"""
FILES CHANGED

{names}

SUMMARY

{stat}
"""


##############################################################################
# File Lists
##############################################################################

def changed_files():
    """
    Changed files excluding deleted files.
    """

    output = _run(
        [
            "git",
            "diff",
            "--diff-filter=d",
            "--name-only",
            "HEAD",
        ]
    )

    if not output:
        return []

    return [
        Path(x.strip())
        for x in output.splitlines()
        if x.strip()
    ]


def tracked_files():

    output = _run(
        [
            "git",
            "ls-files",
        ]
    )

    return [
        Path(x)
        for x in output.splitlines()
        if x.strip()
    ]


def untracked_files():

    output = _run(
        [
            "git",
            "ls-files",
            "--others",
            "--exclude-standard",
        ]
    )

    return [
        Path(x)
        for x in output.splitlines()
        if x.strip()
    ]


def deleted_files():

    output = _run(
        [
            "git",
            "diff",
            "--diff-filter=D",
            "--name-only",
            "HEAD",
        ]
    )

    return [
        Path(x)
        for x in output.splitlines()
        if x.strip()
    ]


##############################################################################
# Summary
##############################################################################

def summary():

    return {

        "branch": branch(),

        "status": status(),

        "short_status": short_status(),

        "log": log(),

        "diff": diff(),

        "changed": changed_files(),

        "tracked": tracked_files(),

        "untracked": untracked_files(),

        "deleted": deleted_files(),

    }


##############################################################################

if __name__ == "__main__":

    import json

    s = summary()

    print(

        json.dumps(

            {

                "branch": s["branch"],

                "changed": len(s["changed"]),

                "tracked": len(s["tracked"]),

                "untracked": len(s["untracked"]),

                "deleted": len(s["deleted"]),

            },

            indent=4,

        )

    )

