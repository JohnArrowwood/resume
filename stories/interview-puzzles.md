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

## Applying it to a model (John's approach, not yet built)

- Build a model of the problem itself: its components, and the relationships between them that have to be understood.
- Use AI to help come up with variations of every component and parameter, so the problem can be presented in a wide array of variations.
- Find variations that take two steps to recognize, where the first step transforms the problem into the familiar pattern.
- Have AI produce a vast array of examples, each written by one of hundreds or thousands of rich personas, so the language varies.
- Those are the happy-path versions. Then add variations with extraneous information, with necessary information omitted, and so on.
- See what the model makes of all of them.
- If the model generalized well, it should still mostly solve the two-step versions and the versions with extraneous information.
- If it solves only some percentage of the variants, the training data is inadequate. John would offer to help fill the gaps.
- A fixed set of prompts compares versions of a model. Varying the prompts tests whether one model generalized.
- Either way, run each prompt N times. A model can give more than one answer to the same prompt, and byte-for-byte identical prompts can yield different responses.
- To see what the model can do, compare the many variations and identify the outliers.
- Generating the test prompts:
  + Deterministic code varies the parameters, the same way John generates exhaustive test matrices.
  + A workflow feeds each parameter set to an AI, which extrapolates and writes a document that is the prompt.
  + QC makes sure the prompts aren't formulaic.
  + Then the prompts are evaluated.
  + Writing a problem and solving it are two different tasks, and the model's hand is held during problem definition. So gaps shared by the generator and the model under test matter less.
- John has generated exhaustive test matrices with deterministic code many times. One case was at Iovation in 2006: more than half a dozen parameters with several options each, and a script that produced 595 test cases with the code to run them.
- Analyzing an error once it's found:
  + A model produced an output. A second model said it was a mistake. A third said the reasoning was sound and it is a mistake. John reads it and confirms.
  + Repeat the same prompt many times to find how often it fails. Produce variations and see how often those fail. This is stochastic search, the Monte Carlo method, to isolate the error.
  + Once the size and scope are known, model the problem and try variations of it, to find what it takes to make the model fail.
  + Then produce examples that make the failure less likely, and give them as feedback so the problem can be fixed.
  + John isn't sure whether that last step oversteps the role.
- The parts are built elsewhere: assumption traps in the interview puzzles, structured synthesis in the SEC filings, and rich personas.

## Philosophy

- Benchmark scores are like standardized tests, and they share the flaws of standardized tests.
- Some schools teach to the test, so they get higher scores. They produce people who take tests well, but that doesn't prepare them for life.
- What a lab believes about its benchmark scores depends on who you ask. The PR people see bragging rights. The technologists assume the scores measure capability objectively. Hopefully they know, deep down, that it's a farce.
- If a score improved because of training data that helped on the benchmark but didn't help the model generalize, nothing was really gained.
- The purpose of a benchmark is to measure generalization. It becomes a farce once its problems leak into training, because then it measures recall.
- A test that proves generalization uses unique examples and more than one version of each kind of problem.
- The obstacle is cost. Coming up with problems is expensive. John works on the assumption that AI help can bring that cost down.
- Designing problems is the expensive part, as with a textbook. Each problem has to test a specific concept with a verifiable answer. A model of the problem puts the expertise in once, and AI can generate variations within it.
- John hasn't proven that works with AI. He has proven the idea with deterministic code, in exhaustive test matrix generation.

## What it shows an evaluation team

- The resume bullet: "Modeling a problem domain to test generalization by ruling out memorization."
- Each variation is unique, so the model can't have memorized it. If the model passes, memorization doesn't explain the result.
- The skill applies to software, people, and models. Software that's correct for every input generalizes, in the spirit of the word.
- Skills it shows:
  + Generalization gap.
  + Testing generalization.
  + Test generation.
  + Adversarial items.
  + Resisting gaming.
