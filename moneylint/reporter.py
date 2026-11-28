import json
from typing import List


def format_text(violations: List[dict], filename: str) -> str:
    lines = []
    for v in violations:
        lines.append(f"{filename}:{v['line']}:{v['col']}: [{v['rule']}] {v['message']}")
    return "\n".join(lines)


def format_json(violations: List[dict], filename: str) -> str:
    output = [dict(v, filename=filename) for v in violations]
    return json.dumps(output, indent=2)


def summary(violations: List[dict]) -> str:
    errors = sum(1 for v in violations if v.get("severity") == "error")
    warnings = sum(1 for v in violations if v.get("severity") == "warning")
    return f"{errors} errors, {warnings} warnings found"
