# Load Testing

These are the source notes for the load testing story, gathered in conversation with John. The finished story gets written from them later. For now they hold the facts, and the wording comes later.

## Setting

- FINRA, where John was test lead, directly or indirectly managing 10 people across four projects.
- John ran the load tests and made the graphs in Gatling Enterprise, and did the statistics in Splunk, on logs or uploaded CSV files.

## Method (from earlier notes)

- A slow ramp from zero to 10 times a typical peak hour, over 10 hours, finds where response times start to climb. That's the saturation point.
- Comparison tests run at 90% of saturation, where small changes in performance show up large.
- The load holds there for about 4 hours. A healthy run gives a level graph.
- The long hold looks for failures that only prolonged load reveals, like resource exhaustion. A memory leak was the specific target.
- The statistics from two such runs are comparable.
- To decide whether a difference between runs was real: run it again, and again, and for longer. If necessary, go back to the old build or the old hardware configuration.
- The difference has to be visible first. If the graphs look the same and the mean or median differs by a point or two, that's noise, not significance.
- Real issues can be seen, at least in system performance, where a change has to be worth engineering budget. John bets the same holds for model evaluation.
- Asked about a one-point improvement, John would press for details. He'd ask about sample size, method, confidence, and margin of error, and how they achieved it. The textbook answer stops at the statistics. The part that matters is how they got the improvement, and why it's so small.
- A real result must be reliably reproducible. Statistics can estimate that, but it's math as a shortcut for repeating the test. It gives the odds that a result was an anomaly, not proof that it wasn't.
- Two nearly identical results make it much more likely the result is meaningful. If the second run differs significantly, repeat until the variance is characterized.
- Pass/fail ranges came from statistical analysis of the last N runs. A result had to vary by a statistically significant amount to warrant attention.
- John built code that analyzed the run history and calculated the ranges for the assertions, so the tests didn't fail on noise.
- There were no performance tests until John built them. At first, deciding whether to report an issue was manual, with a detailed analysis of every run.
- The automated thresholds cut that manual work. If a run doesn't fail, no detailed analysis is needed. If it fails, that doesn't raise an alarm. It means doing the analysis on that run, and probably repeating the run.
- John used Tukey's fences to tell a normal peak from an outlier, and analyzed the data without the outliers.
- He built a model of production traffic from Splunk logs, and a simulation you can tune, and used it to size the servers.
- Characterizing production traffic:
  + John visualized the traffic first, then used regression to fit a formula mapping each kind of call to total volume.
  + Combining those formulas gives the mix of traffic for any target volume.
  + "1x" means the mean volume during a peak hour on a typical day. If 11am Tuesday is the busiest hour of the week, the average 11am Tuesday volume is 1x.
  + The mix of calls at any volume x per hour comes from applying the formulas, f(x).

## Payload sizes

- Every byte sent over the wire increases response time, partly from the network and partly from processing.
- To prove the system could handle normal traffic on the hardware configuration, John varied payload sizes in a realistic manner, so the findings were realistic.
- He also ran tests with only small or only large payloads, to measure the difference and to find issues the data conditions caused. He never found any.
- For a model, the conditions that push it to its limit are large, complex, and adversarial prompts.
- Running only one kind changes the statistics, both response times and success rates. Say large prompts are 5% of a realistic mix, and success on them drops from 95% to 70%. The overall rate falls to about 94%, which isn't alarming, so the drop is invisible. A run of only large prompts shows the full drop from 95% to 70%, proving a meaningful effect.
- John's method: measure the impact of a characteristic with tests that use only cases sharing it, amplifying its effect on the statistics, to prove whether it influences results.

## The background task

- Throughput dropped about 20% for 10 minutes, and it did it every 30 minutes, like clockwork.
- The graph looked like the crenelations on a castle wall.
- The statistically derived assertions are what flagged the drop.
- John traced it to a background task that ops and security had built into the image.
- They thought its impact was small. John showed it cut capacity by about 20% under load, and that its 30-second job took 10 minutes.
- He worked with them until they cut what the task did and ran it at low priority, so the application came first.

## Applying it to AI (an idea, not built)

- Don't only track whether each answer was right or wrong.
- Plot input tokens on one axis and output tokens on the other, with correctness as color or a third axis.
- If it looks like static, there's no relationship. If output tokens rise with input tokens, or the share of correct answers rises with input length, that tells you something.
- Visualization is a powerful way to intuit meaning when you don't yet know how to measure or prove it.

## Why it worked

- Ops and security measured the task on a machine that wasn't under enough load for the task to compete. Their number was accurate, but only about an idle machine.
- John tested it, deliberately, on a machine on the verge of being overloaded, to magnify every factor that could influence performance. Adding their task pushed it over the edge.
- The same holds for a model: a benchmark score is accurate about how the model behaves on what was tested. The first question is how well the benchmark reflects what real users will prompt it with.
- The average user pays the bills, so test typical prompts. The atypical user who finds a problem draws attention to it, and bad press is costly. The job is risk identification and mitigation.
- The obvious case is the most likely one. Thirty years of QA makes John ask what the worst case is. He doesn't wait for it to show up. He models the problem, explores it, and finds it.

## Philosophy

- Loose ranges mean a lot of performance variance, so it's time to figure out why. A result outside tight ranges also means it's time to figure out why.
- The purpose of testing is to trigger attention when attention is needed, not to assert a supposed truth about the system.

## What it shows an evaluation team

- The resume bullet: "Using data, especially visualizations, to effectively communicate findings."
- The graph of the background task convinced ops and security without anyone needing to trust John: the dips were visible, repeated every 30 minutes, and lined up with the job's schedule.
- The resume bullet: "Automatically differentiating significant findings from noise to reduce unnecessary manual analysis."
- The statistically derived thresholds are the evidence for it.
- Skills it shows:
  + Statistical power.
  + Repeated sampling.
  + Continuous evaluation.
- The resume bullet: "Thinking in terms of coverage, not just sampling, to maximize the chances of finding the dangerous or embarrassing."
- The background task is the evidence for it. Bullet 4 says how John looks beyond the obvious, and this one says why.
- Skills it shows:
  + Metric limits.
  + Failure discovery.
- The resume bullet: "Isolating conditions like prompt size and complexity to amplify effects that a realistic mix hides."
- The payload-size tests are the evidence for it. Bullet 11 is about where the risk is. This one is about isolating a condition to prove its effect.
