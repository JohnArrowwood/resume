# Test Harnesses

These are the source notes for the test harnesses story, gathered in conversation with John. The finished story gets written from them later. For now they hold the facts, and the wording comes later.

## What a harness is

- A harness is the logic around the test. It's what supports and enables the tests.
- It's the library that tests are expressed in. John calls it a framework. The field calls it a harness.
- John has worked at 14 companies, from Intel in 1996 to FINRA in 2019. He built a harness at most of them.

## Example: the FIP login DSL at FINRA

- On the FIP team, John built a test DSL that describes the login flow in terms that read almost like English:

  ~~~javascript
  Doorbell
    .initiateLogin( url )
    .onLoginScreen()
      .enterUsername( user.username )
      .enterPassword( user.password )
      .submit()
    .onSecurityQuestionScreen()
      .answerSecurityQuestion( user.securityQuestions )
      .submit()
    .verifyLoginSuccessful()
  ~~~

- The war room story:
  + Shortly after John built the FIP harness, there was a production defect, and John went into the war room.
  + The team described the scenario. John wrote the test to reproduce it in real time, while they watched.
  + Most of the work was in the framework code, so reproducing the conditions took hardly any test code.
  + A developer who saw it made a point of telling John how impressed he was with the test DSL.

## Example: ai-cli

- ai-cli is a harness for AI tasks. One command states a complete, structured task:
  + The task, its context (the "why"), and its objective.
  + Success criteria, constraints, and instructions, each given once per item.
  + A persona to do the task as, and one or more QC personas to review it as.
  + Input files with descriptions, the output file the AI must create, and a JSON Schema to validate it.
  + Options for web search, developer tools, interactive or autonomous mode, and the model or cost tier.
  + An audit path that saves every artifact of the run.
- The harness takes care of the QC loop, schema validation, and audit trail, so the task author writes only the task.

## Example: the 56,000-task run

- The script is `venture-forge/business-taxonomy/generate-question-segment-mapping-parallel.sh`.
- The job mapped a pool of due diligence questions onto a business taxonomy: about 1,400 questions, 40 dimensions, and about 600 segments.
- Each task asked whether one question applies ALWAYS, SOMETIMES, or NEVER to each segment in one dimension.
- The stats file records 55,723 completed question-and-dimension tasks and about 11.2 million seconds (about 3,100 hours) of total processing time.
- What the script does around each ai-cli call:
  + Enumerates every question-and-dimension combination.
  + Splits the work across parallel instances by question index, modulo the number of instances.
  + Skips work that is already done, so a stopped run resumes where it left off.
  + Waits whenever a usage quota is reached, then continues.
  + Builds the input file, pre-fills the output with SOMETIMES, and generates a JSON Schema with the question and dimension IDs fixed as constants, so the AI can't change them.
  + Merges each result back into the question's file.
  + Tracks average time per task and prints an estimate of the time remaining.
- Nobody scores results they intend to use. The QC step in every ai-cli call evaluates each output and fixes it before the script accepts it.
- The run took more than 6 months, and it stopped and restarted hundreds of times. Skipping finished work meant a stop never cost a restart from scratch.
- It ran unattended. Sometimes the computer ran out of memory and John had to restart it, but the run was largely reliable. He made it restartable from day one.
- Confidential: the run was for VentureForge, a project in stealth mode. It stays off the resume. If asked, John says he was using AI to gather reference data for a personal project in stealth mode, and nothing more.
- Early on, a local model summarized the input files, which slowed the process down a lot. It sped up when John removed that step, but it still didn't use the Kiro quota at full speed.
- Inference time limited the pipeline, and the cost was wall-clock time. John added parallelism so the run would make better use of the quota. With it, the run caught up and kept up with the quota.
- To evaluate a model, John would build a separate tool for LLM-as-judge, or use an existing one. He could also run the judge through ai-cli or something like it, so the judge's own output gets quality checked.

## Philosophy

- John's harnesses let you think like a human and express yourself the way a human does, with only minor compensation for the fact that a computer has to interpret it.
- Most people do it the other way and force themselves to think in code.

## What it shows an evaluation team

- The resume bullet: "Decades of implementing Domain Specific Languages to produce human-readable test and process automation."
- John's first test DSL dates to 2003.
- Skills it shows:
  + Eval harness.
  + Eval automation.
- The resume bullet: "Building resilient, parallel pipelines to support extremely long-lived processing optimized to balance run time to budget."
- The 56,000-task run is the evidence for it.
- Skills it shows:
  + Scale.
  + Throughput tuning against an inference budget.
