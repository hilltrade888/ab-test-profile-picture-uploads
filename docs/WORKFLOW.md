# End-to-end workflow: running the profile picture A/B test

This document describes the full process for taking the experiment from idea to decision, including the tech stack, integrations, code and resources involved. The proposal itself is in [`experiment-proposal.docx`](experiment-proposal.docx).

## Process at a glance

```
1. Discover ──► 2. Propose ──► 3. Design ──► 4. Build ──► 5. QA ──► 6. Launch ──► 7. Monitor ──► 8. Analyse ──► 9. Decide & roll out ──► 10. Document
```

| Stage | Output | Owner |
|---|---|---|
| 1. Discover | Baseline upload rate and funnel drop-off from analytics | Product + Analytics |
| 2. Propose | Experiment proposal (problem, hypothesis, metrics, sample size) | Product |
| 3. Design | Mockups of each variation, copy review, accessibility check | Design |
| 4. Build | Feature-flagged variations, variant assignment, event tracking | Engineering |
| 5. QA | Each variation tested on desktop and mobile; events checked in the debugger | QA + Engineering |
| 6. Launch | Flag turned on at 34/33/33 for eligible users | Product + Engineering |
| 7. Monitor | Daily health checks (sample ratio, errors, guardrails); no early peeking at the main result | Analytics |
| 8. Analyse | Significance test, confidence intervals, segment breakdowns | Analytics |
| 9. Decide & roll out | Ship the winner to 100% or keep control; remove dead code | Product + Engineering |
| 10. Document | Results & Learnings section filled in; next test planned | Product |

---

## 1. Discover

- Pull the last 4 weeks of onboarding data: how many users reach step 3, and what share upload a photo (the **baseline**).
- Map where users drop out of the upload flow: view step 3 → click upload → pick a file → confirm in editor → saved.
- Confirm with past results that users with a photo engage more (this is the reason for the test).

## 2. Propose

Write the proposal using the experiment template:

- **Problem:** the Save button works without a photo, so the photo is easy to skip.
- **Hypothesis:** making the upload the obvious next step raises the upload rate by at least 5 percentage points without hurting onboarding completion.
- **Metrics:** primary = upload rate; guardrails = completion rate and upload error rate; secondary = funnel steps and 7/30-day engagement.
- **Sample size:** run `python3 analysis/sample_size.py`. With a 30% baseline, +5 point target, α = 0.025 per comparison and 80% power, this gives about 1,667 users per group (about 5,000 total).
- **Duration:** about 10 days of traffic at 500 users a day, rounded up to **14 days** to cover two full weekly cycles.

## 3. Design

| Variant | Idea | Mockup |
|---|---|---|
| Control | Current step 3 | [`control.png`](mockups/control.png) |
| Variation 1, "Photo Spotlight" | Photo-first page: big clickable avatar drop-zone, "Upload a photo" as the main button, "Skip for now" as a link | [`variation1-photo-spotlight.png`](mockups/variation1-photo-spotlight.png) |
| Variation 2, "Save Nudge" | Same page, but a reminder modal appears if the user saves without a photo | [`variation2-save-nudge.png`](mockups/variation2-save-nudge.png) |

Mockups are plain HTML/CSS in [`/mockups`](../mockups) and are turned into PNGs with Playwright (`npm run mockups`).

Design checklist: keep the upload optional, keep copy honest (no made-up statistics), make sure buttons work with the keyboard and screen readers, and check colour contrast.

## 4. Build

### Tech stack

| Layer | Tooling used in this kit | Common production alternatives |
|---|---|---|
| Front end | HTML/CSS mockups; React in the real app | React, Next.js, Vue |
| Variant assignment | [`src/assignment/assign.js`](../src/assignment/assign.js) (deterministic SHA-256 hashing) | Optimizely, LaunchDarkly, GrowthBook, Statsig, VWO |
| Event tracking | [`src/tracking/events.js`](../src/tracking/events.js) (SDK-agnostic tracker) | Segment, Amplitude, Mixpanel, GA4, Snowplow |
| Data warehouse | [`sql/experiment_metrics.sql`](../sql/experiment_metrics.sql) (standard SQL) | BigQuery, Snowflake, Redshift, Postgres |
| Statistics | [`analysis/`](../analysis) (Python standard library) | Python (SciPy, statsmodels), the experimentation platform's stats engine |
| Image upload | Existing upload modal and photo editor | S3 / Cloud Storage with signed URLs and a CDN |
| CI | GitHub Actions ([`ci.yml`](../.github/workflows/ci.yml)) | Any CI that runs Node and Python |

### Integrations

