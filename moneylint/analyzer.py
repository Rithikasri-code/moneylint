import ast
from typing import List

from moneylint.detector import MoneyLintVisitor


def _attach_parents(tree):
    for node in ast.walk(tree):
        for child in ast.iter_child_nodes(node):
            child._parent = node


def analyze_source(source: str, filename: str = "<string>") -> List[dict]:
    try:
        tree = ast.parse(source, filename=filename)
    except SyntaxError as exc:
        return [{"rule": "SYNTAX", "line": exc.lineno or 0, "col": exc.offset or 0, "message": str(exc), "severity": "error"}]
    _attach_parents(tree)
    visitor = MoneyLintVisitor()
    visitor.visit(tree)
    return visitor.violations


def analyze_file(path: str) -> List[dict]:
    with open(path, "r", encoding="utf-8") as fh:
        source = fh.read()
    return analyze_source(source, filename=path)
