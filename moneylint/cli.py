import argparse
import os
import sys

from moneylint.analyzer import analyze_file, analyze_source
from moneylint.reporter import format_json, format_text, summary
from moneylint.rules import RULE_DESCRIPTIONS, RULE_SEVERITIES


def cmd_check(args):
    target = args.target
    all_violations = []
    files = []
    if os.path.isfile(target):
        files = [target]
    else:
        for root, dirs, filenames in os.walk(target):
            for fname in filenames:
                if fname.endswith(".py"):
                    files.append(os.path.join(root, fname))

    for fpath in files:
        violations = analyze_file(fpath)
        if violations:
            if args.format == "json":
                print(format_json(violations, fpath))
            else:
                print(format_text(violations, fpath))
        all_violations.extend(violations)

    print(summary(all_violations))
    if args.strict and all_violations:
        sys.exit(1)


def cmd_rules(args):
    print(f"{'Code':<8} {'Severity':<10} Description")
    print("-" * 60)
    for code, desc in RULE_DESCRIPTIONS.items():
        severity = RULE_SEVERITIES[code]
        print(f"{code:<8} {severity:<10} {desc}")


def main():
    parser = argparse.ArgumentParser(prog="moneylint", description="Static analyzer for float currency misuse")
    subparsers = parser.add_subparsers(dest="command")

    check_parser = subparsers.add_parser("check", help="Analyze a file or directory")
    check_parser.add_argument("target", help="File or directory to analyze")
    check_parser.add_argument("--format", choices=["text", "json"], default="text")
    check_parser.add_argument("--strict", action="store_true", help="Exit with code 1 if violations found")

    subparsers.add_parser("rules", help="List all rules")

    args = parser.parse_args()
    if args.command == "check":
        cmd_check(args)
    elif args.command == "rules":
        cmd_rules(args)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
