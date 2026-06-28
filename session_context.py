#!/usr/bin/env python3

"""
session_context.py

Loads previous project context so every new session starts from where
the previous session finished instead of rebuilding everything.

"""

from pathlib import Path

from config import (
    PROJECT_CONTEXT,
    PROJECT_STATE,
    SESSION,
)

##############################################################################


def read(path: Path):

    if not path.exists():
        return ""

    try:

        return path.read_text(
            encoding="utf-8",
            errors="ignore",
        )

    except Exception:

        return ""


##############################################################################


def previous_context():

    return read(PROJECT_CONTEXT)


def previous_state():

    return read(PROJECT_STATE)


def previous_session():

    return read(SESSION)


##############################################################################


def build():

    out = []

    ##########################################################################
    # Previous project summary
    ##########################################################################

    ctx = previous_context()

    if ctx:

        out.append(
            "============================================================"
        )
        out.append(
            "PREVIOUS PROJECT CONTEXT"
        )
        out.append(
            "============================================================"
        )
        out.append("")
        out.append(ctx)
        out.append("")

    ##########################################################################
    # Previous state
    ##########################################################################

    state = previous_state()

    if state:

        out.append(
            "============================================================"
        )
        out.append(
            "PREVIOUS PROJECT STATE"
        )
        out.append(
            "============================================================"
        )
        out.append("")
        out.append(state)
        out.append("")

    ##########################################################################
    # Previous session
    ##########################################################################

    session = previous_session()

    if session:

        out.append(
            "============================================================"
        )
        out.append(
            "PREVIOUS SESSION"
        )
        out.append(
            "============================================================"
        )
        out.append("")
        out.append(session)
        out.append("")

    return "\n".join(out)


##############################################################################

if __name__ == "__main__":

    print(build())

