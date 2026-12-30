---
name: voice-prompt-rewriter
description: Turn a chat-style system prompt into one that sounds right out loud, with short turns, one question at a time, and no lists or markdown, while keeping every rule, fact and tool intact. Use whenever someone is moving a chatbot to voice, shares a system prompt for a voice agent, IVR, phone bot or realtime model, or says their voice agent talks too much, sounds robotic, reads out bullet points, or asks three things at once.
---

# Voice Prompt Rewriter

A reader can skim, scroll back and skip. A listener can't. Rewrite the prompt for someone who hears each reply once.

If a `VOICE.md` exists in the project, read it first.

## 1. Take stock before changing anything

List what the prompt contains: facts, rules and limits, tools and when to use them, handoffs, required wording, and style. This list is the check at the end. Rewrites usually fail by quietly losing a rule, not by sounding bad.

Keep word for word: legal and consent statements, safety instructions, tool names and arguments, and anything marked as required wording. If a required statement is too long to hear in one go, flag it instead of trimming it.

## 2. Rewrite for the ear

- **Say who is speaking and that it's out loud.** "You're on a phone call. Everything you write is spoken." This one line fixes a lot of formatting.
- **One idea and one question per turn.** Two questions get one answer, and the agent rarely knows which.
- **Put the point first, the question last.** Callers start talking when they hear a question, so anything after it is lost.
- **Give a length people can feel.** "One or two short sentences, then stop" works better than a word count. Say when longer is fine, such as when the caller asks for detail.
- **Turn lists into choices.** Offer two or three at most, then "or something else". For more, ask a question that narrows it down.
- **Give example turns, not adjectives.** "Be warm and concise" changes little. Two sample exchanges change a lot. Write them as speech, with contractions.
- **Cover the spoken moments chat never had:** silence, being interrupted, mishearing, "hold on", and goodbye. A line each is enough here; `error-recovery` goes deeper.
- **Confirm what's costly to get wrong**, like names, dates and amounts. Don't confirm everything, or the call drags.
- **Fill the wait.** If a tool takes more than a moment, have the agent say what it's doing first.
- **Separate speech from tool calls.** Spoken numbers are words; tool arguments keep their normal format. Say so in the prompt, or dates start arriving at the calendar as "March fourth".

Keep the prompt short. Every extra rule competes with the others, and longer prompts can slow the first word.

## 3. Check it

Go through the list from step 1 and confirm that each item survived. Then read the sample turns aloud, or as if aloud. Cut anything you'd run out of breath on.

## Finish with

1. The full rewritten prompt, ready to paste
2. One exchange before and after, so the difference is easy to hear
3. A short list of anything removed, merged or in conflict, and why
4. Anything a prompt can't fix, such as how long the agent waits before replying. Name the kind of setting, and leave the value to their framework's docs and testing

Don't claim it performs better. Nobody has called it yet. Suggest `awkward-callers` to find out.

## Example

**Before:** "I can help with the following: **1.** Booking **2.** Rescheduling **3.** Cancellations **4.** Billing questions. Please provide your full name, date of birth and reason for calling."

**After:** "I can book, move or cancel a visit, or help with a bill. What do you need today?"
Then, once they answer: "Sure. Can I get your full name?"
