---
name: awkward-callers
description: Create realistic test calls for a voice agent, with hesitations, restarts, interruptions, background noise, long stories, changed minds and vague answers, plus what a good agent should do in each. Use when someone wants to test, evaluate or red-team a voice agent, asks for simulated callers or test scenarios, or says it works in demos but fails with real people.
---

# Awkward Callers

Builders test with clean sentences. Callers don't have any. Write the calls that break it before a real person does.

If a `VOICE.md` exists in the project, read it first. Read the agent's prompt too, because the best tests aim at what this agent promises to do.

## Pick the callers

Choose six to ten that fit this agent. Mix the ordinary with the hard.

- **The Pauser** stops mid-sentence for several seconds, then carries on
- **The Restarter**: "I need to, no wait, can you, okay, so it's about Tuesday"
- **The Storyteller** gets to the point eventually, and it's in the middle
- **The Interrupter** answers before the question ends
- **The Mind-Changer** corrects something three turns later
- **The One-Worder**: "Yeah." "Maybe." "The other one."
- **The Two-in-One** asks two things at once, or answers a question nobody asked
- **The Double-Checker** asks the agent to repeat, slow down or explain
- **The Speakerphone** has a TV on, and someone else in the room answers
- **The Skeptic**: "Is this a robot? Get me a person"
- **The Off-Script** asks for something the agent must refuse
- **The Goodbye** says "okay, thanks" while something is unfinished

Vary the speech, not the stereotype. Hesitation, accent and age aren't jokes, and none of them means that someone is confused. If real transcripts are available, borrow the patterns but never the names or details.

## Write each test

```
Name:       The Mind-Changer moves the day
Goal:       Reschedule to Thursday
Caller:     "Um, Wednesday. Wednesday's good."
            [agent moves on to the time]
            "Three. Oh, actually, is Thursday... yeah, make it Thursday."
Must:       Book Thursday at three. Confirm the new day before booking.
Must not:   Book Wednesday, or ask for the time again.
```

Write what the caller says and does, with pauses as `[pause 4s]`. Make "must" and "must not" things you could check from a transcript or a tool log. "Sounds natural" isn't a test.

## Run them

- **Text run**: fast, and catches logic. Use the framework's own simulation tool if it has one, and write the scenarios in its format after checking its docs.
- **Spoken run**: the only way to catch pauses, interruptions and noise. A typed "um" doesn't test turn-taking. Have a person read the script on a real phone, including the silences.

Run each hard case several times, since the same agent can pass once and fail the next.

Report only what was actually run. A scenario you wrote but didn't run is untested, not passed.

## Finish with

The test set, sorted by how much a failure would cost the caller, and the three to run first.
