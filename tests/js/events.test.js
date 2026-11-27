'use strict';
const test = require('node:test');
const assert = require('node:assert');
const { createTracker, validatePhoto, MAX_FILE_BYTES } = require('../../src/tracking/events');

const make = (sent) =>
  createTracker({ userId: 'u1', variant: 'save_nudge', device: 'mobile', send: (p) => sent.push(p), now: () => 'T' });

test('events carry experiment key and variant', () => {
  const sent = [];
  make(sent)('onboarding_step3_viewed');
  assert.deepStrictEqual(sent[0], {
    event: 'onboarding_step3_viewed', user_id: 'u1', experiment_key: 'onboarding_step3_profile_photo_v1',
    variant: 'save_nudge', device: 'mobile', timestamp: 'T', properties: {},
  });
});

test('unknown events are rejected', () => {
  assert.throws(() => make([])('made_up_event'));
});

test('upload failures need a reason', () => {
  const track = make([]);
  assert.throws(() => track('photo_upload_failed', {}));
  assert.doesNotThrow(() => track('photo_upload_failed', { reason: 'file_too_large' }));
});

test('photo validation mirrors PNG/JPG and 3MB rules', () => {
  assert.strictEqual(validatePhoto({ type: 'image/png', size: 1000 }), null);
  assert.strictEqual(validatePhoto({ type: 'image/gif', size: 1000 }), 'file_type');
  assert.strictEqual(validatePhoto({ type: 'image/jpeg', size: MAX_FILE_BYTES + 1 }), 'file_too_large');
});
