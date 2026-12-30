# Voice Skills

**Agent skills for building voice AI that holds up on real calls.**

I'm Pete Haas. I build voice agents for older adults, and they taught me that a good demo and a good call are different things. People pause. They change their minds. They have the TV on. And the voice says their town's name wrong.

These are small skills for the parts of voice AI that happen between the caller and the code: what the agent says, how it says it, and what it does when the call goes sideways. Use one or use them all. They work in any coding agent that reads the Agent Skills format.

They don't cover the plumbing. For building and deploying agents on LiveKit, use [LiveKit's own skills](https://github.com/livekit/agent-skills) alongside these.

## Install

Pick one way per agent. Installing twice gives you every skill twice.

**Claude Code**

```bash
claude plugin marketplace add petehaas/voice-skills
claude plugin install petehaas-voice-skills@petehaas
```

**Codex, Cursor and others**

```bash
npx skills add petehaas/voice-skills
```

Then run `/setup-voice-skills` once in your project. It writes a short `VOICE.md` that the other skills read. Not sure where to start? Run `/ask-pete`.

## What goes wrong, and what fixes it

### It sounds like it's reading an essay

Chat prompts make chat answers: lists, headings, three questions at once. A listener can't scroll back.

[`voice-prompt-rewriter`](./skills/voice-prompt-rewriter/SKILL.md) rewrites the prompt for the ear and checks that no rule, fact or tool got lost.

### It says the name wrong

Take Maryville, Tennessee. Some people say "Mary-ville", many locals say "Murr-vul", and your voice will pick one without asking.

[`pronunciation-fixer`](./skills/pronunciation-fixer/SKILL.md) scans your script, asks about the words only a person can settle, and exports one word list to LiveKit, ElevenLabs, Cartesia or plain JSON. It also catches a nasty one: a simple find-and-replace on "PT" rewrites the middle of "option".

### People hang up in the first ten seconds

[`call-opener`](./skills/call-opener/SKILL.md) writes an opening that says who's talking, what it can do, and asks one easy question.

### "Sorry, I didn't catch that." Again.

[`error-recovery`](./skills/error-recovery/SKILL.md) plans what the agent says when it mishears, waits, fails or hands off, so each try makes the next answer easier.

### Every reply sounds like a different person

[`persona-designer`](./skills/persona-designer/SKILL.md) turns "warm but professional" into lines you can hear and a brief for choosing the voice.

### It worked in the demo

[`awkward-callers`](./skills/awkward-callers/SKILL.md) writes test calls with pauses, restarts, interruptions and changed minds, and says what the agent must and must not do in each.

## All the skills

| Skill | How it starts | What it does |
|---|---|---|
| `ask-pete` | You run it | Points you to the right skill |
| `setup-voice-skills` | You run it | Writes `VOICE.md` for your project |
| `persona-designer` | On its own or by name | Decides who the agent sounds like |
| `voice-prompt-rewriter` | On its own or by name | Makes a prompt work out loud |
| `call-opener` | On its own or by name | Writes the first thirty seconds |
| `error-recovery` | On its own or by name | Plans for when things go wrong |
| `pronunciation-fixer` | On its own or by name | Fixes what the voice gets wrong |
| `awkward-callers` | On its own or by name | Tests it on realistic callers |

## Coming next

- **Older adult voice review**: checks pacing, pauses, confirmations and recovery for older callers
- **Transcript critic**: finds where the agent talked too long, cut in, or missed confusion
- **Talk control picker**: hold to talk, tap to talk, or open mic

## What it runs

One Python script, `say_it_right.py`, using only the standard library. It reads and writes files you point it at. It makes no network calls, collects nothing, and needs no keys. Everything else is plain instructions you can read.

It can't hear audio. It gets a word ready for you to listen to, and you decide if it's right. Have a clinician or the label settle how medicines are said, and never let a rewrite change a dose.

## Contributing

Found a word your voice always gets wrong, or a caller type I missed? [Open an issue](https://github.com/petehaas/voice-skills/issues). Leave out real names, recordings and anything private.

More on voice design at [conversationcurve.com](https://conversationcurve.com) and [YouTube](https://youtube.com/@phaas71).

MIT license.
