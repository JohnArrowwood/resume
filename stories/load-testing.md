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
- John used Tukey's fences to tell a normal peak from an outlier, and analyzed the data without the outliers.
- He built a model of production traffic from Splunk logs, and a simulation you can tune, and used it to size the servers.

## The background task

- Throughput dropped about 20% for 10 minutes, and it did it every 30 minutes, like clockwork.
- The graph looked like the crenelations on a castle wall.
- John traced it to a background task that ops and security had built into the image.
- They thought its impact was small. John showed it cut capacity by about 20% under load, and that its 30-second job took 10 minutes.
- He worked with them until they cut what the task did and ran it at low priority, so the application came first.
