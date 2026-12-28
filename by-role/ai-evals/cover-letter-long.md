I have three decades of experience evaluating the output of intelligent agents.
The _original_ intelligent agents: **humans**.

That's not to say that all of my qualifications are _by analogy_.

For example: **Machine Learning**

- while at RuleSpace, I worked on text and image **classifiers**
- in the early '00s, I created my own version of **NEAT** (Neuro Evolution of Augmenting Topologies)
- during my tenure at Disney I took a number of ML courses

My favorite ML example, however, was the FINRA create-a-thon (hackathon) in 2021.
I'd been sitting on an idea for years for how to increase classifier accuracy and **reduce bias**.
It was based on the idea that the output of one model can be used as additional input to another.
I decided to use this opportunity to test it out.
My project won first place in its category, and was **fast-tracked** for evaluation by R&D.
The conclusion: **it works**.
One of many ideas in my life that, upon examination, turned out to have already been tried and proven to work.

Another example: **Statistics**

I have extensive load/performance/stress testing experience.
You can't _properly_ build a production simulation without a deep analysis of **production traffic**.
And you can't understand those results if you don't think in terms of statistics.

But perhaps the more valuable lesson learned from load testing is:
**What's the question you're trying to answer?**
Performance testing, like model evaluation, isn't a "check-the-box" kind of activity.
Done right, everything you do is in service of answering a question to enable a decision.
And there's always more than one question to be answered.

Lest we forget: **Direct Evaluation**

The whole point of a job interview is to judge the competency of an intelligent agent.
Telling those who just pattern match from those who think critically.
Over the years I've created a number of interactive [interview tools](https://puzzles.arrowwood.org/) that I use regularly with candidates.
Most candidates actually enjoy the experience.
Even those who didn't do well on it.

Underneath it all:  **Psychology**

I've been obsessed with AGI since I was a sophomore in High School.
I have long held the opinion that you can't _build_ what you can't _define_.
So in an attempt to define intelligence, I studied psychology.

And since AI is built to mimic humans, it should come as no surprise that:
**Human psychology _is_ AI psychology**.
(Effectively.  For the most part.)

That was one of the first things I confirmed when I got my hands on it.
And there have been a number of studies that have confirmed it, too, such as:

- [Using cognitive psychology to understand GPT-3](https://www.pnas.org/doi/10.1073/pnas.2218523120)
- [Call Me A Jerk: Persuading AI to Comply with Objectionable Requests](https://gail.wharton.upenn.edu/research-and-insights/persuading-llms-initial-study/)
- [DeepInception: Hypnotize Large Language Model to Be Jailbreaker](https://arxiv.org/abs/2311.03191)

What this means is that _most_ of the strategies that work when communicating with humans, work with AI.
Likewise, _most_ of the failure modes of humans are failure modes of AI.
What we struggle with, AI struggles with, too.

Knowing how, when, and why an intelligent agent will tend to fail is valuable.
It allows me to devise quality control strategies (human or AI) from first principles.

Which leads to: **LLM-as-judge**

I use an AI quality control loop where _every_ AI inference is **wrong until proven otherwise**.
Even the judge.
It works like this:

The judge does not approve or reject the artifact.
Its job is to list **where**, **why**, and **how** it falls short of the **rubric**, and propose what to do about it.
Without being pedantic about it.

But the judge isn't trusted.
A `NO-ISSUES` verdict must be seconded, in case the judge was **rubber-stamping**.
A proposal must be approved, to avoid misunderstandings or pedantry.
A rejected proposal must also be seconded, to avoid a perfectly good one being shot down by a bad inference.
Thus, no single inference has the power to determine the outcome.

Even better, every inference has a slightly **different task and context**.
So the 'shared blind spots' problem is avoided, with or without varying the model.

Any approved changes get applied, and then the judge reviews the updated artifact.
This loops until two consecutive judges call it _good enough_.
By tracking what's been changed (or rejected), we avoid **waffling** or getting caught in an endless loop.

Only recently did I learn that there are others doing something similar, most notably Gaurav Yadav.

The benefits of **Quality Control**

This isn't a hypothetical solution.
I built it.
Several different times.
In several different ways.
I've watched the AI judge the original artifact as good enough.
More often, I've watched the reviewer propose changes, and seen the types of changes it proposes.
I've seen the approver accept the proposals (most of the time).
And I've also seen it flag the proposed edit, for example, as founded on a misunderstanding.
I've even watched it argue back and forth a few times before finally settling on a course of action.

Most importantly, I have seen the impact on quality.
When I manually review the before and after, the 'after' is consistently better.

I formalized the technique over a year ago.
Since doing so, I have integrated it into virtually all my workflows.
Because in my opinion, the quality control step is (most of the time) a must have.
Even an optimized prompt will sometimes produce less than ideal output.
When quality matters, and for me it always does, you want to catch those exceptions.

At this point, it has probably been used in **hundreds of thousands** of inferences across work and personal tasks.

The **Caveat**:

The technique isn't a panacea.
The better the original prompt, the less work the quality control steps have to do.
But it's always worth having, in my opinion.
But the quality check can't correct for a bad prompt.
Or a bad rubric.

An example **Workflow**:

At FINRA I built a skill for creating **synthetic** S-1 (and other SEC filing type) documents for testing a content extraction feature.
This meant writing a 200+ page document.
Filled with interwoven facts that have to be held **consistent** from section to section.
And numbers that have to add up.
Boilerplate that has to match industry standards.
But the **voice** (language and phrasing) varies so the extraction itself is challenged.
By the time I was done, the AI could not find any material difference between the synthetic examples and the real ones from EDGAR.
All the usual **tell-tale signs** of AI authorship had been _eliminated_.

**Final Thoughts**

The beauty is, what works for quality control works equally well for evaluation.
With or without the edit step.

And a quality control process can drive the data/model improvement flywheel.

Sure, there is the risk of model collapse from training on AI output.
But I have thoughts about how to avoid that, too, if you're interested.
Something to talk about in the interview!

