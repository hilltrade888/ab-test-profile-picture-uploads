'use strict';
/**
 * Event tracking for the experiment.
 *
 * Every event carries the experiment key and variant, so the analysis can be
 * done with a single GROUP BY in the warehouse. `send` is injected so the same
 * code works with any analytics SDK (Segment, Amplitude, GA4, Snowplow, ...).
 */
const { EXPERIMENT } = require('../assignment/assign');

const EVENTS = Object.freeze([
  'experiment_exposure',
  'onboarding_step3_viewed',
  'upload_entry_clicked',
  'photo_file_selected',
  'photo_upload_failed',
  'photo_editor_confirmed',
  'photo_upload_succeeded',
  'save_without_photo',
  'skip_clicked',
  'nudge_shown',
  'nudge_upload_clicked',
  'nudge_dismissed',
  'onboarding_completed',
]);

const FAILURE_REASONS = Object.freeze(['file_type', 'file_too_large', 'network', 'other']);
const MAX_FILE_BYTES = 3 * 1024 * 1024;

function createTracker({ userId, variant, device, send, now = () => new Date().toISOString() }) {
  if (typeof send !== 'function') throw new Error('send must be a function');
  return function track(event, properties = {}) {
    if (!EVENTS.includes(event)) throw new Error(`unknown event: ${event}`);
    if (event === 'photo_upload_failed' && !FAILURE_REASONS.includes(properties.reason)) {
      throw new Error('photo_upload_failed needs a valid reason');
    }
    const payload = {
      event,
      user_id: userId,
      experiment_key: EXPERIMENT.key,
      variant,
      device,
      timestamp: now(),
      properties,
    };
    send(payload);
    return payload;
  };
}

/** Client-side check mirroring the upload rules (PNG/JPG, max 3MB). */
function validatePhoto(file) {
  if (!file || !['image/png', 'image/jpeg'].includes(file.type)) return 'file_type';
  if (file.size > MAX_FILE_BYTES) return 'file_too_large';
  return null;
}

module.exports = { EVENTS, FAILURE_REASONS, MAX_FILE_BYTES, createTracker, validatePhoto };
