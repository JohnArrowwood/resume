I use AI every day.  
For work.  
For personal projects.  
And I regularly encounter every failure mode that is reported in the literature.  
As a result, I have _zero_ trust in unchecked AI output.  

How does one get work they can trust out of tools they don't trust?  
One common solution is the basic review loop.
But then you are trusting the reviewer.
Why should the reviewer get special consideration?

Since I don't trust _any_ single AI inference, I built what I call the **Zero Trust** quality control loop.
It is a workflow with a Generator, Reviewer, Approver, and Editor.  
Each step in the workflow has a carefully controlled context window that grows as the work proceeds through the workflow.
No inference is accepted as authoritative without it being confirmed by the next step in the workflow (hence, zero trust).
That includes a rejection of a proposed edit.
Even the decision to accept the artifact as complete and ready to use requires two consecutive Reviewers to judge it so.
In this way, trust is earned.

And it's not just a hypothetical solution.
I built it.
I tested it.
I watched the AI argue with itself.
I've seen the Approver judge the Reviewer as having misjudged or been pedantic.
I've watched the second Approver say the same about the first, forcing a third reviewer.
Most importantly, I have seen the impact on quality.
It works.
The end result, when manually reviewed, is consistently significantly better than the original.
It works so well that I have used it on hundreds of thousands of individual AI inferences.
And the beauty is, it provides its own evidence:  
If you track how often the final artifact is different than the original artifact, you have your failure rate for the original model/prompt.
The same can be applied to every step in the loop.

And that's just one of the many techniques I have developed for getting quality work out of AI in the last couple of years.
Others include:

- **rich personas** -- deliberately bias the model and get it off the mode (the 'most likely' output, the smoothed/averaged/generic answer)
- **AI-to-AI-interactions** -- letting one AI interview another to extract latent knowledge -- another way of getting the model off the mode
- **evaluation rubrics** -- built against a failure-mode catalog so there is no relying on a model's inconsistent idea of quality
- **hooks, scripts and MCP servers** -- enforce quality at every turn, and get repeatable results whenever traditional code is better suited to the task at hand
- **task decomposition** -- applying the zero trust QC loop to intermediate artifacts so errors don't compound
- **cold reading** -- asking a context-free agent to read and explain a thing, then evaluating how well that matches what was intended - great for prompts, slugs, document snippets, anything where word choice matters
- **iterative brainstorming** -- getting completeness by changing the task and/or the perspective and looping

And that's just some of what I did, often on my own time, because I'm passionate about being able to get results that I can trust.
And with the bias of a 30 year career in Quality Assurance, my trust is hard to come by.

Which is exactly what you want in a role dedicated to evaluating AI, or the software it powers.

Ideally, you want more than just a pass/fail rate.
You want to know what kinds of mistakes it is making.
You need them categorized, not just quantified.
So the feedback doesn't just tell you if it is broken, or how badly.
It tells you what you need to know to fix it.

