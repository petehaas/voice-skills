---
name: pronunciation-fixer
description: Find and fix words, names, numbers, medicines, dates and abbreviations that text-to-speech gets wrong, and export a pronunciation dictionary for LiveKit, ElevenLabs, Cartesia or any engine that takes a word map. Use whenever someone says their voice agent mispronounces, mangles or spells out something, asks for a pronunciation dictionary or lexicon, shares an IVR, call or voiceover script to be read aloud by TTS, or asks how to make an agent say a name, place or number properly.
---

# Pronunciation Fixer

Find what the voice will get wrong, agree on how it should sound, and put the fix where it will actually run.

If a `VOICE.md` exists in the project, read it first for the engine, framework, users and agreed pronunciations.

## 1. Work out where the text comes from

The fix belongs in a different place for each source. Fixing only the prompt is the usual reason a word keeps coming back wrong.

| Source | Where the fix goes |
|---|---|
| Fixed text (greetings, scripts, voiceover) | Rewrite the text |
| Words the model writes live | A prompt rule for numbers and dates, plus a dictionary for names |
| Runtime values (`{first_name}`, balances, appointment times) | Format the value in code before it reaches the prompt or the voice |

## 2. Scan

The script needs only Python 3 and stays on this machine:

```
python3 scripts/say_it_right.py scan script.txt
```

It sorts findings into three groups:

- **confirm**: a wrong guess could mislead someone, such as a dose, medicine, ID, or a date like 3/4. Ask.
- **fix**: safe to write out in words.
- **listen**: names, initials, brands and words with two readings. Decide by ear.

The script knows patterns, not meaning. Read the text yourself as well, for names at the start of a sentence, foreign words, homographs in context, and anything the user already said is wrong. In a system prompt, ignore findings in instructions the caller never hears.

Without Python, do the same pass by hand using `references/spoken-forms.md`.

## 3. Agree on the sound

- **Names and places belong to people.** Ask for the pronunciation rather than assuming. Many have a local form and an outside form: Maryville, Tennessee is "MAIR-ee-vil" to some and "MUR-vul" to many locals. Both are right somewhere, so ask which one the agent's callers expect.
- **Never guess a medicine or change a dose.** Get the pronunciation from the label or a clinician. Keep the number and unit exactly as the source has them. Mark the entry `"confirmed": false` until someone checks it, and exports will leave it out.
- **Prefer a respelling to phonetic symbols** (`Mary-vill`, `Live Kit`, `S M S`). Respellings work on nearly every engine and anyone on the team can fix them. Use IPA only where the engine and model support it and the respelling failed.

Ask only about items you can't settle, in one short list.

## 4. Write the lexicon

Save `pronunciations.json` in the project. It is the one source; every engine's file is generated from it.

```json
[
  {"term": "Maryville", "say": "Mary-vill", "ipa": "ˈmɛɹiˌvɪl", "note": "Owner's choice; locals also say MUR-vul"},
  {"term": "SMS", "say": "S M S", "case_sensitive": true},
  {"term": "donepezil", "say": "TO CONFIRM", "confirmed": false}
]
```

`term` and `say` are required. Set `case_sensitive` for initials that are also words, such as US and us. Keep numbers, dates and money out of the lexicon; rules handle those better than a list.

## 5. Check and export

```
python3 scripts/say_it_right.py check pronunciations.json --text script.txt
python3 scripts/say_it_right.py export pronunciations.json --format livekit-python -o pronunciations.py
```

Formats: `livekit-python`, `elevenlabs-pls` (add `--phonemes` to use IPA), `cartesia`, `json-map`. Read `references/engines.md` before choosing: which models accept what differs, and some matching rules bite.

Take RISK lines from `check` seriously. A plain find-and-replace on `PT` also rewrites the middle of "option".

## 6. Hear it

Reading a respelling is not testing it. Generate sentences to play through the exact voice and model in production:

```
python3 scripts/say_it_right.py listen pronunciations.json
```

You can't hear the audio, so don't say a pronunciation works. Say it is ready to listen to, ask which ones still sound wrong, and adjust those. Common next tries: change the hyphen to a space, change the vowel spelling, drop the capitals.

## Finish with

1. The corrected text, if there was fixed text
2. `pronunciations.json` and the exported file, with the line of code that loads it
3. What still needs a person: unconfirmed entries, and values to format in code
