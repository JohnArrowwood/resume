# Voice Corpus: Sentences John Approved

These are sentences an agent drafted in John's voice and John approved. They
show how he says some things. Counter-examples, with the reason each one
failed, are in `voice-counter-examples.md`, in this folder.

## Approved

> I've spent 30 years watching smart people get things wrong. Which, it
> turns out, is excellent preparation for watching models do the same.

Approved as drafted.

> Models are a lot like new hires: eager, fast, and confidently wrong about
> half the time (or more). I've been onboarding both for years.

John added "(or more)." Without it, the claim was smaller than what he has
seen.

> Most AI output contains errors. Not some. Most. Which means quality
> control isn't optional.

John has said this nearly word for word. The short beats keep the reader
from hearing "most" as "a small percentage."

## From John's Automation Philosophy deck

John wrote these lines for his 2019 Automation Philosophy slide deck, in
`~/src/automation-philosophy/`. Each item is quoted as he wrote it, with
slide lines joined. Slides are terser than a letter, so a letter would put
the same thoughts in full sentences.

On himself:

- One foot on the DEV side, one on the QA side, since 1996.
- Testing is a lot like gambling . . . Most of the time, you do something
  and nothing happens, it all works as expected. Every once in a while, you
  are rewarded by finding a bug!

On people and process:

- People suck at repetitive manual processes.
- When humans are involved, mistakes will be made.
- Even brilliant people make dumb mistakes.
- Identify your assumptions and control everything about the test
  execution. Every step . . . Don't assume — ensure!

On automation:

- Automation is a great way of reducing pain. It should not be causing more
  pain than it solves.
- Automation is a tool: a means to an end, not an end unto itself.
- The library was complicated, but the tests were brain-dead-simple.
- Never give up power in return for simplicity. You can and should have
  them both!
- You build your framework once. You spend the rest of your time writing
  tests. Make the framework as complex as necessary to make the tests as
  simple as possible.
- Always capture everything you need to reproduce, diagnose, and if
  applicable, fix the failure.
- Take advantage of the compiler.

On what and how to test:

- You can't assure anything until you know the bits you tested are the bits
  released!
- Test everything, even if you only ever test it once. Because you never
  know where a severe defect will be hiding.
- Dirty test systems hide bugs.
- Sometimes it is simpler and easier to test everything than it is to try
  to figure out what to test and what to skip.
- There are times when the most efficient way of testing something is by
  pitting it against a competing implementation.
- Performance test: not as an afterthought, or as a reaction to a problem,
  but as a proactive attempt to build the best possible system.
- Test data needs to be equally usable by computers and humans.

On data, models, and metrics:

- There is a LOT of redundancy in natural data sets.
- Machine Learning Models are not intelligent. Although they are effective.
  Most of the time. The rest of the time, they fail spectacularly!
- Model training finds the shortest path to a solution. It will gladly
  cheat, if you let it.
- It's always broken. The only question is where, and how badly?
- Metrics are useful for decision making, but only when they tell the whole
  truth. When it comes to metrics, meet the need, not just the ask.
- Always make sure that value outweighs cost.

On his own mistakes:

- In hindsight, it wasn't a good idea.
- I'm still looking for the right balance.
