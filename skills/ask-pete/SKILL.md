---
name: ask-pete
description: Ask which voice skill fits your situation. A router over the voice AI skills in this package.
disable-model-invocation: true
---

# Ask Pete

Point the person to the one skill that fits what they're stuck on, then offer to start it. If they haven't said, ask one question: "What went wrong on the last call, or what are you about to build?"

| They say | Skill |
|---|---|
| "It says that name wrong", "it spells things out" | `pronunciation-fixer` |
| "It sounds like it's reading an essay", "it talks too much" | `voice-prompt-rewriter` |
| "People don't know what to say", "they hang up at the start" | `call-opener` |
| "It keeps saying sorry, I didn't catch that", "it goes quiet" | `error-recovery` |
| "Which voice should we use?", "every reply sounds like a different person" | `persona-designer` |
| "It works when I test it, then falls apart with real people" | `awkward-callers` |
| "I'm using these skills in this project for the first time" | `setup-voice-skills` |

**Building a new agent?** Go in this order: `setup-voice-skills`, `persona-designer`, `voice-prompt-rewriter`, `call-opener`, `error-recovery`, `pronunciation-fixer`, `awkward-callers`. Persona comes first because every line written later depends on it. Awkward callers comes last because it tests all of it.

**Fixing a live agent?** Start from a real transcript, and fix the one thing that ended the most calls.

Some problems aren't in this package. For slow replies, interruptions, echo, or turn detection settings, say so and send them to their framework's docs. LiveKit publishes its own agent skills for that: https://github.com/livekit/agent-skills

Before describing a skill in detail, read its SKILL.md. The table is only for finding the way.