```
 Browser (step 3)                      Back end / services
 ───────────────                       ───────────────────
 user reaches step 3 ──► feature flag / assignment service ──► variant (control | photo_spotlight | save_nudge)
        │                                                            │
        ▼                                                            ▼
 render variant UI                                         exposure event logged
        │
        ▼
 user actions ──► tracker ──► analytics SDK / CDP ──► data warehouse ──► SQL metrics ──► stats analysis ──► decision
        │
        ▼
 photo upload ──► storage (signed URL) ──► profile service (photo saved)
```

1. **Feature flag / experimentation platform:** decides who is eligible and which variant they get. Assignment must be sticky (same user, same variant) and the flag must have a kill switch.
2. **Analytics / customer data platform:** receives every event with `experiment_key` and `variant` attached, so analysis is a simple GROUP BY.
3. **Data warehouse:** stores the raw events. `sql/experiment_metrics.sql` builds the per-variant funnel and the primary and guardrail metrics.
4. **Storage and profile service:** unchanged by the test, but upload failures are tracked with a reason (`file_type`, `file_too_large`, `network`, `other`).

### Code walkthrough

**Variant assignment** (sticky, no database needed):

```js
const { assignVariant, isEligible } = require('./src/assignment/assign');

if (isEligible(user)) {
  const variant = assignVariant(user.id); // 'control' | 'photo_spotlight' | 'save_nudge'
  track('experiment_exposure');
  renderStep3(variant);
}
```

**Event tracking** (works with any analytics SDK):

```js
const { createTracker, validatePhoto } = require('./src/tracking/events');

const track = createTracker({ userId: user.id, variant, device, send: analytics.track });
track('onboarding_step3_viewed');

const error = validatePhoto(file);          // PNG/JPG, max 3MB
if (error) track('photo_upload_failed', { reason: error });
else track('photo_file_selected');
```

**Analysis** (significance, confidence interval, sample ratio check, guardrail):

```bash
python3 analysis/simulate.py      # creates synthetic data/sample_results.csv (made-up rates, demo only)
python3 analysis/analyze.py       # prints the results per variation and a ship / don't-ship decision
```

## 5. QA

- Force each variant (for example with a flag override) and test it on desktop and mobile browsers.
- Check every event fires once, with the right `variant`, in the analytics debugger.
- Test failures: a GIF file, a 4MB file, a dropped network connection.
- Check that a user who reloads or logs in on another device sees the same variant.
- Exclude internal and test accounts from the experiment.

## 6. Launch

- Turn the flag on for eligible new users at 34/33/33.
- Write down the start date, planned end date (14 days), and the decision rule before looking at any results.

## 7. Monitor (daily, without deciding early)

- **Sample ratio mismatch:** the group sizes should match 34/33/33 (p ≥ 0.001). A mismatch means a bug, so pause the test.
- **Errors:** upload error rate and front-end errors per variant.
- **Guardrails:** a big drop in onboarding completion is a reason to stop a variation early.
- Do **not** stop early because the primary metric "looks significant". Repeated peeking inflates false positives.

## 8. Analyse

- Two-proportion z-test for the upload rate, each variation against control, at α = 0.025 (Bonferroni for two comparisons).
- Report the absolute lift with a 95% confidence interval, not just a p-value.
- Check guardrails: completion must not drop by more than 1 point, and the error rate must not rise.
- Break results down by device and sign-up source to confirm the effect is not limited to one segment.
- Follow up on 7-day and 30-day engagement to confirm more photos lead to more engagement.

## 9. Decide & roll out

| Outcome | Action |
|---|---|
| One variation wins and passes guardrails | Roll it out to 100% gradually (for example 50% then 100%) and keep monitoring |
| Both win | Ship the larger, more reliable lift, then test combining the two ideas |
| Neither wins | Keep control and use the funnel data to plan the next hypothesis |
| A guardrail fails | Do not ship; investigate why |

After rollout, remove the flag and the losing code paths so they don't pile up as technical debt.

## 10. Document

Fill in the **Result & Learnings** section of the proposal: final numbers, decision, surprises, and the next experiment to run.

---

## Resources

- Optimizely: [What is A/B testing?](https://www.optimizely.com/optimization-glossary/ab-testing/)
- Evan Miller: [Sample size calculator](https://www.evanmiller.org/ab-testing/sample-size.html) and [How not to run an A/B test](https://www.evanmiller.org/how-not-to-run-an-ab-test.html) (on peeking)
- Kohavi, Tang and Xu: *Trustworthy Online Controlled Experiments* (Cambridge University Press, 2020)
- Microsoft Research: [Diagnosing sample ratio mismatch](https://www.microsoft.com/en-us/research/articles/diagnosing-sample-ratio-mismatch-in-a-b-testing/)
- GrowthBook: [open-source experimentation docs](https://docs.growthbook.io/)
- Nielsen Norman Group: [UX research and form design articles](https://www.nngroup.com/)
