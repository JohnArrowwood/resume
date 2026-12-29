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

- The model memorizes. That's both its power and its problem.
- It knows things, but recall has to be triggered by something it has seen before.
- It approximates generalization by smoothing across its training data. It doesn't truly generalize.
- At its core it's System 1: fast, associative recall.
- The generalization gap is whether the model learned enough to recognize when relevant information is relevant.
- It comes down to how well the user's query matches something the model learned to associate with the facts or ideas that help it complete the task.
- Testing the generalization gap means testing whether the way a person wants to elicit a behavior is adequate to elicit it.
- What that really tests is the adequacy of the training data.
- A persona works because it changes the trigger.
- John wants LLMs to generalize. His experience says they don't.
- When AI first came out, John explored it and broke it freely just by chatting with it. He characterized it manually:
  + Ask a question Stack Overflow (or the like) can answer, and it gives a good, or at least popular, answer.
  + Ask a question the internet is silent on, and it may or may not get it right.
  + Ask a question most people get wrong, and it's likely to get it wrong too.
- It's a fancy parrot. It echoes what it has been told.
- John doesn't push a model to the edge to see what breaks. He pushes it to the edge trying to get it to do something he finds valuable.

## Plans (not built)

- Create thousands of rich personas.
- Have each one ask the question the way they would, giving thousands of entry points for triggering recall.
- Do the same for how the answer is expressed, and for the logic that gets there.
