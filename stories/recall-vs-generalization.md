# Recall vs. Generalization

These are the source notes for John's view of how AI recalls and how far it generalizes, gathered in conversation with John. The finished story gets written from them later. For now they hold the facts, and the wording comes later.

## Early exploration

- When AI first came out, John explored it and broke it freely just by chatting with it. He characterized it manually:
  + Ask a question Stack Overflow (or the like) can answer, and it gives a good, or at least popular, answer.
  + Ask a question the internet is silent on, and it may or may not get it right.
  + Ask a question most people get wrong, and it's likely to get it wrong too.
- It's a fancy parrot. It echoes what it has been told.
- John doesn't push a model to the edge to see what breaks. He pushes it to the edge trying to get it to do something he finds valuable.

## Beliefs

- The model memorizes. That's both its power and its problem.
- It knows things, but recall has to be triggered by something it has seen before.
- It approximates generalization by smoothing across its training data. It doesn't truly generalize.
- Even grokking fits: the model finds the real algorithm only after enough examples. It memorized the formula, and enough examples let the formula trigger.
- At its core it's System 1: fast, associative recall.
- The generalization gap is whether the model learned enough to recognize when relevant information is relevant.
- It comes down to how well the user's query matches something the model learned to associate with the facts or ideas that help it complete the task.
- Testing the generalization gap means testing whether the way a person wants to elicit a behavior is adequate to elicit it.
- What that really tests is the adequacy of the training data.
- John wants LLMs to generalize. His experience says they don't.
- Human psychology is AI psychology. AI is trained on human language, which human psychology shapes. The better a model does at its tasks, the more it has to model human psychology. So a model that is effectively a memorization trick should be expected to show the same traits.

- John's Natural Cognition Model gives a mechanistic explanation of how the operation of neurons gives rise to cognition. It's mostly psychology. Its details are confidential and stay out of these notes.

## Where it leads

- [Personas](personas.md) work because they change the trigger.
- The plan to train on thousands of rich personas follows from this view. It's in the personas story, marked not built.
- [Problem modeling](problem-modeling.md) holds John's approach to testing generalization by ruling out memorization.

## What it shows an evaluation team

- The resume bullet: "Seeing AI through the lens of psychology, because AI psychology is, by design, human psychology."
- "By design": the model is built to predict the most likely next word a human would write, so modeling human psychology is the objective itself.
- Psychology sits under most of the other bullets. No single inference is trusted because every inference is a heuristic, and heuristics fail. The personas succeeded because of it. The generalization work rests on it. The DSLs come from the same obsession with human intelligence. Even the automated thresholds come from a psychological trait: laziness.
- John wants to be challenged on this one in interviews.

## Defending the claim

- Post-training changes the objective: post-training doesn't remove the patterns pre-training embedded. Fine-tuning on data the base model didn't know harms performance. It's called a foundation model for a reason. (Support: LIMA, Zhou et al. 2023; Gekhman et al. 2024, on fine-tuning with new knowledge and hallucination.)
- Some failures have no human counterpart: that's taking it to the extreme. A model can't replicate everything human, only emulate it, since it has no body. But its success can only come from learning the patterns that shape human behavior, and that is psychology by definition.
- The model's account of its reasoning is wrong: human introspection isn't accurate either. (Support: Nisbett and Wilson, "Telling More Than We Can Know," 1977; choice blindness, Johansson and Hall, 2005.)
- To succeed at doing what we do, a model will either model us or mimic us. Either way, the outcome is the same.
