import unittest
from unittest.mock import patch, MagicMock
from urllib.error import HTTPError
from server import SOURCE, DRAFT, verify, Module, SAMPLES
from gemini import translate


class Tests(unittest.TestCase):
    def test_boundary(self):
        rows = verify(SOURCE, DRAFT)["rows"]
        self.assertEqual(len(rows), 25)
        self.assertEqual([r["inputs"][0] for r in rows if not r["ok"]], [30000] * 3)
        corrected = DRAFT.replace("> 30000", ">= 30000")
        self.assertTrue(all(r["ok"] for r in verify(SOURCE, corrected)["rows"]))

    def test_modified_module(self):
        source = SOURCE.replace("AND", "OR").replace(">= 700", "< 500")
        candidate = DRAFT.replace("> 30000 and score >= 700", ">= 30000 or score < 500")
        self.assertTrue(all(r["ok"] for r in verify(source, candidate)["rows"]))

    def test_reject_extra_statements(self):
        for code, py in [(DRAFT + "\nprint(1)", True), (SOURCE + "\nDISPLAY 2", False)]:
            with self.assertRaises(ValueError):
                Module(SOURCE).validate(code) if py else Module(code)

    @patch.dict("os.environ", GEMINI_API_KEY="dummy")
    @patch("gemini.time.sleep")
    @patch("gemini.request.urlopen")
    def test_retry(self, call, sleep):
        response = MagicMock()
        response.__enter__.return_value.read.return_value = (
            b'{"candidates":[{"content":{"parts":[{"text":"example"}]}}]}'
        )
        call.side_effect = [HTTPError("", 429, "", {}, None), response]
        result = translate(SOURCE, DRAFT)
        self.assertEqual(result["candidate"], "example")
        self.assertEqual(result["retries"], 1)

    def test_samples(self):
        for key, n in [("discount", 8), ("shipping", 20)]:
            m = Module(SAMPLES[key])
            rows = m.verify(m.python)["rows"]
            self.assertEqual(len(rows), n)
            self.assertTrue(all(r["ok"] for r in rows))
            self.assertEqual(len(m.rules), len(m.code))

    def test_custom(self):
        m = Module(SOURCE)
        rows = m.verify(m.python, [[51000, 789], [51000, 789]])["rows"]
        self.assertEqual(len(rows), 26)
        for invalid in ([[0, 1000]], [[1]], [[True, 3]], [[1, -1]]):
            with self.assertRaises(ValueError):
                m.verify(m.python, invalid)

    def test_invalid_draft(self):
        m = Module(SOURCE)
        for code in [
            DRAFT.replace("salary >", "abs(salary) >"),
            DRAFT.replace("30000", "1+1"),
        ]:
            with self.assertRaises(ValueError):
                m.validate(code)

    @patch.dict("os.environ", GEMINI_API_KEY="")
    def test_missing_key(self):
        with self.assertRaisesRegex(ValueError, "key missing"):
            translate(SOURCE, DRAFT)

    @patch.dict("os.environ", GEMINI_API_KEY="dummy")
    @patch("gemini.time.sleep")
    @patch("gemini.request.urlopen", side_effect=TimeoutError())
    def test_retries_bounded(self, call, sleep):
        with self.assertRaisesRegex(ValueError, "three attempts"):
            translate(SOURCE, DRAFT)
        self.assertEqual(call.call_count, 3)
