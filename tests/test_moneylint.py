from decimal import Decimal
from moneylint.analyzer import analyze_source
from moneylint.reporter import format_text, format_json, summary


def test_float_literal_on_price():
    source = "price = 9.99"
    violations = analyze_source(source)
    assert len(violations) >= 1
    rules = [v["rule"] for v in violations]
    assert "ML001" in rules


def test_float_arithmetic():
    source = "amount = 100\ntotal = amount * 1.05"
    violations = analyze_source(source)
    rules = [v["rule"] for v in violations]
    assert "ML002" in rules


def test_unsafe_division():
    source = "total = 100\nfee = total / 3"
    violations = analyze_source(source)
    rules = [v["rule"] for v in violations]
    assert "ML003" in rules


def test_no_violations_on_decimal():
    source = "from decimal import Decimal\nitem_cost = Decimal('9.99')"
    violations = analyze_source(source)
    assert len(violations) == 0


def test_format_text_and_summary():
    violations = [
        {"rule": "ML001", "line": 1, "col": 0, "message": "Float literal", "severity": "error"}
    ]
    formatted = format_text(violations, "order.py")
    assert "order.py:1:0: [ML001] Float literal" in formatted
    summ = summary(violations)
    assert "1 errors" in summ
