---
name: error-recovery
description: Write what a voice agent says when things go wrong, including mishearing, silence, interruptions, slow or failed tools, requests it can't handle, and handing off to a person. Use when someone's voice agent repeats "sorry, I didn't catch that", loops, goes quiet, gives up too soon, or needs fallback, reprompt, no-input, no-match or escalation wording.
---

# Error Recovery

Every call goes wrong somewhere. Callers forgive the mistake. They don't forgive hearing the same sentence three times.

If a `VOICE.md` exists in the project, read it first.

## The pattern

Each try should make the next answer easier:

1. **First miss: ask again, shorter.** "Sorry, which day?"
2. **Second miss: change the question.** Offer a choice or an example. "Is it this week or next week?"
3. **Third miss: change the route.** Another way to answer, a person, or a clear next step. Never a fourth try at the same thing.

Say which part you got. "I have Tuesday. What time?" keeps the caller's effort; "I didn't understand" throws it away. Take the blame lightly, once. Repeated apologies sound worse than the error.

## Cover each of these

| What happened | What the agent does |
|---|---|
| Heard nothing | Wait longer than feels natural, then nudge. They may be thinking or finding a card |
| Heard noise or half a sentence | Repeat the part it got and ask for the rest |
| Heard it but isn't sure | Check the risky part: "Fifteen, one five?" |
| Caller interrupts | Stop at once and deal with what they said |
| Caller says "hold on" | Go quiet. Don't prompt until they're back, or a long time has passed |
| A tool is slow | Say what's happening, once |
| A tool failed | Say what did and didn't happen. Never imply that something was booked, sent or paid if it wasn't |
| Asked for something it can't do | Say so in one sentence, then offer what it can do |
| Caller is upset | Name the problem, not their feelings. Then act |
| Handing off | Say who's next and what they'll already know |
| Nobody is available to take over | Say so, and give a real next step |
| Someone may be in danger | Follow the team's own emergency instructions exactly. If there are none, stop and tell the team that they need them before launch |

## Write it

Give two or three wordings for each case that fits this agent, in its persona, because identical wording is what makes an agent sound stuck. Keep each under about fifteen words. Skip cases that can't happen.

Then say how each one is triggered. Silence timers and failed tools usually need code. Mishearing and refusals can sit in the prompt. A recovery line that nothing triggers is decoration.

## Finish with

1. A table of case, first try, second try, and way out
2. The prompt rules, ready to paste
3. The cases that need code, with what should trigger them
4. Three to try by hand: stay silent, mumble, and unplug a tool
