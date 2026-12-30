---
name: call-opener
description: Write the first thirty seconds of a voice agent call, so people know it's an AI, what it can do, and that they can just talk. Covers inbound, outbound, returning callers and callers who jump in early. Use when someone is writing a greeting or welcome message for a voice agent or IVR, or says callers hang up early, go silent, press zero, or don't know what to say.
---

# Call Opener

The opening has one job: get the caller to say something useful. Most greetings do everything else first.

If a `VOICE.md` exists in the project, read it first.

## What has to be in it

1. **Who this is**, including that it's an AI, in plain words. People who find out later feel tricked.
2. **What it can do**, as two or three real examples instead of "how can I help you?"
3. **One easy question**, at the very end.

Aim for two or three short sentences. If it takes more than about ten seconds to say, cut it. "You can interrupt me any time" is worth including only if interrupting really works.

Required statements, such as recording or consent, keep their exact wording and place. The rules depend on location and industry, so flag them for whoever handles legal. Don't write one from memory.

## Write these versions

- **First-time caller**
- **Returning caller**: shorter. Don't make people sit through the introduction again.
- **Caller who talks over it**: stop, answer them, and drop the rest.
- **Silence after the question**: one gentle, more specific nudge, not the same line again.

For an **outbound** call, add who is calling, why, and "is now a good time?" with an easy way out. Don't mention anything private until the right person has confirmed who they are, and never leave it on voicemail.

## Example

**Before:** "Thank you for calling Lakeside Dental. Your call is important to us. Please listen carefully, as our options have changed. I am your virtual assistant and I can help with a variety of requests. How may I help you today?"

**After:** "Hi, this is Lakeside Dental's AI assistant. I can book a visit, change one, or answer a quick question. What do you need?"

**After silence:** "If you're calling about an appointment, just tell me the day you had in mind."

## Finish with

The versions above, ready to paste, plus a note on where each belongs, such as a fixed greeting or a prompt rule. Fixed greetings can be written out exactly, so run them through `pronunciation-fixer`.
