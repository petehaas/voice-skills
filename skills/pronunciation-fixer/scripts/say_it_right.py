#!/usr/bin/env python3
"""Find text that text-to-speech tends to misread, and export pronunciation dictionaries.

Standard library only. Reads and writes local files; makes no network calls.

  scan   FILE [--json]                 list risky text with a suggested spoken form
  check  LEXICON [--text FILE]         validate a lexicon and find accidental matches
  export LEXICON --format FMT [-o OUT] write a dictionary for a TTS engine
  apply  LEXICON FILE                  preview the text after replacements
  listen LEXICON                       write test sentences to play through the TTS
"""
import argparse
import json
import re
import sys
from datetime import date
from xml.sax.saxutils import escape

# ---------------------------------------------------------------- numbers

ONES = ("zero one two three four five six seven eight nine ten eleven twelve thirteen "
        "fourteen fifteen sixteen seventeen eighteen nineteen").split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
SCALES = [(10**12, "trillion"), (10**9, "billion"), (10**6, "million"), (1000, "thousand")]
IRREGULAR = {"one": "first", "two": "second", "three": "third", "five": "fifth",
             "eight": "eighth", "nine": "ninth", "twelve": "twelfth"}


def cardinal(n):
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + ("-" + ONES[n % 10] if n % 10 else "")
    if n < 1000:
        return ONES[n // 100] + " hundred" + (" " + cardinal(n % 100) if n % 100 else "")
    for size, name in SCALES:
        if n >= size:
            return cardinal(n // size) + " " + name + (" " + cardinal(n % size) if n % size else "")
    raise ValueError(n)


def ordinal(n):
    head, sep, last = re.match(r"(.*?)([ -]?)(\w+)$", cardinal(n)).groups()
    if last in IRREGULAR:
        last = IRREGULAR[last]
    elif last.endswith("y"):
        last = last[:-1] + "ieth"
    else:
        last += "th"
    return head + sep + last


def digits(s):
    return " ".join(ONES[int(c)] for c in s if c.isdigit())


def number(s):
    s = s.replace(",", "")
    whole, _, frac = s.partition(".")
    if len(whole) > 15:
        return digits(s)
    return cardinal(int(whole or 0)) + (" point " + digits(frac) if frac else "")


def year(n):
    if 2000 <= n <= 2009:
        return "two thousand" + (" " + ONES[n - 2000] if n > 2000 else "")
    hi, lo = divmod(n, 100)
    if lo == 0:
        return cardinal(hi) + " hundred"
    return cardinal(hi) + " " + ("oh " + ONES[lo] if lo < 10 else cardinal(lo))


# ---------------------------------------------------------------- vocabulary

MONTHS = ("January February March April May June July August September October "
          "November December").split()
MONTH_RE = ("(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|"
            "Sept?(?:ember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)")
UNITS = {"mg": "milligram", "mcg": "microgram", "µg": "microgram", "ug": "microgram", "g": "gram",
         "kg": "kilogram", "ml": "milliliter", "l": "liter", "iu": "international unit",
         "lb": "pound", "lbs": "pound", "oz": "ounce", "cm": "centimeter", "mm": "millimeter",
         "km": "kilometer", "mph": "mile per hour", "bpm": "beat per minute",
         "hr": "hour", "hrs": "hour", "min": "minute", "mins": "minute", "sec": "second",
         "ms": "millisecond"}
UNIT_RE = "|".join(sorted(UNITS, key=len, reverse=True))
DOSE_UNITS = {"mg", "mcg", "µg", "ug", "g", "ml", "iu"}
SIG = {"BID": "twice a day", "TID": "three times a day", "QID": "four times a day",
       "QD": "once a day", "QHS": "at bedtime", "PRN": "as needed", "PO": "by mouth",
       "NPO": "nothing by mouth"}
STATES = dict(zip(
    "AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC".split(),
    ("Alabama,Alaska,Arizona,Arkansas,California,Colorado,Connecticut,Delaware,Florida,Georgia,Hawaii,Idaho,Illinois,"
     "Indiana,Iowa,Kansas,Kentucky,Louisiana,Maine,Maryland,Massachusetts,Michigan,Minnesota,Mississippi,Missouri,Montana,"
     "Nebraska,Nevada,New Hampshire,New Jersey,New Mexico,New York,North Carolina,North Dakota,Ohio,Oklahoma,Oregon,"
     "Pennsylvania,Rhode Island,South Carolina,South Dakota,Tennessee,Texas,Utah,Vermont,Virginia,Washington,West Virginia,"
     "Wisconsin,Wyoming,D C").split(",")))
ABBR = {"Mr.": "Mister", "Mrs.": "Missus", "Ms.": "Miz", "Prof.": "Professor", "Jr.": "Junior",
        "Sr.": "Senior", "Ave.": "Avenue", "Blvd.": "Boulevard", "Rd.": "Road", "Ln.": "Lane",
        "Hwy.": "Highway", "Apt.": "Apartment", "Ste.": "Suite", "Mt.": "Mount", "Ft.": "Fort",
        "vs.": "versus", "etc.": "and so on", "e.g.": "for example", "i.e.": "that is",
        "approx.": "approximately", "appt.": "appointment", "dept.": "department",
        "w/": "with", "w/o": "without", "a.k.a.": "also known as", "No.": "number"}
SAID_AS_WORDS = {"NASA", "HIPAA", "PIN", "SIM", "COVID", "AIDS", "ASAP", "RAM", "NATO", "OSHA",
                 "FEMA", "ZIP", "CAPTCHA", "JPEG", "GIF", "SCUBA", "NAFTA", "UNICEF", "FICA",
                 "MIND", "DASH", "SOAP"}
SHOUTED = set("A I AN AND ANY ALL ALWAYS ARE AS ASK AT BE BUT BY CAN DO DONT EVEN EVER FOR FROM "
              "GO HAVE HOW IF IN IS IT KEEP MAKE MAY MORE MUST NEVER NO NOT NOTE NOW OF ON ONE "
              "ONLY OR OUT SAY SO STOP THAT THE THEN THIS TO TOOL TOOLS TWO UP USE USER WAIT WE "
              "WHAT WHEN WHO WHY WILL WITH YES YOU YOUR ROLE GOAL GOALS RULES STYLE TONE STEP "
              "STEPS TASK END START".split())
HETERONYMS = {
    "read": "reed (now) or red (past)", "lead": "leed (guide) or led (metal)",
    "live": "liv (verb) or lyve (adjective)", "tear": "teer (crying) or tair (rip)",
    "wind": "wind (air) or wynd (turn)", "wound": "woond (injury) or wownd (past of wind)",
    "bass": "bayss (music) or bass (fish)", "bow": "boh or bow (rhymes with cow)",
    "minute": "MIN-it (time) or my-NEWT (tiny)", "content": "CON-tent or con-TENT",
    "resume": "rih-ZOOM or REZ-uh-may", "invalid": "in-VAL-id or IN-vuh-lid",
    "polish": "POL-ish or POH-lish", "dove": "duv (bird) or dohv (past of dive)",
    "sewer": "SOO-er or SOH-er", "row": "roh (line) or row (argument)"}
DRUG_RE = (r"[A-Za-z]{3,}(?:statin|sartan|prazole|mumab|zumab|ximab|umab|cillin|mycin|floxacin|"
           r"dipine|olol|pril|gliptin|gliflozin|glutide|pezil|mantine|stigmine|oxetine|azepam|"
           r"azolam|triptyline|parin|xaban|formin|thiazide)")
SYMBOLS = {"&": "and", "+": "plus", "=": "equals", "→": "to", "~": "about", "°": "degrees",
           "≥": "at least", "≤": "at most", "×": "times", "±": "plus or minus", "#": "number"}


def _unit(value, unit):
    name = UNITS[unit.lower()]
    if value.replace(",", "") == "1":
        return name
    return name.replace(" per ", "s per ") if " per " in name else name + "s"


def _money(m):
    amount, scale = m["amt"], (m["scale"] or "").strip().lower()
    names = {"k": "thousand", "m": "million", "b": "billion"}
    if scale:
        return f"{number(amount)} {names.get(scale[0], scale)} dollars"
    whole, _, cents = amount.replace(",", "").partition(".")
    out = f"{number(whole)} dollar{'' if int(whole) == 1 else 's'}"
    if len(cents) == 2 and int(cents):
        c = f"{cardinal(int(cents))} cent{'' if int(cents) == 1 else 's'}"
        out = c if int(whole) == 0 else f"{out} and {c}"
    return out


def _time(m):
    h, mn = int(m["h"]), m["m"]
    half = (m["ap"] or "").replace(".", "").replace(" ", "").upper()
    if h > 23 or (mn and int(mn) > 59):
        return None
    if h > 12 or h == 0:
        half, h = half or ("PM" if h >= 12 else "AM"), h % 12 or 12
    out = cardinal(h)
    if mn and mn != "00":
        out += " " + ("oh " + ONES[int(mn)] if int(mn) < 10 else cardinal(int(mn)))
    elif not half:
        out += " o'clock"
    return out + (f" {half[0]} M" if half else "")


def _iso(m):
    try:
        d = date(int(m["y"]), int(m["mo"]), int(m["d"]))
    except ValueError:
        return None
    return f"{MONTHS[d.month - 1]} {ordinal(d.day)}, {year(d.year)}"


def _slash_date(m):
    a, b, y = int(m["a"]), int(m["b"]), m["y"]
    if a > 12 and b <= 12:
        a, b = b, a
    if not (1 <= a <= 12 and 1 <= b <= 31):
        return None
    out = f"{MONTHS[a - 1]} {ordinal(b)}"
    if y:
        out += ", " + year(int(y) if len(y) == 4 else 2000 + int(y))
    return out


def _month_day(m):
    name = next(x for x in MONTHS if x.startswith(m["mon"][:3]))
    if not 1 <= int(m["d"]) <= 31:
        return None
    return f"{name} {ordinal(int(m['d']))}" + (", " + year(int(m["y"])) if m["y"] else "")


def _phone(m):
    parts = [p for p in re.findall(r"\d+", m.group()) if p]
    if len("".join(parts)) == 11 and parts[0][0] == "1":
        parts = parts if parts[0] == "1" else ["1", parts[0][1:]] + parts[1:]
    return ", ".join(digits(p) for p in parts)


def _email(m):
    out = m.group()
    for ch, word in (("@", " at "), (".", " dot "), ("_", " underscore "), ("-", " dash ")):
        out = out.replace(ch, word)
    return " ".join(out.split())


def _url(m):
    out = re.sub(r"^https?://(www\.)?", "", m.group()).rstrip("/")
    return " ".join(out.replace(".", " dot ").replace("/", " slash ").replace("-", " dash ").split())


# (category, severity, regex, spoken form or None, reason)
# severity: fix = safe to rewrite, confirm = a person must check, listen = play it and hear
RULES = [
    ("placeholder", "confirm", r"\{\{?[\w .-]+\}?\}|\[[A-Z][A-Z_ ]{2,}\]", None,
     "Filled in at runtime, so a prompt edit can't fix it. Format the value in code first."),
    ("url", "fix", r"https?://[^\s)>\]]*[\w/]", _url, "Long links are unusable by ear. Offer to text it."),
    ("email", "fix", r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", _email, "Needs at, dot and spelled-out parts."),
    ("markdown", "fix", r"\*\*[^*\n]+\*\*|`[^`\n]+`|^#{1,6} .*$|^\s*[-*•] (?=\S)|^\s*\|.*\|\s*$", None,
     "Formatting can be read aloud or cause odd pauses. Fine in instructions, not in spoken text."),
    ("emoji", "fix", r"[\U0001F300-\U0001FAFF\u2600-\u27BF]+", None, "Some engines read emoji names aloud."),
    ("date", "fix", r"\b(?P<y>\d{4})-(?P<mo>\d{2})-(?P<d>\d{2})\b", _iso, "Read as separate numbers."),
    ("phone", "fix", r"(?<![\w$])(?:\+?1[ .-]?)?(?:\(\d{3}\) ?|\d{3}[ .-])\d{3}[ .-]\d{4}\b", _phone,
     "Say digit by digit, with a pause between groups."),
    ("money", "fix", r"\$(?P<amt>\d[\d,]*(?:\.\d+)?)(?P<scale> ?(?:[KMB]\b|thousand|million|billion))?", _money,
     "Engines differ on cents and on K, M and B."),
    ("time", "fix", r"\b(?P<h>\d{1,2}):(?P<m>\d{2})(?P<ap> ?(?:[AaPp]\.[Mm]\.|[AaPp][Mm]\b))?", _time, "Colon may be dropped or read."),
    ("time", "fix", r"\b(?P<h>1[0-2]|[1-9])(?P<m>)(?P<ap> ?(?:[AaPp]\.[Mm]\.|[AaPp][Mm]\b))", _time, "am may be read as the word am."),
    ("percent", "fix", r"\b(?P<n>\d[\d,]*(?:\.\d+)?) ?%", lambda m: number(m["n"]) + " percent", "Write out percent."),
    ("measure", "fix", r"\b(?P<n>\d+(?:\.\d+)?) ?[-–] ?(?P<n2>\d+(?:\.\d+)?) ?(?P<u>%s)\b" % UNIT_RE,
     lambda m: f"{number(m['n'])} to {number(m['n2'])} {_unit(m['n2'], m['u'])}", "Say the range and the unit in words."),
    ("reading", "confirm", r"\b(?P<a>\d{2,3})/(?P<b>\d{2,3})\b(?!/)", lambda m: f"{number(m['a'])} over {number(m['b'])}",
     "Looks like a reading such as blood pressure. Check how your users say it."),
    ("measure", "fix", r"\b(?P<n>\d[\d,]*(?:\.\d+)?) ?(?P<u>%s)\b" % UNIT_RE,
     lambda m: f"{number(m['n'])} {_unit(m['n'], m['u'])}", "Unit abbreviations are often spelled out or skipped."),
    ("date", "fix", r"\b(?P<mon>%s)\.? (?P<d>\d{1,2})(?:st|nd|rd|th)?\b(?!:)(?:,? (?P<y>(?:19|20)\d{2}))?" % MONTH_RE,
     _month_day, "Day should be said as an ordinal."),
    ("date", "confirm", r"\b(?P<a>\d{1,2})/(?P<b>\d{1,2})(?:/(?P<y>\d{4}|\d{2}))?\b", _slash_date,
     "Could be a date (US or day-first order), a fraction or a ratio."),
    ("code", "listen", r"\b(?=[A-Za-z-]*\d)(?=[\d-]*[A-Z])[A-Z0-9][A-Za-z0-9]*(?:-[A-Za-z0-9]+)*\b", None,
     "Mixed letters and digits. Decide what to spell and what to say as a number."),
    ("range", "fix", r"(?<![\d-])(?P<a>\d{1,4}) ?[-–] ?(?P<b>\d{1,4})\b(?![\d-])",
     lambda m: f"{number(m['a'])} to {number(m['b'])}", "The dash may be read as minus or dropped."),
    ("ordinal", "fix", r"\b(?P<n>\d{1,4})(?:st|nd|rd|th)\b", lambda m: ordinal(int(m["n"])), "Write out ordinals."),
    ("year", "confirm", r"\b(?P<n>(?:19|20)\d{2})\b(?![,.]?\d)", lambda m: year(int(m["n"])),
     "Looks like a year. If it's a quantity, say it as a number."),
    ("long number", "confirm", r"(?<![\d,.])\d{5,}(?![\d,.]\d)", lambda m: digits(m.group()),
     "Looks like an ID or code, so read digit by digit. If it's an amount, say the number."),
    ("number", "fix", r"(?<![\w.])\d{1,3}(?:,\d{3})+(?:\.\d+)?\b|(?<![\w.])\d+\.\d+\b|(?<![\w.])\d{4}\b",
     lambda m: number(m.group()), "Large numbers and decimals vary by engine."),
    ("dosing shorthand", "confirm", r"\b(?:%s)\b" % "|".join(SIG), lambda m: SIG[m.group()],
     "Clinical shorthand. Confirm the meaning with the source."),
    ("medicine name", "confirm", r"\b%s\b" % DRUG_RE, None,
     "Looks like a medicine. Take the pronunciation from the label or a clinician, never a guess."),
    ("abbreviation", "fix", r"\bDr\.(?= [A-Z])", lambda m: "Doctor", "Doctor before a name."),
    ("abbreviation", "fix", r"\bDr\.(?! [A-Z])", lambda m: "Drive", "Drive after a street name."),
    ("abbreviation", "confirm", r"\bSt\.", None, "Saint or Street, depending on the address or name."),
    ("abbreviation", "fix", "(?<![A-Za-z])(?:%s)(?![A-Za-z])" % "|".join(
        re.escape(a) for a in sorted(ABBR, key=len, reverse=True)), lambda m: ABBR[m.group()], "Write it out."),
    ("state", "fix", r"(?<=[a-z], )(?:%s)\b" % "|".join(STATES), lambda m: STATES[m.group()], "State code in an address."),
    ("mixed-case name", "listen", r"\b(?:[a-z]+[A-Z][A-Za-z]*|[A-Z][a-z]+(?:[A-Z][a-z]*)+)\b", None,
     "Brand spelling. Often fixed by adding a space or lowercase letters."),
    ("initials", "listen", r"\b[A-Z]{2,6}(?:s\b|\b)", None, None),
    ("symbol", "fix", r"[&+=→~°≥≤×±]|#(?=\d)", lambda m: SYMBOLS[m.group()], "Say the word."),
    ("two readings", "listen", r"\b(?:%s)\b" % "|".join(HETERONYMS), None, None),
]
COMPILED = [(c, s, re.compile(r, re.M | (re.I if c in ("medicine name", "two readings", "measure") else 0)), f, w)
            for c, s, r, f, w in RULES]
NAME_RE = re.compile(r"(?<=[a-z,;] )[A-Z][a-z]{2,}(?:[ -][A-Z][a-z]{2,})*")
CALENDAR = set(MONTHS) | set("Monday Tuesday Wednesday Thursday Friday Saturday Sunday English".split())


def scan(text):
    """Return risky items, merged by (category, text), in order of first appearance."""
    taken, found = [], {}

    def add(cat, sev, m, spoken, why):
        key = (cat, m.group().strip())
        line = text.count("\n", 0, m.start()) + 1
        item = found.setdefault(key, {"text": key[1], "category": cat, "action": sev, "say": spoken,
                                      "why": why, "count": 0, "lines": []})
        item["count"] += 1
        if line not in item["lines"]:
            item["lines"].append(line)

    for cat, sev, rx, fn, why in COMPILED:
        for m in rx.finditer(text):
            a, b = m.span()
            if a == b or (cat != "markdown" and any(a < y and x < b for x, y in taken)):
                continue
            word, spoken, action, reason = m.group(), fn(m) if fn else None, sev, why
            if cat == "initials":
                base = word[:-1] if word.endswith("s") else word
                if base in SHOUTED:
                    continue
                if base in SAID_AS_WORDS:
                    reason = "Usually said as a word. Listen to check the engine doesn't spell it."
                else:
                    spoken = " ".join(base) + ("'s" if word.endswith("s") else "")
                    reason = "Usually spelled out, unless your users say it as a word."
            elif cat == "two readings":
                reason = "Two pronunciations: " + HETERONYMS[word.lower()] + "."
            elif cat == "measure" and m["u"].lower() in DOSE_UNITS:
                action = "confirm"
                reason = "May be a dose. Keep the number and unit exactly as the source has them."
            elif cat == "date" and "a" in m.groupdict() and spoken is None:
                reason = "Not a valid date. Probably a fraction, ratio or reading."
            add(cat, action, m, spoken, reason)
            if cat != "markdown":  # words inside bold or headings still need checking
                taken.append((a, b))
    for m in NAME_RE.finditer(text):
        if m.group() not in CALENDAR and not any(m.start() < y and x < m.end() for x, y in taken):
            add("name", "listen", m, None, "Name or place. Ask how the people it belongs to say it.")
    return sorted(found.values(), key=lambda i: ({"confirm": 0, "fix": 1, "listen": 2}[i["action"]], i["lines"][0]))


# ---------------------------------------------------------------- lexicon

def load_lexicon(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    entries = data.get("entries") if isinstance(data, dict) else data
    if not isinstance(entries, list):
        sys.exit("The lexicon must be a list of entries, or an object with an 'entries' list.")
    seen, out = {}, []
    for i, e in enumerate(entries, 1):
        if not isinstance(e, dict) or not str(e.get("term", "")).strip() or not str(e.get("say", "")).strip():
            sys.exit(f"Entry {i} needs both 'term' and 'say'.")
        cs = bool(e.get("case_sensitive", False))
        for other, other_cs in seen.get(e["term"].lower(), []):
            if not (cs and other_cs and other != e["term"]):
                sys.exit(f"Entry {i} ('{e['term']}') collides with '{other}'.")
        seen.setdefault(e["term"].lower(), []).append((e["term"], cs))
        out.append({**e, "term": e["term"].strip(), "say": e["say"].strip(), "case_sensitive": cs,
                    "confirmed": e.get("confirmed", True) is True})
    return sorted(out, key=lambda e: -len(e["term"]))  # longest first, so phrases win


def compile_terms(entries):
    if not entries:
        return re.compile(r"(?!)")
    parts = [f"(?P<t{i}>{'' if e['case_sensitive'] else '(?i:'}{re.escape(e['term'])}"
             f"{'' if e['case_sensitive'] else ')'})" for i, e in enumerate(entries)]
    return re.compile(r"(?<!\w)(?:" + "|".join(parts) + r")(?!\w)")


def apply_lexicon(entries, text):
    return compile_terms(entries).sub(lambda m: entries[int(m.lastgroup[1:])]["say"], text)


COMMON = ("house because about must just trust user business focus status discuss apt option adopt "
          "chapter script accept item time remit admit limit system sentence patient important "
          "appointment health medicine morning evening today family memory exercise doctor "
          "medical nutrition activity message image manage said again captain main email "
          "available chair stair repair fair their ready already instead bread thread please "
          "website visit office service practice program progress improve").split()


def inside_words(entry, text):
    """Words that contain the term; a plain substring replacement would corrupt them."""
    term = entry["term"].lower()
    words = set(COMMON) | set(re.findall(r"[a-z]+", text.lower()))
    return sorted(w for w in words if term in w and w != term)[:5]


# ---------------------------------------------------------------- exporters

def to_map(entries, _):
    return json.dumps({e["term"]: e["say"] for e in entries}, ensure_ascii=False, indent=2) + "\n"


def to_cartesia(entries, _):
    items = []
    for e in entries:
        items.append({"text": e["term"], "pronunciation": e.get("cartesia_ipa") or e["say"],
                      "case_sensitive": e["case_sensitive"]})
    return json.dumps(items, ensure_ascii=False, indent=2) + "\n"


def to_pls(entries, phonemes):
    rows, seen = [], set()
    for e in entries:
        t = e["term"]
        forms = [t] if e["case_sensitive"] else [t, t.lower(), t[0].upper() + t[1:]]
        for form in forms:
            if form in seen:
                continue
            seen.add(form)
            body = (f"<phoneme>{escape(e['ipa'])}</phoneme>" if phonemes and e.get("ipa")
                    else f"<alias>{escape(e['say'])}</alias>")
            rows.append(f"  <lexeme>\n    <grapheme>{escape(form)}</grapheme>\n    {body}\n  </lexeme>\n")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<lexicon version="1.0"\n'
            '    xmlns="http://www.w3.org/2005/01/pronunciation-lexicon"\n'
            '    alphabet="ipa" xml:lang="en-US">\n' + "".join(rows) + "</lexicon>\n")


LIVEKIT = '''"""Pronunciations for LiveKit Agents. Generated by say_it_right.py; edit the lexicon, not this file.

    from pronunciations import pronounce
    session = AgentSession(..., tts_text_transforms=["filter_emoji", "filter_markdown", pronounce])

Matches whole words only, so a short term can't change the inside of a longer word.
"""
import re
from collections.abc import AsyncIterable

# (term, spoken form, case sensitive), longest term first
TERMS = [
%s]

_RX = re.compile(r"(?<!\\w)(?:" + "|".join(
    f"(?P<t{i}>" + (re.escape(t) if cs else f"(?i:{re.escape(t)})") + ")"
    for i, (t, _, cs) in enumerate(TERMS)) + r")(?!\\w)")
_HOLD = max(len(t.split()) for t, _, _ in TERMS)  # words that may still be growing


def _say(text: str) -> str:
    return _RX.sub(lambda m: TERMS[int(m.lastgroup[1:])][1], text)


async def pronounce(text: AsyncIterable[str]) -> AsyncIterable[str]:
    buffer = ""
    async for chunk in text:
        buffer += chunk
        starts = [m.start() for m in re.finditer(r"(?<!\\S)\\S", buffer)]
        if len(starts) <= _HOLD:
            continue
        cut = starts[-_HOLD]
        for m in _RX.finditer(buffer):  # never split a match
            if m.start() < cut < m.end():
                cut = m.start()
        if cut:
            yield _say(buffer[:cut])
            buffer = buffer[cut:]
    if buffer:
        yield _say(buffer)
'''


def to_livekit(entries, _):
    return LIVEKIT % "".join(f"    ({e['term']!r}, {e['say']!r}, {e['case_sensitive']}),\n" for e in entries)


FORMATS = {"json-map": to_map, "cartesia": to_cartesia, "elevenlabs-pls": to_pls, "livekit-python": to_livekit}


def listening_script(entries):
    lines = ["Play each group through the TTS voice you ship. A term can sound right alone and wrong in a sentence.", ""]
    for e in entries:
        lines += [f"[{e['term']}] should sound like: {e['say']}", f"  {e['term']}.",
                  f"  I wanted to ask you about {e['term']} before we go on.", f"  Did you say {e['term']}?", ""]
    return "\n".join(lines)


# ---------------------------------------------------------------- command line

def read(path):
    if path == "-":
        return sys.stdin.read()
    with open(path, encoding="utf-8") as f:
        return f.read()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan"); s.add_argument("file"); s.add_argument("--json", action="store_true")
    s = sub.add_parser("check"); s.add_argument("lexicon"); s.add_argument("--text")
    s = sub.add_parser("export"); s.add_argument("lexicon"); s.add_argument("-o", "--out")
    s.add_argument("--format", required=True, choices=FORMATS)
    s.add_argument("--phonemes", action="store_true", help="elevenlabs-pls: use IPA where an entry has it")
    s = sub.add_parser("apply"); s.add_argument("lexicon"); s.add_argument("file")
    s = sub.add_parser("listen"); s.add_argument("lexicon")
    a = p.parse_args()

    if a.cmd == "scan":
        items = scan(read(a.file))
        if a.json:
            print(json.dumps(items, ensure_ascii=False, indent=2))
            return
        for i in items:
            say = f" -> {i['say']}" if i["say"] else ""
            print(f"{i['action']:8} {i['category']:17} line {i['lines'][0]:<4} {i['text'][:60]}{say}\n{'':9}{i['why']}")
        print(f"\n{len(items)} items.")
        return

    entries = load_lexicon(a.lexicon)
    held = [e["term"] for e in entries if not e["confirmed"]]
    ready = [e for e in entries if e["confirmed"]]
    if a.cmd == "check":
        text = read(a.text) if a.text else ""
        for e in entries:
            hits = inside_words(e, text)
            if hits:
                print(f"RISK  '{e['term']}' also appears inside: {', '.join(hits)}. "
                      "Use an exporter or engine that matches whole words.")
        for t in held:
            print(f"HELD  '{t}' is not confirmed, so exports leave it out.")
        print(f"{len(ready)} ready, {len(held)} held.")
    elif a.cmd == "export":
        if held:
            print("Left out, not confirmed: " + ", ".join(held), file=sys.stderr)
        if not ready:
            sys.exit("Nothing to export: no confirmed entries.")
        out = FORMATS[a.format](ready, getattr(a, "phonemes", False))
        if a.out:
            with open(a.out, "w", encoding="utf-8") as f:
                f.write(out)
            print(f"Wrote {len(ready)} entries to {a.out}")
        else:
            print(out, end="")
    elif a.cmd == "apply":
        print(apply_lexicon(ready, read(a.file)), end="")
    elif a.cmd == "listen":
        print(listening_script(entries))


if __name__ == "__main__":
    main()
