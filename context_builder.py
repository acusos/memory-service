#!/usr/bin/env python3
"""
context_builder.py

Builds a compact PROJECT_CONTEXT.md suitable for starting a new coding
session with llama.cpp.

Workflow

Git
 ↓
Repository Scan
 ↓
Prompt Builder
 ↓
llama.cpp
 ↓
.ai/PROJECT_CONTEXT.md

"""

from pathlib import Path
from datetime import datetime
import sys
import os

from config import (
    AI_DIR,
    PROJECT_CONTEXT,
    PROJECT_STATE,
    SESSION,
)

from git_context import summary
from repo_scanner import repository_snapshot
from prompt_builder import build_prompt
from llama_client import LlamaClient


##############################################################################


class ContextBuilder:

    def __init__(self):

        AI_DIR.mkdir(exist_ok=True)

        self.client = LlamaClient()

        self.git = None
        self.snapshot = None
        self.prompt = None
        self.summary = None


##############################################################################
# Information collection
##############################################################################

    def collect(self):

        print()

        print("Collecting git information...")

        self.git = summary()

        print("Collecting repository snapshot...")

        self.snapshot = repository_snapshot()

        print("Building prompt...")

        self.prompt = build_prompt()

        print()

        print(f"Prompt size : {len(self.prompt):,} characters")


##############################################################################
# Save raw prompt
##############################################################################

    def save_prompt(self):

        outfile = AI_DIR / "PROMPT_SENT_TO_LLM.md"

        outfile.write_text(
            self.prompt,
            encoding="utf-8",
        )

        print()

        print("Saved")

        print(outfile)


##############################################################################
# Ask llama.cpp
##############################################################################

    def ask_model(self):

        print()

        print("Contacting llama.cpp...")

        self.summary = self.client.chat(
            self.prompt
        )

        print("Summary received.")

        print()

        print(
            f"Summary size : {len(self.summary):,} characters"
        )


##############################################################################
# Save summary
##############################################################################

    def save_summary(self):

        PROJECT_CONTEXT.write_text(
            self.summary,
            encoding="utf-8",
        )

        print()

        print("Saved")

        print(PROJECT_CONTEXT)


##############################################################################
# Save project state
##############################################################################

    def save_state(self):

        text = []

        text.append("# Project State")
        text.append("")
        text.append(
            f"Generated: {datetime.now()}"
        )
        text.append("")

        text.append(
            f"Branch: {self.git['branch']}"
        )

        text.append("")

        text.append("Changed files")

        for f in self.git["changed"]:

            text.append(
                f"  - {f}"
            )

        PROJECT_STATE.write_text(
            "\n".join(text),
            encoding="utf-8",
        )

        print()

        print("Saved")

        print(PROJECT_STATE)


##############################################################################
# Save session information
##############################################################################

    def save_session(self):

        text = []

        text.append("# Session")
        text.append("")
        text.append(f"Generated: {datetime.now()}")
        text.append("")
        text.append("## Branch")
        text.append(self.git["branch"])
        text.append("")
        text.append("## Recent commits")
        text.append("")
        text.append(self.git["log"])
        text.append("")
        text.append("## Files changed")
        text.append("")

        for f in self.git["changed"]:
            text.append(f"- {f}")

        text.append("")
        text.append("## Repository summary")
        text.append("")
        text.append(self.summary)

        SESSION.write_text(
            "\n".join(text),
            encoding="utf-8",
        )

        print()
        print("Saved")
        print(SESSION)


##############################################################################
# Run pipeline
##############################################################################

    def run(self):

        print("=" * 70)
        print(" Project Context Builder")
        print("=" * 70)

        self.collect()

        self.save_prompt()

        if not self.client.health():
            print()
            print("ERROR")
            print("Unable to contact llama.cpp")
            print()
            sys.exit(1)

        self.ask_model()

        self.save_summary()

        self.save_state()

        self.save_session()

        print()
        print("=" * 70)
        print("Context build complete.")
        print("=" * 70)

        print()
        print("Paste this into a new Open WebUI chat:")
        print()
        print(PROJECT_CONTEXT)


##############################################################################
# Main
##############################################################################

def main():

    try:

        builder = ContextBuilder()

        builder.run()

    except KeyboardInterrupt:

        print()
        print("Cancelled.")
        sys.exit(130)

    except Exception as e:

        print()
        print("FATAL ERROR")
        print(e)
        sys.exit(1)


if __name__ == "__main__":
    main()

