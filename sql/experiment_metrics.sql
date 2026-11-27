-- Primary, guardrail and funnel metrics per variant.
-- Works on any warehouse with a standard SQL dialect (BigQuery, Snowflake, Redshift, Postgres).
-- Source: one row per tracked event, as produced by src/tracking/events.js.

WITH exposed AS (
  SELECT user_id, MIN(variant) AS variant, COUNT(DISTINCT variant) AS n_variants
  FROM events
  WHERE experiment_key = 'onboarding_step3_profile_photo_v1'
    AND event = 'onboarding_step3_viewed'
  GROUP BY user_id
),
clean AS (                      -- drop users who somehow saw two variants
  SELECT user_id, variant FROM exposed WHERE n_variants = 1
),
per_user AS (
  SELECT
    c.variant,
    c.user_id,
    MAX(CASE WHEN e.event = 'upload_entry_clicked'   THEN 1 ELSE 0 END) AS clicked,
    MAX(CASE WHEN e.event = 'photo_file_selected'    THEN 1 ELSE 0 END) AS selected,
    MAX(CASE WHEN e.event = 'photo_editor_confirmed' THEN 1 ELSE 0 END) AS edited,
    MAX(CASE WHEN e.event = 'photo_upload_succeeded' THEN 1 ELSE 0 END) AS uploaded,
    MAX(CASE WHEN e.event = 'photo_upload_failed'    THEN 1 ELSE 0 END) AS had_error,
    MAX(CASE WHEN e.event = 'onboarding_completed'   THEN 1 ELSE 0 END) AS completed
  FROM clean c
  LEFT JOIN events e
    ON e.user_id = c.user_id
   AND e.experiment_key = 'onboarding_step3_profile_photo_v1'
  GROUP BY c.variant, c.user_id
)
SELECT
  variant,
  COUNT(*)                         AS users,
  AVG(clicked * 1.0)               AS click_rate,
  AVG(selected * 1.0)              AS select_rate,
  AVG(edited * 1.0)                AS editor_confirm_rate,
  AVG(uploaded * 1.0)              AS upload_rate,        -- primary metric
  AVG(completed * 1.0)             AS completion_rate,    -- guardrail
  AVG(had_error * 1.0)             AS error_rate          -- guardrail
FROM per_user
GROUP BY variant
ORDER BY variant;
