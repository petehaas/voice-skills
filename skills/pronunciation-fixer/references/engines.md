# Pronunciation support by engine

Checked against vendor docs and source in December 2026. Models change quickly, so confirm against the vendor's current page before relying on a row.

## LiveKit Agents

- `AgentSession` takes `tts_text_transforms` (Python) or `ttsTextTransforms` (Node). A built-in `text_transforms.replace({...})` swaps terms before any TTS engine sees them. Docs: https://docs.livekit.io/agents/multimodality/audio/customization/
- **It matches inside words.** In livekit-agents 1.9.7, `replace()` has no word boundaries and ignores case by default. A key of `PT` turns "option" into "ophysical therapistion". It is fine for long, distinctive terms.
- `--format livekit-python` writes a `pronounce` transform that matches whole words only, respects each entry's case setting, and handles terms split across streaming chunks. It holds back the last word or so of the stream until the match is certain.
- Passing `tts_text_transforms` replaces the default list, so keep `"filter_emoji"` and `"filter_markdown"` in it.
- Node: export `json-map` and write a whole-word replacement as a transform function.

## ElevenLabs

- Upload the `.pls` file as a pronunciation dictionary, then attach its ID to the agent or request.
- Alias rules (respellings) work across the models ElevenLabs lists. Phoneme rules (IPA) work only on some; the docs name Eleven v4, v4 Turbo, v3 and Flash v2. Other models skip phoneme rules without an error, which looks like the dictionary isn't working.
- Add separate entries for lowercase and capitalized forms. The exporter does this unless an entry is case sensitive.
- Docs: https://elevenlabs.io/docs/eleven-agents/customization/voice/pronunciation-dictionary

## Cartesia

- `--format cartesia` writes the `items` list of `text`, `pronunciation` and `case_sensitive`. Save it as a dictionary through the API or playground, then pass `pronunciation_dict_id`.
- Dictionaries need the Sonic 3 family. Ignoring case needs Sonic 3.6 or later; on earlier models add each capitalization you expect.
- Respellings use plain text, like `chop-uh-TOO-liss`. IPA uses Cartesia's own format, `<<ˈ|b|aɪ|u>>`. Put that in `cartesia_ipa` on the entry; ordinary IPA in `ipa` is not converted.
- Docs: https://docs.cartesia.ai/build-with-cartesia/capability-guides/custom-pronunciations

## Anything else

- Export `json-map` and apply it in code just before synthesis, matching whole words only.
- Many cloud engines accept SSML: `<sub alias="Mary-vill">Maryville</sub>` for a respelling, `<phoneme alphabet="ipa" ph="...">` for IPA. Check first, because an engine that doesn't support a tag may read it aloud.
- Speech-to-speech models have no separate TTS step. Put respellings in the instructions, keep the list short, and expect them to hold less reliably.
