"""Run with python3 -m unittest discover -s examples -p test_verify_4d_stack.py."""
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import verify_4d_stack as check


class StackTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.a, self.b = [self.root / name for name in check.NAMES]
        self.a.write_bytes(b"synthetic")

    def test_known_and_unfamiliar(self):
        self.b.write_bytes(self.a.read_bytes())
        self.assertEqual(check.main(self.root), 1)
        with patch.object(check, "EXPECTED", hashlib.sha256(b"synthetic").hexdigest()):
            self.assertEqual(check.main(self.root), 0)

    def test_tail_difference_and_truncation(self):
        prefix = bytes(1024 * 1024)
        self.a.write_bytes(prefix + b"x")
        for tail in (b"y", b"", b"xyz"):
            self.b.write_bytes(prefix + tail)
            same, results = check.compare(self.a, self.b)
            self.assertFalse(same)
            self.assertEqual(results[1], (len(prefix + tail),
                                          hashlib.sha256(prefix + tail).hexdigest()))

    def test_missing_or_alias(self):
        self.assertEqual(check.main(self.root), 2)
        with self.assertRaises(ValueError):
            check.compare(self.a, self.a)
