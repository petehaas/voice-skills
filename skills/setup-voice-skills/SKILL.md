---
name: setup-voice-skills
description: Set up a project for the voice skills by writing a short VOICE.md with the callers, voice engine, framework and agreed pronunciations. Run once per project before the other voice skills.
disable-model-invocation: true
---

# Setup Voice Skills

Write one short `VOICE.md` that the other skills read, so nobody has to explain the project twice.

## 1. Look before asking

Search the project for what it already answers: dependencies (LiveKit, Pipecat, Vapi, Twilio, ElevenLabs, Cartesia, OpenAI Realtime), the system prompt, the voice or model ID, and any word-replacement code. Never copy keys or customer data into `VOICE.md`.

## 2. Ask for what's missing

Keep it to one short round, and accept "not sure":

- Who calls, and what are they trying to get done?
- Phone, web, app or device?
- What must the agent never do or say?
- Which words does it already get wrong?

## 3. Write it

Show the draft, then save it to the project root.

```markdown
# Voice

## Callers
Who they are, why they call, anything that changes how to speak to them.

## Stack
Framework, speech-to-text, model, text-to-speech engine, model and voice.
Prompt lives in: path/to/prompt

## Persona
Not set. Run persona-designer.

## Limits
What the agent must not say or do. When it hands off, and to whom.

## Pronunciations
Lexicon: pronunciations.json (not created yet)
```

Mark unknowns "not decided" rather than guessing. If the project has an `AGENTS.md` or `CLAUDE.md`, offer to add one line pointing to `VOICE.md`.

Then suggest one next skill, based on what they said hurts most.
