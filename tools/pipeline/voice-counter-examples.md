# Voice Counter-Examples: Sentences John Rejected

These are sentences an agent drafted in John's voice that John rejected,
each with his reason. Sentences he approved are in `voice-corpus.md`, in
this folder.

## False taken at its word

> In a world where AI writes more of our code every day, someone still has
> to read it with a critical eye. That someone is me.

The last four words say he is the one person reviewing all AI-generated
code. Read literally, that's false. Everything before them is something he
would say.

> Which is why I test. And then test again. Not because I enjoy it.

He does enjoy it. "Not _necessarily_ because I enjoy it" would be true. One
word changes the meaning.

> Trust, like a test suite, is only as strong as its weakest assertion.

He doesn't believe it, so he wouldn't claim it. It's false: a test suite is
only as strong as the share of potential bugs it would catch. A comparison
that breaks under his own craft fails.

## The wrong name for the thing

> In my experience, evaluation frameworks benefit considerably from the
> deliberate incorporation of adversarial perspectives, which tend to
> surface failure modes that might otherwise remain undetected.

The framework is the code that wraps the tests. The adversary lives in the
tests, so it's the suite that needs it. "Perspective" names nothing in an
evaluation suite. The sentence also reads like his first draft:
"considerably" adds nothing and softens the claim, so "benefit
considerably" should be "need," because without adversarial tests things
get through. And "which tend to surface" should be the more active "to
surface." His revision:

> In my experience, an LLM evaluation suite (or benchmark, if you prefer)
> needs adversarial [perspectives] to surface failure modes that might
> otherwise go undetected.

He flagged "perspectives" without settling on a replacement.

## Performative

> I am eager to contribute to your mission.

Performative, insincere flattery. Lukewarm. When he expresses interest, he
names the thing itself in his own words, with an evident reason, because
it's true.

> I'm deeply committed to championing rigorous evaluation practices across
> the organization.

Every word exaggerates the gesture. It's performative, and it comes across
as presumptive and self-absorbed.

> At FINRA, I took the team from zero to more than 4,000 automated tests,
> and wrote the fluent DSL that lets the test code read like English.

It's how AI would say it: a peacock showing its feathers, pretending the
number is significant. It isn't. At Disney he defined nearly 9,000 test
cases. And the two accomplishments don't belong in one sentence.

## Misleading

> Yes. Long before it was called CI/CD. In 1997 there was no Jenkins, so I
> built my own tool to run our builds in parallel across three platforms.

What he built at DRC was a multi-platform build. It wasn't CI or CD, and it
didn't fire on a commit. Presenting it as early CI/CD misleads, and he
can't claim things that mislead.

## The wrong reason

> I'd rather put the complexity in the framework, once, than in every test
> written after it. That's why my test code reads like English.

Very wrong. His tests read like natural English, not COBOL, so that neither
expressing the task to the computer nor understanding what the code does
takes much effort. He believes in self-documenting code. Code that takes
careful analysis to understand is bad code. So is code you can understand
only because of the comments, and code whose purpose you can see but whose
reason you can't. A "that's why" has to give his actual reason, not one
that merely sounds connected.

## Lukewarm or spineless

> I believe that, in many cases, it may be worth considering whether a
> model's outputs could potentially contain errors.

A hedge that belongs is one thing. Hedge everything, and it reads as a fear
of commitment. It's also smaller than the truth: most outputs do contain
errors.

> The implementation of a multi-stage quality control process resulted in
> measurable improvements to output quality.

Passive and lukewarm. It makes no strong claim, so it comes across as
spineless.
