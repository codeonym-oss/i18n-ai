# Run: elapsed, time left and throughput

Part of #106.

## Problem

While a run goes, the screen shows each job's state but not how long it has left or how fast it goes.

## The change

The run screen's header shows the elapsed time, an estimate of the time left (from the jobs done and the messages
left), and the messages translated a minute as a sparkline, all from the run's own progress events.

## Done when

- [ ] A run with the fake model shows elapsed time, then a time left once a job is done, and a throughput sparkline.
- [ ] The estimate's arithmetic has unit tests; snapshots at 160×45 and 80×24.
