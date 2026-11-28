RULE_FLOAT_LITERAL = "ML001"
RULE_FLOAT_ARITHMETIC = "ML002"
RULE_UNSAFE_DIVISION = "ML003"
RULE_CURRENCY_MIXING = "ML004"
RULE_MISSING_QUANTIZE = "ML005"

RULE_DESCRIPTIONS = {
    RULE_FLOAT_LITERAL: "Float literal used in monetary context",
    RULE_FLOAT_ARITHMETIC: "Float arithmetic on monetary variable",
    RULE_UNSAFE_DIVISION: "Division without rounding on monetary value",
    RULE_CURRENCY_MIXING: "Mixed currency operation detected",
    RULE_MISSING_QUANTIZE: "Decimal used without .quantize() before storage or comparison",
}

RULE_SEVERITIES = {
    RULE_FLOAT_LITERAL: "error",
    RULE_FLOAT_ARITHMETIC: "error",
    RULE_UNSAFE_DIVISION: "warning",
    RULE_CURRENCY_MIXING: "error",
    RULE_MISSING_QUANTIZE: "warning",
}
