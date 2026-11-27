# A/B Test: Increasing Profile Picture Uploads in Onboarding

An experiment proposal and a small implementation kit for an A/B test on step 3 of a 3-step onboarding funnel. The goal is to get more new users to upload a profile picture, because users with a photo engage much more on the platform.

Built as part of the Forage *Software Engineering* job simulation (Task 3: Find Product/Market Fit), then extended into a full end-to-end workflow with working code.

![Variation 1: Photo Spotlight](docs/mockups/variation1-photo-spotlight.png)

## The problem

On the current step 3 ("Make your profile personal"), the full-width **Save** button works whether or not a photo is uploaded. Uploading sits behind a small secondary "Select a file" button plus an extra modal, and nothing reminds users when they skip. Many users finish onboarding with the default avatar.

## The experiment

| | Control | Variation 1, "Photo Spotlight" | Variation 2, "Save Nudge" |
|---|---|---|---|
| Idea | Current page | Photo-first page: clickable avatar drop-zone, "Upload a photo" as the main button, "Skip for now" link | Same page, plus a one-time reminder when saving without a photo |
| Mockup | [control](docs/mockups/control.png) | [variation 1](docs/mockups/variation1-photo-spotlight.png) | [variation 2](docs/mockups/variation2-save-nudge.png) |

- **Hypothesis:** making the upload the obvious next step raises the upload rate by at least 5 percentage points, without lowering onboarding completion.
- **Primary metric:** photo upload rate among users who view step 3.
- **Guardrails:** onboarding completion rate and upload error rate.
- **Audience:** new sign-ups only, split 34/33/33, with sticky assignment.
- **Sample and duration:** about 1,667 users per group, run for 14 days. These figures rest on an assumed 30% baseline and about 500 users a day, which should be checked against real data.

The full proposal is in [`docs/experiment-proposal.docx`](docs/experiment-proposal.docx), and the step-by-step process is in [`docs/WORKFLOW.md`](docs/WORKFLOW.md).

## Target benefits

- **More engagement:** more profiles with photos, which past tests link to higher engagement.
- **Better first impressions for employers:** complete profiles are more trustworthy and easier to recognise.
- **Data-informed decisions:** the design change ships only if it measurably wins, instead of being based on opinion.
- **Learning about the funnel:** step-by-step tracking shows exactly where users drop out of the upload flow, which feeds the next experiment.
- **Low risk:** feature flags allow an instant rollback, and guardrails protect onboarding completion.

## Other approaches considered

| Approach | Idea | Strengths | Trade-offs |
|---|---|---|---|
| **Reorder the funnel** | Move the photo upload before the short-summary step | Catches users while motivation is highest; a single, simple change | Changes two steps at once, so the summary step also needs watching as a guardrail |
| **Photo Spotlight** (this repo, V1) | Redesign step 3 so the photo is the main action | Fixes the weak call to action and extra modal directly | A bigger design change, so it is harder to tell which part caused a lift |
| **Save Nudge** (this repo, V2) | One-time reminder when saving without a photo | Leaves the page as is, so the effect is easy to attribute | Adds a step for users who skip, so completion must be watched |

Whichever approach wins, the same assignment, tracking and analysis code in this repo can measure it. Reordering the funnel is a good candidate for a follow-up test against the winner. Widening the audience to existing users who never finished onboarding is another option, as long as they are analysed as a separate segment.

## Repository layout

```
docs/
  experiment-proposal.docx   Filled-in experiment proposal template
  WORKFLOW.md                End-to-end process, tech stack, integrations, resources
  mockups/                   PNG mockups of control and both variations
mockups/                     HTML/CSS source for the mockups + Playwright screenshot script
src/
  assignment/assign.js       Deterministic, sticky variant assignment + eligibility rules
  tracking/events.js         Event schema and SDK-agnostic tracker, photo validation
sql/experiment_metrics.sql   Per-variant funnel, primary and guardrail metrics
analysis/
  abstats.py                 Sample size, two-proportion z-test, CI, sample ratio check
  sample_size.py             Reproduces the proposal's sample size and duration
  simulate.py                Generates synthetic demo data (not real results)
  analyze.py                 Prints results and a ship / don't-ship decision
tests/                       Node (node:test) and Python (unittest) tests
.github/workflows/ci.yml     Runs all tests on every push
```

## Quick start

Requirements: Node 18+ and Python 3.9+. There are no other dependencies.

```bash
npm test                                   # JavaScript tests
python3 -m unittest discover -s tests/py   # Python tests
python3 analysis/sample_size.py            # sample size and run time
npm run analyze                            # simulate demo data and analyse it
```

Example output from the synthetic demo data:

```
photo_spotlight: upload 36.7% vs control 30.0% (+6.6 pts, 95% CI 3.4 to 9.8, p = 0.0000)
  decision: SHIP candidate
```

## Best practices for A/B tests like this one

1. **Write the hypothesis and decision rule before launch.** Fix the metric, effect size, sample size and duration in advance.
2. **Choose one primary metric.** Use guardrails so a "win" doesn't quietly harm something else, like onboarding completion.
3. **Calculate the sample size up front, and don't peek.** Stopping as soon as results look significant inflates false positives.
4. **Run for full weeks.** Behaviour differs between weekdays and weekends.
5. **Keep assignment sticky and random.** Hash the user ID with the experiment key, and log an exposure event.
6. **Check for sample ratio mismatch.** If the group sizes don't match the planned split, the results can't be trusted.
7. **Correct for multiple comparisons.** With two variations against control, use α = 0.025 per comparison (Bonferroni).
8. **Report effect sizes with confidence intervals,** not just p-values.
9. **Segment carefully.** Check device and source, but treat segment findings as ideas for new tests, not conclusions.
10. **Keep the change optional and honest.** Never block users, and don't use made-up statistics in copy.
11. **Ship behind a feature flag with a kill switch,** roll out gradually, and remove the losing code afterwards.
12. **Document the results,** including failed tests, so the team builds up knowledge over time.

## Resources

See the [Resources section in WORKFLOW.md](docs/WORKFLOW.md#resources).

## License

[MIT](LICENSE) © 2026 Justin Hill
