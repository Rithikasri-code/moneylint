import ast
from typing import List

from moneylint.rules import (
    RULE_FLOAT_ARITHMETIC,
    RULE_FLOAT_LITERAL,
    RULE_MISSING_QUANTIZE,
    RULE_UNSAFE_DIVISION,
    RULE_CURRENCY_MIXING,
    RULE_SEVERITIES,
)

MONETARY_KEYWORDS = {
    "price", "amount", "cost", "fee", "total", "balance",
    "charge", "rate", "tax", "revenue", "payment", "fund",
}

CURRENCY_KEYWORDS = {"usd", "eur", "gbp", "currency", "ccy"}


def _is_monetary(name: str) -> bool:
    lower = name.lower()
    return any(kw in lower for kw in MONETARY_KEYWORDS)


def _is_currency(name: str) -> bool:
    lower = name.lower()
    return any(kw in lower for kw in CURRENCY_KEYWORDS)


def _make_violation(rule: str, line: int, col: int, message: str) -> dict:
    return {
        "rule": rule,
        "line": line,
        "col": col,
        "message": message,
        "severity": RULE_SEVERITIES[rule],
    }


class MoneyLintVisitor(ast.NodeVisitor):
    def __init__(self):
        self.violations: List[dict] = []
        self.monetary_vars: set = set()
        self.currency_vars: set = set()

    def _collect_name(self, node) -> str:
        if isinstance(node, ast.Name):
            return node.id
        if isinstance(node, ast.Attribute):
            return node.attr
        return ""

    def visit_Assign(self, node):
        for target in node.targets:
            target_name = self._collect_name(target)
            if target_name and _is_monetary(target_name):
                self.monetary_vars.add(target_name)
                if isinstance(node.value, ast.Constant) and isinstance(node.value.value, float):
                    self.violations.append(
                        _make_violation(
                            RULE_FLOAT_LITERAL,
                            node.lineno,
                            node.col_offset,
                            f"Float literal {node.value.value!r} assigned to monetary variable '{target_name}'",
                        )
                    )
            if target_name and _is_currency(target_name):
                self.currency_vars.add(target_name)
        self.generic_visit(node)

    def _get_name_from_node(self, node) -> str:
        if isinstance(node, ast.Name):
            return node.id
        return ""

    def visit_BinOp(self, node):
        left_name = self._get_name_from_node(node.left)
        right_name = self._get_name_from_node(node.right)

        left_monetary = left_name in self.monetary_vars or _is_monetary(left_name)
        right_monetary = right_name in self.monetary_vars or _is_monetary(right_name)
        either_monetary = left_monetary or right_monetary

        if either_monetary and isinstance(node.op, ast.Div):
            self.violations.append(
                _make_violation(
                    RULE_UNSAFE_DIVISION,
                    node.lineno,
                    node.col_offset,
                    "Division without rounding on monetary value",
                )
            )
        elif either_monetary:
            left_is_float = isinstance(node.left, ast.Constant) and isinstance(node.left.value, float)
            right_is_float = isinstance(node.right, ast.Constant) and isinstance(node.right.value, float)
            if left_is_float or right_is_float:
                self.violations.append(
                    _make_violation(
                        RULE_FLOAT_ARITHMETIC,
                        node.lineno,
                        node.col_offset,
                        "Float arithmetic on monetary variable",
                    )
                )

        left_currency = _is_currency(left_name) if left_name else False
        right_currency = _is_currency(right_name) if right_name else False
        if left_currency and right_currency and left_name != right_name:
            self.violations.append(
                _make_violation(
                    RULE_CURRENCY_MIXING,
                    node.lineno,
                    node.col_offset,
                    f"Mixed currency operation between '{left_name}' and '{right_name}'",
                )
            )

        self.generic_visit(node)

    def visit_Call(self, node):
        func_name = ""
        if isinstance(node.func, ast.Name):
            func_name = node.func.id
        elif isinstance(node.func, ast.Attribute):
            func_name = node.func.attr

        if func_name == "Decimal":
            parent = getattr(node, "_parent", None)
            if isinstance(parent, ast.BinOp):
                self.violations.append(
                    _make_violation(
                        RULE_MISSING_QUANTIZE,
                        node.lineno,
                        node.col_offset,
                        "Decimal used in expression without .quantize() before storage or comparison",
                    )
                )
        self.generic_visit(node)
