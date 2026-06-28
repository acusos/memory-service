#!/usr/bin/env python3

import ast
from pathlib import Path


class SourceAnalyser(ast.NodeVisitor):

    def __init__(self):

        self.classes = []
        self.functions = []
        self.imports = []
        self.docstring = ""

    def visit_Import(self, node):

        for n in node.names:
            self.imports.append(n.name)

    def visit_ImportFrom(self, node):

        module = node.module or ""

        for n in node.names:
            self.imports.append(f"{module}.{n.name}")

    def visit_ClassDef(self, node):

        self.classes.append(node.name)

        self.generic_visit(node)

    def visit_FunctionDef(self, node):

        args = []

        for a in node.args.args:
            args.append(a.arg)

        self.functions.append(
            {
                "name": node.name,
                "args": args,
                "line": node.lineno,
            }
        )

        self.generic_visit(node)


def analyse(path):

    path = Path(path)

    text = path.read_text(
        encoding="utf-8",
        errors="ignore",
    )

    tree = ast.parse(text)

    analyser = SourceAnalyser()

    analyser.docstring = ast.get_docstring(tree) or ""

    analyser.visit(tree)

    return {

        "file": str(path),

        "docstring": analyser.docstring,

        "imports": sorted(set(analyser.imports)),

        "classes": analyser.classes,

        "functions": analyser.functions,

    }


def markdown(summary):

    out = []

    out.append(f"# {summary['file']}")
    out.append("")

    if summary["docstring"]:

        out.append("Description")
        out.append("-----------")
        out.append(summary["docstring"])
        out.append("")

    if summary["imports"]:

        out.append("Imports")
        out.append("-------")

        for i in summary["imports"]:
            out.append(f"- {i}")

        out.append("")

    if summary["classes"]:

        out.append("Classes")
        out.append("-------")

        for c in summary["classes"]:
            out.append(f"- {c}")

        out.append("")

    out.append("Functions")
    out.append("---------")

    for f in summary["functions"]:

        args = ", ".join(f["args"])

        out.append(
            f"- {f['name']}({args})  [line {f['line']}]"
        )

    return "\n".join(out)


if __name__ == "__main__":

    import sys

    s = analyse(sys.argv[1])

    print(markdown(s))

