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

## Why one model can judge its own work

- Each agent in the loop has a different task, so their blind spots tend not to line up.
- It's the same reason an ensemble of models with different tasks beats one model.

## The fixed judge

- The QC prompts are the same for every task, except for the part that quotes the original task.
- The judge is a fixed instrument. Results compare across tasks and models, because they come from the same ruler.
- Tuning the QC prompts means tuning them across every task they have ever reviewed. That makes them hard to overfit and hard to game.

## What it could become

- John kept the audit trail for tuning prompts, not for evaluating models.
- Kept and run across more than one model, the same loop would compare models on real work.
- Add endless generated problems, and the loop becomes evaluation that never goes stale.

## What it shows an evaluation team

- Skills it shows:
  + LLM-as-judge.
  + Judge reliability.
  + Building a harness.
  + Constrained judging.
