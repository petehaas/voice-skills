"""Run with: python3 -m unittest discover tests"""
import asyncio
import json
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills/pronunciation-fixer/scripts"))
import say_it_right as s  # noqa: E402

LEXICON = [
    {"term": "Maryville", "say": "Mary-vill", "ipa": "ˈmɛɹiˌvɪl"},
    {"term": "PT", "say": "physical therapist", "case_sensitive": True},
    {"term": "US", "say": "U S", "case_sensitive": True},
    {"term": "Coach Cara", "say": "Coach CAR-uh"},
    {"term": "AT&T", "say": "A T and T", "case_sensitive": True},
    {"term": "donepezil", "say": "TO CONFIRM", "confirmed": False},
]


def load(entries=LEXICON):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(entries, f)
    return s.load_lexicon(f.name)


def spoken(text):
    return {i["text"]: i["say"] for i in s.scan(text)}


class Numbers(unittest.TestCase):
    def test_spoken_forms(self):
        cases = {
            "9:30am": "nine thirty A M", "14:05": "two oh five P M", "9 a.m.": "nine A M", "0:15": "twelve fifteen A M",
            "$25.50": "twenty-five dollars and fifty cents", "$1": "one dollar", "$0.99": "ninety-nine cents",
            "$3M": "three million dollars", "$1.5 million": "one point five million dollars",
            "6.8%": "six point eight percent", "0.5 mL": "zero point five milliliters", "1 mg": "one milligram",
            "20-30 min": "twenty to thirty minutes", "3-5": "three to five", "1,250": "one thousand two hundred fifty",
            "2026-12-29": "December twenty-ninth, twenty twenty-six", "Jan 5, 2005": "January fifth, two thousand five",
            "21st": "twenty-first", "12th": "twelfth", "30th": "thirtieth", "100th": "one hundredth",
            "(865) 555-0123": "eight six five, five five five, zero one two three",
            "88412093": "eight eight four one two zero nine three", "1900": "nineteen hundred",
            "120/80": "one hundred twenty over eighty", "3/4": "March fourth",
        }
        for text, want in cases.items():
            with self.subTest(text):
                self.assertEqual(spoken(f"it is {text} ok").get(text), want)

    def test_impossible_values_get_no_suggestion(self):
        for text in ("2026-13-40", "25:99", "45/99"):
            with self.subTest(text):
                self.assertNotIn("None", str([v for v in spoken(f"x {text} y").values() if v]))
        self.assertIsNone(spoken("on 2026-13-40 ok")["2026-13-40"])


class Safety(unittest.TestCase):
    def test_risky_items_need_a_person(self):
        found = {i["text"]: i for i in s.scan("take 5mg of donepezil BID on 3/4, ID 88412093")}
        for t in ("5mg", "donepezil", "BID", "3/4", "88412093"):
            self.assertEqual(found[t]["action"], "confirm", t)
        self.assertIsNone(found["donepezil"]["say"])

    def test_unconfirmed_entries_never_export(self):
        ready = [e for e in load() if e["confirmed"]]
        for name, fn in s.FORMATS.items():
            self.assertNotIn("donepezil", fn(ready, True), name)


class Matching(unittest.TestCase):
    TEXT = "The US option: trust AT&T, see a PT in maryville. Coach Cara is with us."
    WANT = "The U S option: trust A T and T, see a physical therapist in Mary-vill. Coach CAR-uh is with us."

    def ready(self):
        return [e for e in load() if e["confirmed"]]

    def test_whole_words_only(self):
        self.assertEqual(s.apply_lexicon(self.ready(), self.TEXT), self.WANT)

    def test_livekit_export_streams_correctly(self):
        ns = {}
        exec(s.to_livekit(self.ready(), None), ns)

        async def run(size):
            async def chunks():
                for i in range(0, len(self.TEXT), size):
                    yield self.TEXT[i:i + size]
            return "".join([c async for c in ns["pronounce"](chunks())])
        for size in range(1, len(self.TEXT) + 1):
            self.assertEqual(asyncio.run(run(size)), self.WANT, f"chunk size {size}")

    def test_exports_parse(self):
        root = ET.fromstring(s.to_pls(self.ready(), True).encode())
        ns = {"p": "http://www.w3.org/2005/01/pronunciation-lexicon"}
        got = {x.find("p:grapheme", ns).text: (x.find("p:alias", ns), x.find("p:phoneme", ns)) for x in root.findall("p:lexeme", ns)}
        self.assertIn("maryville", got)
        self.assertIsNotNone(got["Maryville"][1])
        self.assertIn("AT&T", got)
        self.assertNotIn("us", got)
        self.assertTrue(all(set(i) == {"text", "pronunciation", "case_sensitive"} for i in json.loads(s.to_cartesia(self.ready(), None))))

    def test_colliding_entries_are_refused(self):
        with self.assertRaises(SystemExit):
            load([{"term": "Cara", "say": "a"}, {"term": "cara", "say": "b"}])


class Package(unittest.TestCase):
    def test_openai_limits(self):
        m = json.loads((ROOT / ".codex-plugin/plugin.json").read_text())
        i = m["interface"]
        self.assertLessEqual(len(i["displayName"]), 30)
        self.assertLessEqual(len(i["shortDescription"]), 30)
        self.assertTrue(len(i["defaultPrompt"]) <= 3 and all(len(p) <= 128 for p in i["defaultPrompt"]))
        for k in ("logo", "composerIcon"):
            self.assertTrue((ROOT / i[k]).is_file())

    def test_every_skill_is_listed(self):
        readme = (ROOT / "README.md").read_text()
        for d in (ROOT / "skills").iterdir():
            text = (d / "SKILL.md").read_text()
            self.assertIn(f"name: {d.name}\n", text)
            self.assertLessEqual(len(text.split("description: ")[1].split("\n")[0]), 1024)
            self.assertIn(f"`{d.name}`", readme)


if __name__ == "__main__":
    unittest.main()
