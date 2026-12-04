import io
import json
import os
import tempfile
import unittest

from tally.cli import main
from tally.core import count_stream


class CoreTest(unittest.TestCase):
    def test_counts(self):
        s = count_stream(io.StringIO("Hello world\nhello again\n"))
        self.assertEqual((s.lines, s.words, s.chars), (2, 4, 24))
        self.assertEqual(s.top["hello"], 2)

    def test_case_sensitive(self):
        s = count_stream(io.StringIO("Hello hello"), case_sensitive=True)
        self.assertEqual(s.top["Hello"], 1)

    def test_unicode_and_apostrophes(self):
        s = count_stream(io.StringIO("Ça va? don't stop — naïve café 42\n"))
        self.assertEqual(s.words, 6)

    def test_empty(self):
        s = count_stream(io.StringIO(""))
        self.assertEqual((s.lines, s.words, s.chars, s.longest_line), (0, 0, 0, 0))

    def test_crlf_longest_line(self):
        s = count_stream(io.StringIO("abc\r\nabcdef\r\n", newline=""))
        self.assertEqual(s.longest_line, 6)


class CliTest(unittest.TestCase):
    def test_json_and_top(self):
        with tempfile.NamedTemporaryFile("w", delete=False, suffix=".txt") as f:
            f.write("a b a\n")
        try:
            out = io.StringIO()
            self.assertEqual(main([f.name, "--json", "--top", "1"], out=out), 0)
            data = json.loads(out.getvalue())
            self.assertEqual(data["top"], [["a", 2]])
        finally:
            os.unlink(f.name)

    def test_missing_file_exit_code(self):
        out = io.StringIO()
        self.assertEqual(main(["/nonexistent/file.txt"], out=out), 1)

    def test_negative_top(self):
        self.assertEqual(main(["--top", "-1"], out=io.StringIO()), 2)


if __name__ == "__main__":
    unittest.main()
