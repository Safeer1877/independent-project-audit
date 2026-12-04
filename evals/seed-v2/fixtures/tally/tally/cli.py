import argparse
import json
import sys

from . import __version__
from .core import Stats, count_stream


def build_parser():
    p = argparse.ArgumentParser(prog="tally", description="Count lines, words and characters.")
    p.add_argument("files", nargs="*", help="files to read; '-' or none reads stdin")
    p.add_argument("--top", type=int, default=0, metavar="N", help="show N most common words")
    p.add_argument("--case-sensitive", action="store_true")
    p.add_argument("--json", action="store_true", help="machine-readable output")
    p.add_argument("--encoding", default="utf-8")
    p.add_argument("--version", action="version", version=f"tally {__version__}")
    return p


def _open(path, encoding):
    if path == "-":
        return sys.stdin
    return open(path, encoding=encoding, errors="replace", newline="")


def main(argv=None, out=None):
    out = out or sys.stdout
    args = build_parser().parse_args(argv)
    if args.top < 0:
        print("tally: --top must be >= 0", file=sys.stderr)
        return 2
    total = Stats()
    failed = False
    for path in args.files or ["-"]:
        try:
            handle = _open(path, args.encoding)
        except OSError as exc:
            print(f"tally: {path}: {exc.strerror}", file=sys.stderr)
            failed = True
            continue
        with handle if handle is not sys.stdin else _NullCtx(handle) as stream:
            total.merge(count_stream(stream, args.case_sensitive))
    result = {"lines": total.lines, "words": total.words, "chars": total.chars,
              "longest_line": total.longest_line}
    if args.top:
        result["top"] = total.top.most_common(args.top)
    if args.json:
        json.dump(result, out)
        out.write("\n")
    else:
        out.write(f"{total.lines:>8} {total.words:>8} {total.chars:>8}\n")
        for word, n in result.get("top", []):
            out.write(f"{n:>8} {word}\n")
    return 1 if failed else 0


class _NullCtx:
    def __init__(self, obj):
        self.obj = obj

    def __enter__(self):
        return self.obj

    def __exit__(self, *exc):
        return False


if __name__ == "__main__":
    sys.exit(main())
