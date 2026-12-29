# SEC Filing Synthesis

These are the source notes for the SEC filing synthesis story, gathered in conversation with John. The finished story gets written from them later. For now they hold the facts, and the wording comes later.

## Setting

- FINRA, while John was the QA engineer on the team.
- The system processes SEC filings and extracts the information that matters from them.

## Task

- Test uploading documents for confidential filings.
- The SEC doesn't publish confidential filings, so there was nothing real to upload.
- An uploaded filing goes through the same processing as a public one, including extraction.
- The system has a feature that highlights what changed between versions of a filing. Testing it takes pairs of filings with known changes.

## Problem

- A filing runs more than 200 pages, across many sections.
- It includes numbers and math, and the facts have to agree from section to section.
- The system handles more than a dozen forms, including the S-1, the S-3, and (as John recalls) the N-1.

## Solution

- Numbers:
  + A JSON object holds the inputs.
  + A Python script turns the inputs into the financial reports.
  + The AI does no math. It copies the reports into the filing.
- Consistency across sections, through a data dictionary:
  + Start with the decisions already made about the company.
  + For each section and its template, ask what kinds of information the section needs.
  + For each kind, ask whether an earlier section needs it too, and if so, what name it used.
  + Repeat for every section. The result is a glossary of terms, the data dictionary.
  + Then synthesize values for every term and store them in a file.
  + The AI writes each section's text from the data dictionary.
  + The QC loop checks each section.
  + After the last section, a separate pass checks the whole document for inconsistencies and for agreement with the data dictionary.
- Validation:
  + The goal was a filing the system extracts from successfully, not a perfect one.
  + John validated by asking questions, probing, and comparing.
- Comparison with real filings:
  + AI compared the synthetic filings to real ones. The differences were length, the detail in the numbers, and voice.
  + Voice mattered most. The first version had no rich persona, so its text gave the filing away as synthetic.
  + John didn't have to fix that, but the fix was simple, so he did.
  + He already had a skill for rich persona generation. A small change let it run fully autonomously.
  + The filing synthesis invokes the skill in autonomous mode at the right point in the workflow, so each filing gets its own persona and its own voice.
  + A final pass rewrites the filing in the persona's voice. That resolved the voice problem.
  + To check, John asked a fresh AI chat to compare N synthetic filings with M real ones and report what it observed.
  + An open-ended task like that pushes the AI hard to find something.
  + John fixed every difference it reported except one: the company names read as playful. John had helped choose them, so that was his doing, and he left it.
- Change pairs:
  + v1, then v2 with a targeted change. John made the change, so he knew what the system should highlight.
  + The first filing took about 8 hours. Making the changed versions was much faster.
  + John made only a few, enough to cover the tests he needed.

## Results

- As a general rule, the system worked.
- Tracing an empty field:
  + First, ask a cold AI to read the filing and report the value of the field.
  + If it found the correct value, the filing held the answer, so the problem was in extraction.
  + Then read the extract prompt. Its specific conditions explained why the field came up empty when it shouldn't have.
- One filing exposed an extractor bug. The rules the extraction team imposed meant a reasonable-looking condition produced no extracted data, because the rules required it. (The details stay private.)
- The pairs showed UAT testers that extraction worked.

## Recognition

- David, the product person, was impressed. John doesn't know how closely he looked.
- The extraction team told David they were starting a synthetic data generation project. David said, "our QA guy already did it."
- David shared John's work with them. They were impressed too, and they and John talked about what each was doing.
- Their goal was different: deliberately injecting problems into filings.
- John's process could have done that. He would have needed to know what kinds of problems are possible and how to identify them. He didn't have the domain knowledge, and it wasn't his task. Extractor correctness was their problem.

## Why John finished first

- A more limited scope.
- John used Kiro. They were building it from scratch as a web service.
- John likes their approach. He was on a deadline and didn't have leave to build that kind of thing.
- John wishes he had been on that team.

## Lesson

- The project taught John little that was new. It applied techniques he already had to a new problem.
- Rich personas, built more than a year before, set the method: pick the details one at a time, track them, then synthesize at the end.
- AI can't do math, so John started with the financial generator script.
- The Zero Trust QC loop already existed.
- John never tried it without the Zero Trust QC loop, because he had already learned that lesson.
- A first attempt generated the whole filing in one inference, with the QC loop. It produced documents about 25% of the length they needed to be.
- John then split the work into sections, synthesized in parallel, with QC on each section and on the whole filing.
- One inference doesn't need a data dictionary. Sections built in parallel do, because no section sees the others.
- Building the process took about 2 weeks, even though the finished process takes a full day (about 8 hours) to synthesize one base filing.
- Validating the work took most of those 2 weeks. It needed little iteration, because John already knew the techniques.

## Philosophy

- Use code for what code is good at. Use AI for what AI is good at.
- Here, code did the math and AI wrote the prose.

## What it shows an evaluation team

- The resume bullet: "Synthesizing realistic domain-specific artifacts (e.g., SEC filings, personas) with known ground truth."
- Skills it shows:
  + Synthetic data generation.
  + Ground truth by construction.
  + Distribution matching.
