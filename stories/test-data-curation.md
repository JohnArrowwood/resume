# Test Data Curation

These are the source notes for the test data curation story, gathered in conversation with John. The finished story gets written from them later. For now they hold the facts, and the wording comes later.

## Setting

- TransUnion, 2007, as a contractor and QA lead on a customer identity verification system. The system finds people given incomplete or even inaccurate data.

## What John did

- He reduced more than 365 million records to the 0.25%, about 900,000, that weren't functionally redundant.
- Two records are redundant when nothing functional differs between them. Take "John Smith, 123 W Oak St." and "Tony Jones, 345 N Elm St." To the matching algorithm, they're the same record with different letters.
- Each kept record contained something that no other kept record had. That's a minimum set cover, not uniqueness across the whole set.
- Domain knowledge and the patterns in the code decided which differences were functional: "Smith" versus "O'Malley" versus "Mac Millen" versus "De La Joya." John still has the code with every pattern he found.
- The data scientists recommended testing with a random 5% sample. That's 20 times as many tests as John's 0.25%, with lower coverage.
- The payoff was run time: the same level of coverage for a tiny fraction of the effort.

## Applied to models

- Every eval item costs inference, and John runs each prompt about 10 times. He posits that prompts have even more redundancy than the records did.
- The same filtering finds the gaps in a model's capabilities with less work. What it doesn't tell you is how often a gap comes up.
- In John's opinion, correctness matters. Hallucinations come from gaps in the available data, together with no reward for being honest about the limits of the model's knowledge. Find the gaps and close them, and the model is improved.
- Removing near-duplicates also makes training data better. Lee et al. (2021), "Deduplicating Training Data Makes Language Models Better," showed this for language models.

## What it shows an evaluation team

- The resume bullet: "Deduplicating natural redundancy to maximize coverage while minimizing cost."
- Skills it shows:
  + Data diversity.
  + Equivalence classes.
  + Scale.
