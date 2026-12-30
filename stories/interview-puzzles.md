# Interview Puzzles

These are the source notes for the interview puzzles story, gathered in conversation with John. The finished story gets written from them later. For now they hold the facts, and the wording comes later.

## The tool

- Code lives in `~/src/sdet-interview-puzzles/`. Each puzzle has its own folder (such as anagrams and dedup) that plugs into a shared interface in `ui/`.
- The candidate writes test cases first. The tool checks each test against John's reference solution and rejects a test whose expected output is wrong.
- The tool maps each accepted test to the acceptance criteria it covers.
- Some criteria are hidden. A hidden criterion appears only once a candidate's test covers it. The counter shows covered, identified, and total, so the candidate knows more exist without knowing what they are.
- When the candidate runs their code, the tool tests it against every criterion's example, hidden ones included. A failure shows a hint that explains the criterion.
- Once the code passes every criterion, the tool runs 100 randomly generated test cases, to catch code written to the examples.
- Performance analysis runs once the basic "cat" cases work.

## What the puzzles measure

- Whether a candidate has the skills and tendencies, not the knowledge, that make a good software engineer.
- Through the interaction, personality too.
- Can they code? Can they test? Can they translate requirements into tests and code? Do they think in terms of boundary conditions, error conditions, and the like?
- The puzzles are a simple way of forcing someone to reveal their skills.
- They test knowledge too. The Unicode test case is a knowledge probe.
- Nobody can pass on knowledge alone. The rules are varied, so a candidate who has seen the standard solution will probably get it wrong.
- Candidates who reach the end face a performance comparison. "Great, you knew AN answer. Now why is mine faster than yours?"

## The anagram puzzle

- The user story: a content moderator wants to detect anagrams used to hide messages that coordinate illegal activity.
- The problem changes rules from the textbook version:
  + A string isn't an anagram of itself. "cat" isn't an anagram of "cat."
  + Meaningful spaces matter, and extraneous spaces don't.
  + Case matters.
  + The function compares characters, not bytes, and doesn't do Unicode normalization.
- The problem definition states the changed rules.
- Another rule that throws people off: "dogs cat" and "dog scat" are anagrams, even though "cat" isn't an anagram of "cat." Only the space moved, and that counts as rearranging.
- Each rule like this exists to identify an assumption and trap it.
- It has 24 acceptance criteria. Candidates see 7 at the start. The other 17 stay hidden until a test covers them.

## Results

- Most of the time, a candidate's first solution failed the identical-string case.
- John gave the puzzle to Claude and ChatGPT on the page itself. They did about as well as a human, for the most part. Like a human, they didn't produce the optimal solution.
- John thinks Claude and ChatGPT also failed the identical-string rule on their first try, but he doesn't remember for sure.

## Structural variation

- A thousand more single-word anagrams would never catch the whitespace shortcut. Only a change to the problem's structure does.
- The changed rules force a candidate who recognizes the textbook problem to modify the standard solution.
- John watches the code as the candidate writes it. When he sees a candidate make an assumption, he says nothing. The interface tells them the code doesn't meet every requirement.
- The friction shows what a score can't. Do they go slow to get it right the first time, or work iteratively? How do they react to friction or surprise? Do they understand their code, or are they regurgitating? With the textbook rules, he'd have seen probably none of that.
- On the original problem, a shortcut produces the right output. The gap between expectation and reality is still there, but invisible. A novel variation makes it visible.
- The same idea in models: a network learns a shortcut by default, and a term that detects and penalizes the shortcut forces it to a better solution. John read this in an image super-resolution paper.
- With his own workflows, John read the reasoning chains in the terminal, looking for mistakes. He worked out what in the prompt made each mistake possible, then closed the door on that kind of reasoning error. The chains showed which assumptions led the model astray.
- Zero Trust lets the AI flag the assumptions he couldn't predict. A judge that sees only the output, not the reasoning chain, isn't swayed by a faulty chain of thought, and has a chance of not repeating the error.
- The resume bullet: "Varying problems in novel ways to expose flaws that are invisible on the original."
- Skills it shows:
  + Structural variation.
  + Process evaluation.
  + Shortcut learning and reward hacking. The 100 random tests catch code written to pass the examples.

## Beyond interviews

- The approach behind these puzzles, applied to testing models, is in [problem modeling](problem-modeling.md).
