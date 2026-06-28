#!/usr/bin/env python3

import ast
import subprocess
from pathlib import Path


##############################################################################
# Read file from HEAD
##############################################################################

def git_file(path):

    try:

        r = subprocess.run(
            [
                "git",
                "show",
                f"HEAD:{path}",
            ],
            text=True,
            capture_output=True,
            check=False,
        )

        if r.returncode != 0:
            return None

        return r.stdout

    except Exception:

        return None


##############################################################################
# AST
##############################################################################

class Scanner(ast.NodeVisitor):

    def __init__(self):

        self.imports = set()
        self.functions = {}

    def visit_Import(self, node):

        for n in node.names:
            self.imports.add(n.name)

    def visit_ImportFrom(self, node):

        module = node.module or ""

        for n in node.names:
            self.imports.add(
                f"{module}.{n.name}"
            )

    def visit_FunctionDef(self, node):

        args = tuple(a.arg for a in node.args.args)

        self.functions[node.name] = args

        self.generic_visit(node)


def analyse_source(text):

    tree = ast.parse(text)

    s = Scanner()

    s.visit(tree)

    return s


##############################################################################
# Compare
##############################################################################

def compare(path):

    path = Path(path)

    current = path.read_text(
        encoding="utf-8",
        errors="ignore",
    )

    previous = git_file(path)

    if previous is None:

        return {
            "new_file": True,
            "imports_added": [],
            "imports_removed": [],
            "functions_added": [],
            "functions_removed": [],
            "signature_changed": [],
        }

    old = analyse_source(previous)

    new = analyse_source(current)

    imports_added = sorted(
        new.imports - old.imports
    )

    imports_removed = sorted(
        old.imports - new.imports
    )

    funcs_added = sorted(
        set(new.functions) - set(old.functions)
    )

    funcs_removed = sorted(
        set(old.functions) - set(new.functions)
    )

    sig_changed = []

    for f in old.functions:

        if f in new.functions:

            if old.functions[f] != new.functions[f]:

                sig_changed.append(f)

    return {

        "new_file": False,

        "imports_added": imports_added,

        "imports_removed": imports_removed,

        "functions_added": funcs_added,

        "functions_removed": funcs_removed,

        "signature_changed": sorted(sig_changed),

    }


##############################################################################
# Markdown
##############################################################################

def markdown(path):

    c = compare(path)

    out = []

    out.append(f"# {path}")
    out.append("")

    if c["new_file"]:

        out.append("New file.")
        return "\n".join(out)

    if c["imports_added"]:

        out.append("Imports added")

        for x in c["imports_added"]:
            out.append(f"- {x}")

        out.append("")

    if c["imports_removed"]:

        out.append("Imports removed")

        for x in c["imports_removed"]:
            out.append(f"- {x}")

        out.append("")

    if c["functions_added"]:

        out.append("Functions added")

        for x in c["functions_added"]:
            out.append(f"- {x}")

        out.append("")

    if c["functions_removed"]:

        out.append("Functions removed")

        for x in c["functions_removed"]:
            out.append(f"- {x}")

        out.append("")

    if c["signature_changed"]:

        out.append("Function signatures changed")

        for x in c["signature_changed"]:
            out.append(f"- {x}")

    return "\n".join(out)


##############################################################################

if __name__ == "__main__":

    import sys

    print(markdown(sys.argv[1]))

