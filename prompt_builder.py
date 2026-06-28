#!/usr/bin/env python3

from datetime import datetime

from git_context import summary
from repo_scanner import repository_snapshot
from session_context import build as previous_session


##############################################################################


def section(title):

    return f"""
============================================================
{title}
============================================================
"""


##############################################################################


def build_prompt():

    git = summary()

    repo = repository_snapshot()

    prompt = []

    ##########################################################################
    # Header
    ##########################################################################

    prompt.append("# SOFTWARE PROJECT CONTEXT")
    prompt.append("")
    prompt.append(f"Generated: {datetime.now()}")
    prompt.append("")

    ##########################################################################
    # Previous Session
    ##########################################################################

    previous = previous_session()

    if previous.strip():

        prompt.append(section("PREVIOUS PROJECT"))
        prompt.append(previous)
        prompt.append("")

    ##########################################################################
    # Current Repository
    ##########################################################################

    prompt.append(section("CURRENT GIT BRANCH"))
    prompt.append(git["branch"])
    prompt.append("")

    prompt.append(section("FILES CHANGED"))
    prompt.append(git["short_status"])
    prompt.append("")

    prompt.append(section("RECENT COMMITS"))
    prompt.append(git["log"])
    prompt.append("")

    prompt.append(section("CHANGE SUMMARY"))
    prompt.append(git["diff"])
    prompt.append("")

    ##########################################################################
    # Important Files
    ##########################################################################

    prompt.append(section("IMPORTANT PROJECT FILES"))

    for filename, text in repo["important"].items():

        prompt.append(f"FILE: {filename}")
        prompt.append("-" * 60)
        prompt.append(text)
        prompt.append("")

    ##########################################################################
    # Changed Files
    ##########################################################################

    prompt.append(section("CHANGED SOURCE FILES"))

    for filename, text in repo["changed"].items():

        prompt.append(f"FILE: {filename}")
        prompt.append("-" * 60)
        prompt.append(text)
        prompt.append("")

    ##########################################################################
    # Instructions
    ##########################################################################

    prompt.append(section("YOUR TASK"))

    prompt.append(
"""
You are continuing development of this software project.

The previous project summary describes the project as it existed at the
end of the last coding session.

The Git information and repository analysis describe everything that
has changed since then.

Your job is NOT to redesign the software.

Your job is to understand:

• what this project is

• what changed since the previous session

• the current architecture

• important design decisions

• unfinished work

• bugs

• the next development task

Produce a concise PROJECT_CONTEXT that another coding model can use to
continue development immediately.

Do not include unnecessary prose.

Do not rewrite README files.

Do not restate unchanged code.

Focus on what another developer needs to know to continue coding.
"""
)

    return "\n".join(prompt)


##############################################################################

if __name__ == "__main__":

    print(build_prompt())

