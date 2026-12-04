"""Streaming text statistics. Pure functions, no I/O beyond the given stream."""
from collections import Counter
from dataclasses import dataclass, field
import re

WORD_RE = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)*", re.UNICODE)


@dataclass
class Stats:
    lines: int = 0
    words: int = 0
    chars: int = 0
    longest_line: int = 0
    top: Counter = field(default_factory=Counter)

    def merge(self, other):
        self.lines += other.lines
        self.words += other.words
        self.chars += other.chars
        self.longest_line = max(self.longest_line, other.longest_line)
        self.top.update(other.top)
        return self


def count_stream(stream, case_sensitive=False):
    """Count lines, words and characters from an iterable of text lines.

    Memory use is bounded by the vocabulary size, not by input size.
    """
    stats = Stats()
    for line in stream:
        stats.lines += 1
        stats.chars += len(line)
        stripped = line.rstrip("\r\n")
        stats.longest_line = max(stats.longest_line, len(stripped))
        words = WORD_RE.findall(stripped if case_sensitive else stripped.casefold())
        stats.words += len(words)
        stats.top.update(words)
    return stats
