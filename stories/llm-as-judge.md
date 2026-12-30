# LLM-as-Judge

These are the source notes for the LLM-as-judge story. The finished story gets written from them later. For now they hold the facts, and the wording comes later.

## What Zero Trust means to John

- Nothing counts as settled truth. Not user input, not an artifact given as input, and not an AI inference.
- Someone or something made every artifact, and every maker, human or AI, makes mistakes. Assume every artifact has mistakes until a check shows it doesn't.
- The requirements or rubric an artifact gets judged against are an artifact too, and get the same distrust.
- When a judge finds a conflict, the cause is open. Any of these could be wrong:
  + The artifact under review.
  + The rubric, which may be incomplete or in error.
  + The judge, because the conflict may not exist.
- Humans and AI both tend to trust whichever source they read first and question the second. A conflict says an error exists, but not where.
- Every agent has tasks it does well and tasks it gets wrong. The more one exchange asks of an agent, the higher the odds it gets something wrong.
- The fix is to split a task into small steps an agent does well. Write each step's result to a file, judge it against a rubric, and fix errors before the next step.
- A task produces a degree of certainty, never a sure result. The zero in Zero Trust means zero.

## How the QC loop works

- John built it first in bash, then in Python as ai-cli, on his own time.
- Each step runs a fresh agent with a structured prompt. The prompt states the task and its context, goal, and success criteria. It also lists constraints and instructions.
- Each step must write an output file. Code checks the file against a JSON Schema and sends any errors back to the model until the file passes.
- The review runs once per reviewer persona, for up to 10 rounds:
  + One agent proposes changes.
  + A second agent rules on each change: accept, reject, or edit.
  + A third agent applies the accepted changes, with no creative license.
  + A fourth agent checks the diff for lost content or changed meaning. A rejected draft gets up to 2 retries.
- A schema built fresh for each round forces the second agent to rule on every change. It can't skip a change, alter its ID, or make a status move the workflow forbids.
- A rejection stands once a second review confirms it. The proposer then sees each confirmed rejection, as an example of what not to suggest.
- Each role runs at its own effort level. The proposer runs high and the judge medium. The agents that apply and check changes run low.
- The harness saves every artifact with a timestamp, so anyone can audit a run.
- One process ran 56,000 tasks. The loop has run more than 100,000 inferences in all.

## Moving the loop into Kiro

- John tried to rebuild the loop inside Kiro, first as a skill, then as a Kiro workflow.
- As a skill, it became unreliable:
  + The AI read "zero trust," assumed it knew what that meant, and skipped reading the skill. It made up the details.
  + Even after reading the skill, it sometimes thought it knew better and changed the steps.
  + AI gets overwhelmed by detail, the same as people. The loop is not simple, so the AI looked for shortcuts.
- The skill also put every detail of each review into the conversation. The context grew, and the turns after it got worse.
- John started looking for a way to take the orchestration out of the AI's hands. Then Kiro released workflows, and he tried those.
- Building the loop as a workflow was hard:
  + Workflow rules, like having to create nodes as loop targets, forced the loop into a different shape.
  + The loop ended on a sentinel string. The AI would write "I'm not outputting the sentinel string because…", and that matched anyway.
  + While testing, John saw more than one step running at once. He traced it to a bug in the workflow engine: branches took both paths, which made the orchestration unreliable.
- In John's words, building ai-cli was easier than building the same thing as a workflow.
- His plan now is an MCP server. Code does the orchestration, as in ai-cli, but inside the conversation. It calls kiro-cli in ACP mode for each inference.
- That keeps evaluation out of the main context. It also keeps the judge apart from the work it judges.

## Lessons from the move

- Don't let the model run its own loop. Code should do the orchestration, and the model should do one step at a time.
- A stop word can't see "not." John saw the same problem at RuleSpace in 1999. A model that scored one word at a time missed negation.
- Keep the judge's work out of the main conversation, both to protect the context and to keep the judge independent.

## Why one model can judge its own work

- Each agent in the loop has a different task, so their blind spots tend not to line up.
- It's the same reason an ensemble of models with different tasks beats one model.

## The fixed judge

- The QC prompts are the same for every task, except for the part that quotes the original task.
- The judge is a fixed instrument. Results compare across tasks and models, because they come from the same ruler.
- Tuning the QC prompts means tuning them across every task they have ever reviewed. That makes them hard to overfit and hard to game.
- John never ran the QC prompts on the same task twice. Every task was new, so each change to the prompts met work it wasn't tuned on.
- John told whether a prompt worked by watching runs play out in the terminal. He could read the output of each stage, notice when a stage was being pedantic, and see whether the next stage caught it.
- When a stage was pedantic and the next stage missed it, John made small tweaks to both prompts. That's how "Good enough really is good enough" got into the prompt.
- Most tweaks were meant to make a stage catch more, not less. If it still didn't catch what it should, the tweak hadn't landed.
- John built the loop for personal use, not enterprise use, so he didn't run formal regression checks.
- He designed a prompt optimization loop (not built). His hand tuning got the QC prompts good enough first. He intends to run the loop on them once it exists.

## What it could become

- John kept the audit trail for tuning prompts, not for evaluating models.
- Kept and run across more than one model, the same loop would compare models on real work.
- Add endless generated problems, and the loop becomes evaluation that never goes stale.

## Socratic questioning

- When John evaluates AI output outside his expertise, or doesn't care to do detailed analysis, he asks a series of questions that let the AI find its own mistakes.
- Past the edge of what it knows, a model gives answers that assume equivalences that don't hold. Spotting that takes knowledge. Without the ground truth, you won't know it's wrong.
- Questions focus attention. In John's words: "Questions create the box we want so desperately to think outside of."
- Answering a question is a different task from doing the work. Writing a poem is harder than answering a question about a poem. They exercise different capabilities, so a deficiency in one can be revealed by the other.
- The questions give the model a chance to spot its own mistakes, and give a starting point for any analysis. The AI can do the follow-up web queries, if they're done correctly.
- None of this guarantees correctness. Neither do human evaluations, unless the expert knows the right answer, not just the most commonly expressed one, and human evaluations cost far more.
- How John would establish ground truth in a domain he doesn't know: give the judge web access, or make judging a conversation with two parties. One AI judges the artifact. The other drives the conversation, trained to ask classes of questions that reveal whether the judge made a mistake.
- It's also how John communicates, and it's more efficient for him when it works.
- Socrates claimed not to know the answer to the big question, but he knew where each step of his questioning would lead. You don't need the truth in an unfamiliar domain to know which questions will expose a contradiction.

## What it shows an evaluation team

- Skills it shows:
  + LLM-as-judge.
  + Judge reliability.
  + Building a harness.
  + Constrained judging.
  + Hallucination detection.
- The resume bullet: "Using Socratic questions to evaluate quality even in unfamiliar domains."
- John demonstrated the questioning live while writing these bullets. Each time, the domain was one he knows. The unfamiliar-domain part rests on his account of how he works.
