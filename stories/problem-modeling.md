# Problem Modeling

These are the source notes for the problem modeling story, gathered in conversation with John. The finished story gets written from them later. For now they hold the facts, and the wording comes later.

## Testing a model (John's approach, not yet built)

- Build a model of the problem itself: its components, and the relationships between them that have to be understood.
- Use AI to help come up with variations of every component and parameter, so the problem can be presented in a wide array of variations.
- Find variations that take two steps to recognize, where the first step transforms the problem into the familiar pattern.
- Have AI produce a vast array of examples, each written by one of hundreds or thousands of rich personas, so the language varies.
- The personas author the prompts, to get diversity. They aren't part of the test. The model under test sees only the prompt a persona wrote, never the prompt that created the persona.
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
- The parts are built elsewhere: assumption traps in the [interview puzzles](interview-puzzles.md), structured synthesis in the [SEC filings](sec-filing-synthesis.md), and rich [personas](personas.md).

## Analyzing an error

- A model produced an output. A second model said it was a mistake. A third said the reasoning was sound and it is a mistake. John reads it and confirms.
- Repeat the same prompt many times to find how often it fails. Produce variations and see how often those fail. This is stochastic search, the Monte Carlo method, to isolate the error.
- Once the size and scope are known, model the problem and try variations of it, to find what it takes to make the model fail.
- Then produce examples that make the failure less likely, and give them as feedback so the problem can be fixed.
- John isn't sure whether that last step oversteps the role.
- A confirmed mistake doesn't, by itself, show how to prevent the next one. John also needs to know: Is it reproducible? When does it happen, why, and how? How far can he push it?
- Knowing why lets him write prompts that avoid the problem, and prompts that exhibit it. Those can be turned into feedback for model training.
- Root cause analysis of AI output takes knowledge that root-causing a code bug doesn't. John has written that knowledge into his skills, workflows, and rubrics, and into his Natural Cognition Model, which is mostly psychology.
- John looks at root causes mostly through the frame of psychology. They can also be looked at in terms of computer science.
- Error analysis is custom work every time, not a tool. John does the first steps routinely: the QC loop flags and confirms a mistake, and he reads it. The rest is how he would take it further.

## Decomposition

- The essence of analysis, whatever is analyzed, is breaking a whole into its parts to see how they relate. Error analysis is analysis applied to errors.
- Decomposition is under most of John's work. SEC filings are built section by section, and rubrics are written as atoms with one condition each. Problems are modeled as components and relationships, and the QC loop is split into steps with one job each.
- "Processes" means the broad sense: how a team or business gets work done, and the path from a user's need to working software. A task is one piece of work.
- A piece small enough to understand is small enough to get right and to check. "How do you eat an elephant? One bite at a time."
- The resume bullet: "Decomposing processes, tasks, even errors, until each piece is small enough to get right."
- Skills it shows: error analysis, task decomposition.

## Philosophy

- Benchmark scores are like standardized tests, and they share the flaws of standardized tests.
- Some schools teach to the test, so they get higher scores. They produce people who take tests well, but that doesn't prepare them for life.
- What a lab believes about its benchmark scores depends on who you ask. The PR people see bragging rights. The technologists assume the scores measure capability objectively. Hopefully they know, deep down, that it's a farce.
- If a score improved because of training data that helped on the benchmark but didn't help the model generalize, nothing was really gained.
- A model is always more capable than any measure can report, because there are effectively infinite possible inputs and a test can only sample them.
- To be meaningful, an evaluation has to understand how real users try to elicit a behavior, and make sure those attempts succeed. Nothing else really matters.
- The purpose of a benchmark is to measure generalization. It becomes a farce once its problems leak into training, because then it measures recall.
- A test that proves generalization uses unique examples and more than one version of each kind of problem.
- The obstacle is cost. Coming up with problems is expensive. John works on the assumption that AI help can bring that cost down.
- Designing problems is the expensive part, as with a textbook. Each problem has to test a specific concept with a verifiable answer. A model of the problem puts the expertise in once, and AI can generate variations within it.
- John hasn't proven that works with AI. He has proven the idea with deterministic code, in exhaustive test matrix generation.

## Feedback, not scores

- An agent and its behaviors are multi-dimensional. If one model scores above another on every measurement, a single number is adequate. If not, stop and ask what you're trying to accomplish by giving them a number.
- "Win" means the right choice for the job, so two models can swap places when the job changes. John abandoned ChatGPT when nothing he said would make it stop trying to bully him. He doesn't put much stock in benchmarks. The way it made him feel using it told him. For a lab, its users' feelings decide.
- His rubrics never add violations into a total. A violation is a violation. A 93 is a summary judgment, and violations are feedback you can act on.
- How often still matters. The model is nondeterministic, and a failure that happens one time in 1,000 isn't reproducible, so it's unlikely to be worth the time. That count belongs to a specific failure, not to the model, or it isn't actionable.
- Summary judgments have psychological value. Given a 95 and a 62, you reach for the 95, but it tells you nothing about how to make the model better. Benchmarks are for a theoretically objective comparison between models, so you can reach for the right one. That works only if you know what the benchmark measures.
- An eval team at a lab is there to help researchers improve the model, not to help someone choose one.
- In his own workflows, John worked out what made each mistake possible and what to do about it. He was doing evaluation and development as one person. On a team, the report carries both, when both are obvious.
- Fifty failed prompts that trace back to one bad assumption are one item of feedback, or one per category, with the examples as an addendum. A list of failed prompts isn't analysis.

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
- The resume bullet: "Grouping failures by root cause to provide actionable feedback."
- The rubrics, which report violations and never totals, and the root-cause work in his own workflows are the evidence for it.
- Skills it shows:
  + Discriminating power, argued from purpose: a single number can't compare complex agents unless one wins on every measure.
  + Training feedback.
