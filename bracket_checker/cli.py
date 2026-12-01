"""Command-line interface.

Examples:
    python -m bracket_checker "({[]})"
    python -m bracket_checker --file examples/sample.txt
    python -m bracket_checker --trace "{[()]}"
    python -m bracket_checker            # interactive mode
"""

import argparse
import sys

from .checker import check, trace


def _report(text, show_trace=False):
    if show_trace:
        print(f"{'idx':>3}  {'char':<4} {'action':<6} stack")
        for i, ch, action, st in trace(text):
            print(f"{i:>3}  {ch:<4} {action:<6} {''.join(st) or '(empty)'}")
    result = check(text)
    if result:
        print(f"BALANCED     : {text!r}")
    else:
        print(f"NOT BALANCED : {text!r}\n  -> {result.reason}")
        if "\n" not in text:
            print(f"  {text}\n  {' ' * result.index}^")
    return result.balanced


def main(argv=None):
    p = argparse.ArgumentParser(prog="bracket_checker", description="Check balanced brackets using a stack.")
    p.add_argument("text", nargs="?", help="string to check")
    p.add_argument("-f", "--file", help="check the contents of a file")
    p.add_argument("-t", "--trace", action="store_true", help="show step-by-step stack trace")
    args = p.parse_args(argv)

    if args.file:
        with open(args.file, encoding="utf-8") as fh:
            return 0 if _report(fh.read(), args.trace) else 1
    if args.text is not None:
        return 0 if _report(args.text, args.trace) else 1

    print("Bracket Checker (type 'q' to quit)")
    while True:
        try:
            line = input("> ")
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if line.strip().lower() == "q":
            return 0
        _report(line, args.trace)


if __name__ == "__main__":
    sys.exit(main())
