# Personas

These are the source notes for the personas story, gathered in conversation with John. The finished story gets written from them later. For now they hold the facts, and the wording comes later.

## Setting

- John built his first rich personas more than a year before the SEC filing synthesis.

## Task

- Get work done. John wasn't trying to validate a model.
- John uses personas mostly for requirements elicitation and market validation.
- More broadly, personas let John look at a thing from perspectives other than his own.

## How John uses personas

- A persona moves the model off its default voice (the centroid), so it sees more than the default voice can.
- John asks the model for "the next obvious question." When it runs out, a new perspective gives it more to ask.
- To find perspectives, John finds experts on a topic and has them name more experts. He stops when a new expert adds little.
- The snowball is interactive. It isn't done by hand, and it isn't fully automatic.
- John has a cast of personas for the FINRA world, including the people a product manager would call the customer.
- Sofia, one of those personas, draws people out in a way the default model can't.

## Why personas work

- A persona is deliberate bias.
- Every token is considered when producing the next token. Change the leading tokens, and you change what comes next.
- Tokens with no known association to the target information have little or no influence. Tokens that do have an association get flagged by attention and materially change the probabilities.
- A persona does it by including tokens. It's that simple.
- Other ways to do the same thing:
  + One-shot or few-shot examples.
  + The Socratic Method: a series of questions that each afford only one answer leads anyone, a model included, to the obvious answer.
  + Ask a simple version of a problem first, then a harder version. Having seen the simpler one biases the model toward solving the harder one.
- It works in the other direction too. You can stack the deck and lead the model to the wrong assumptions.

## What it shows an evaluation team

- The resume bullet: "Using rich personas to create deliberate, meaningful bias to explore more of a model's latent knowledge."
- Done well, personas show who a model will serve and who it won't, before it ships.
- In evaluation, a persona only writes the prompt. The model under test never sees the persona, and its answer is checked against the truth.
- Rich personas differ from demographic backstories (Argyle et al. 2023), which are lists of survey labels that pull the model toward a group's stereotype. Each trait in a rich persona has a cause in its history, which moves the model off the group average.
- Skills it shows:
  + Capability elicitation.
  + Latent capability.
  + Red-teaming, in the other direction: stacking the deck to make the model fail.

## Working assumption

- John assumes the model knows everything he knows, and more.
- If its answer is wrong, he asked the wrong question, or the context is polluted.
- In work, it doesn't matter whether the model recalled the answer or worked it out. The output is what counts.
- To find the right question, shift left. Move attention earlier, to the moments before the question is asked:
  + What is John trying to learn?
  + Why does he need it?
  + What does he want it for?
  + What does it relate to?
- The short answer is associations. The context around the question supplies the associations that trigger recall.
- Signs of polluted context:
  + The AI makes mistake after mistake.
  + It can't echo John's own words back accurately. He says "A then B," and it echoes "B then A."
  + The mistakes get egregious, the kind no human would make.
- Causes of polluted context:
  + Size.
  + Varying levels of detail, such as stopping to address linting errors.
  + Mistakes, most of all.
  + The model loves to refer back to what it has seen. Once a mistake is in the context, the odds of it repeating the mistake go up sharply.
- Cleaning polluted context:
  + Shift the focus to asking the AI to summarize what the work has been, to find the throughline.
  + Iteratively and interactively, turn the summary into what the work is and where it stands in the process.
  + Filter out anything that won't be needed going forward.
  + Once the summary is right, compact the conversation.
  + The last thing the model sees is then right, and the pollution is compressed away.

## Persona design

- Built step by step.
- Each trait has a cause in the persona's history.
- Each persona has known blind spots and wrong beliefs.
- Rules ("do this, don't do that") don't change model behavior well. A belief with events behind it does.
- A belief with a history carries over to cases nobody wrote down.
- Building one persona takes about an hour of inference.

## Model weaknesses found

- A hard task, like fixing a file to pass a linter, makes a model drop the persona voice.
- If nothing but prompting draws out a capability, the model didn't learn when to use it.

## Philosophy

- A persona works because it changes the trigger. [Recall vs. generalization](recall-vs-generalization.md) explains why that matters.

## Plans (not built)

- The vision, and what John most wants to prove: a training set that reveals the concepts behind every word, or word pair, with none of the trivia current models are filled with. A model trained on it could be small enough to run locally and still reason and infer, as long as it's trained to look up the facts it needs.
- John has been planning the first experiment for about a year: a tiny model trained on persona-varied data for one narrow domain, coupled with an ontology, compared against one trained on the same facts written one way.
- Where it starts: the cognitive core, defined in the ontology, with the training data attached. Entities, relationships, and questions and answers about each, recording who generated which. Each one goes through Zero Trust QC.
- Done alone on John's own money, the training data would take longer than his lifetime. Prompt caching cuts the cost: put the persona and ontology context first, so most of every prompt is a shared, cached prefix.
- The first Zero Trust stage can be nearly as cheap, if its prompt is structured to share the prefix. Repeating across multiple models gives up most of the savings, in exchange for diversity.
- Personas don't all have to exist up front. Plan them, prioritize them, and process one at a time in priority order.
- Candidate prompts:
  + "In your own words, define ___."
  + "Your target audience is {name}. Here's what you know about them: {persona}. Your task is to explain a concept to them in terms they will best understand. The concept is: ___."
  + "As {persona}, what's the best metaphor you can think of to explain ___?"
- Train after each persona, and compare model capability as the corpus grows. Stop at diminishing returns. Each round resumes from the previous model, with the broader corpus.
- The model won't be taught math or coding. The point is to prove whether it generalized, and the ontology is the test: if A relates to B and B relates to C, ask about the relationship between A and C, a second-level relationship that clearly exists but isn't documented in the training corpus yet.
- The model should reason the answer out. Composing the two relationships is a System 2 function, not something it should know without reasoning.
- A three-hop version is better: give A and D, and see whether the model can find the links between them.
- Create thousands of rich personas.
- Have each one ask the question the way they would, giving thousands of entry points for triggering recall.
- Do the same for how the answer is expressed, and for the logic that gets there.
- Identifying the patterns of thinking (expensive):
  + Treat each characteristic a persona is based on as a parameter, and define all the options for each.
  + The raw combinations are astronomical. Pairwise filtering, plus dropping combinations that don't make sense, gives a manageable set of starting personas.
  + Ask each persona a broad set of questions that explore the problem space, as if it were every word in the dictionary. (How that maps to prompts is still open, but think of "In your own words, how would you explain what ___ means?") Same model, same prompt, 10 responses each.
  + If two personas give the same, or mostly the same, answers, you don't need both. They represent the same pattern.
  + Per concept, too: if 90% of personas give the same basic response to a concept (say, "beer") and a few give very different ones, that's a finding about the concept and about the personas that diverge.
  + The outliers tell you who to test with for that concept. They also produce variance in how prompts are composed and how they're answered, which can be added to the training corpus.
  + Ask every version of a question of every persona and compare the answers. That shows which biases help, which leave the response on the mode, and which bias it toward failure.
  + Once answers are proven correct, have every persona put the correct answer in its own words, for many ways of expressing it.
  + Train on every mapping of question to answer.
  + The plan isn't affordable yet. Once training data that supports generalization exists, though, smaller models might match or beat larger ones.
