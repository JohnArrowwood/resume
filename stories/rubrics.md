# Rubrics

These are the source notes for the rubrics story, gathered in conversation with John. The finished story gets written from them later. For now they hold the facts, and the wording comes later.

## Setting

- FINRA, 2025 to 2026.
- John uses AI almost every day, at least any day he is home.
- John was getting more and more frustrated with the low quality of AI responses.
- AI judges gave different verdicts on the same work, and they missed real problems.

## Problem

- AI makes mistakes. To prove it, ask the AI to check its own output.
- To catch those mistakes, John had to walk the AI through checking its own output, by hand, every time.

## First solution: automate the check

- John built the Zero Trust QC loop, first in bash, then in Python as ai-cli. [The LLM-as-judge story](llm-as-judge.md) tells how it works.
- The reviewers judged the output against the original task and a general guidance prompt.
- That was not enough. Nothing made sure every failure mode got caught. The reviewer had a vibe to go on and nothing more.

## Second solution: rubrics

- "A rubric gives the AI more than a vibe."
- A rubric is a set of pass/fail criteria for one kind of artifact.
- Every rule in a rubric is a failure John already caught, written down so it gets caught every time.
- Each rule (atom) states the harm and the benefit, the rule, and its tests.
- The tests use fixed keywords: REJECT IF, REJECT UNLESS, and ALLOW IF.
- A DEFENDS list names the failure modes the rule catches.
- Each rubric comes with a JSON Schema that matches its atoms one to one. The schema makes the judge rule on every atom.

## The failure-mode catalog

- John had AI search the web for every study of AI failure modes it could find.
- The result is `coding-standards/rubric/ai-failure-modes.md`.
- It lists about 46 failure modes. They fall in four groups:
  + Reasoning.
  + Doing the task.
  + Communication.
  + Writing specifications.
- Each mode records its root cause and how to detect, prevent, and resolve it.
- A rubric should hold at least one rule per failure mode, so none goes undetected.

## The rubric of rubrics

- A rubric is an artifact, so it needs a rubric. The rubric of rubrics judges itself.
- Judges agree by design, not by measuring after the fact. The rubric of rubrics demands these:
  + One test vocabulary.
  + Wording with one reading.
  + Tests that point at the artifact, not an impression.
  + One condition per rule.
  + A rule says MUST when the rubric lists every exception.
  + No criteria that measure a stand-in for the goal.
  + Every relevant failure mode claimed by a rule that catches it.

## Having AI write rubrics (paused)

- The goal: AI researches and writes a rubric that passes, without needing John.
- John split the writing process into the smallest steps he could. A panel of reviewer personas reviews each draft.
- The first target was the rubric of rubrics itself. It took 14 costly rounds and days of inference.
- Each round got closer, but the amount of work it took is the problem.
- The cause is the sheer volume of information to capture. Once the process reaches the writing step, the writing still has issues, and it loops again and again to fix them.
- The S-1 work had a way to make it simpler. This does not, because a rubric's wording is its content.
- Review findings are pedantic. A judge asked to find issues always finds something, so the loop would probably never end.
- When an AI says "I see an issue," there has to be a rubric to judge that finding against. Fighting pedantry is the whole reason for the rubric.
- John stopped it when he left FINRA, because the priority is getting work.

## Lesson

- The rubric of rubrics is the hard one, because nothing sits above it.
- Once John finishes it, he can build on it. Every later rubric gets written against a fixed standard. The first rubric pays the cost.

## What it shows an evaluation team

- Skills it shows:
  + Rubric design.
  + Judge reliability.
  + Meta-evaluation.
- Two model weaknesses, found by pushing a model to its limit:
  + It can't yet write rules exact enough to read one way.
  + Its judges report false positives (pedantry), which keep a review loop from ending.
