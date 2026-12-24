import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import press_data as P  # noqa: E402


class OriginTests(unittest.TestCase):
    def test_interview_and_press_release_never_independent(self):
        for origin in ("interview", "press-release", "reprint", "asrp-text", "not-established"):
            self.assertFalse(P.independent("third-party", origin, "2026-12-24", None, []), origin)

    def test_copy_or_unopened_piece_not_counted(self):
        self.assertTrue(P.independent("third-party", "journalism", "2026-12-24", None, []))
        self.assertFalse(P.independent("third-party", "journalism", None, None, []))
        self.assertFalse(P.independent("third-party", "journalism", "2026-12-24", None, [{"id": "x", "relation": "reprint-of"}]))

    def test_counted_pieces_record_whether_asrp_is_named(self):
        self.assertEqual([], [p["slug"] for p in P.load_pieces() if p["independent"] and p["names_asrp"] is None])

    def test_not_counted_reason_has_both_languages(self):
        self.assertEqual([], [p["slug"] for p in P.load_pieces() if bool(p["not_counted"]) != bool(p["not_counted_ru"])])

    def test_pages_are_current(self):
        r = subprocess.run([sys.executable, str(ROOT / "tools/build_origins.py"), "--check"], capture_output=True)
        self.assertEqual(r.returncode, 0, r.stdout)


if __name__ == "__main__":
    unittest.main()
