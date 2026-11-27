'use strict';
const test = require('node:test');
const assert = require('node:assert');
const { assignVariant, isEligible, EXPERIMENT } = require('../../src/assignment/assign');

test('assignment is deterministic for the same user', () => {
  assert.strictEqual(assignVariant('user-123'), assignVariant('user-123'));
});

test('assignment only returns known variants', () => {
  const names = EXPERIMENT.variants.map((v) => v.name);
  for (let i = 0; i < 500; i++) assert.ok(names.includes(assignVariant(`u${i}`)));
});

test('traffic split is close to 34/33/33 over many users', () => {
  const counts = { control: 0, photo_spotlight: 0, save_nudge: 0 };
  const n = 30000;
  for (let i = 0; i < n; i++) counts[assignVariant(`user-${i}`)]++;
  assert.ok(Math.abs(counts.control / n - 0.34) < 0.01);
  assert.ok(Math.abs(counts.photo_spotlight / n - 0.33) < 0.01);
  assert.ok(Math.abs(counts.save_nudge / n - 0.33) < 0.01);
});

test('different experiment keys give independent assignments', () => {
  const other = { ...EXPERIMENT, key: 'another_experiment' };
  let same = 0;
  for (let i = 0; i < 3000; i++) if (assignVariant(`u${i}`) === assignVariant(`u${i}`, other)) same++;
  assert.ok(same / 3000 < 0.4); // ~0.334 expected if independent
});

test('missing user id throws', () => {
  assert.throws(() => assignVariant(''));
});

test('eligibility excludes existing users, users with photos and internal accounts', () => {
  assert.strictEqual(isEligible({ isNewSignup: true, hasProfilePhoto: false, isInternal: false }), true);
  assert.strictEqual(isEligible({ isNewSignup: false, hasProfilePhoto: false }), false);
  assert.strictEqual(isEligible({ isNewSignup: true, hasProfilePhoto: true }), false);
  assert.strictEqual(isEligible({ isNewSignup: true, hasProfilePhoto: false, isInternal: true }), false);
});
