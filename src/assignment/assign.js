'use strict';
/**
 * Deterministic variant assignment.
 *
 * A user is hashed together with the experiment key, so:
 *  - the same user always lands in the same group (sticky across sessions/devices),
 *  - assignments are independent between experiments,
 *  - no assignment table is needed (any service can recompute it).
 */
const crypto = require('node:crypto');

const EXPERIMENT = Object.freeze({
  key: 'onboarding_step3_profile_photo_v1',
  variants: [
    { name: 'control', weight: 34 },
    { name: 'photo_spotlight', weight: 33 },
    { name: 'save_nudge', weight: 33 },
  ],
});

/** Map a string to a stable number in [0, 1). */
function hashToUnit(input) {
  const hex = crypto.createHash('sha256').update(input).digest('hex').slice(0, 13); // 52 bits
  return parseInt(hex, 16) / 2 ** 52;
}

/**
 * Pick a variant for a user.
 * @param {string} userId
 * @param {{key:string, variants:{name:string, weight:number}[]}} experiment
 * @returns {string} variant name
 */
function assignVariant(userId, experiment = EXPERIMENT) {
  if (!userId) throw new Error('userId is required');
  const total = experiment.variants.reduce((s, v) => s + v.weight, 0);
  if (total <= 0) throw new Error('variant weights must sum to more than 0');
  const point = hashToUnit(`${experiment.key}:${userId}`) * total;
  let cumulative = 0;
  for (const v of experiment.variants) {
    cumulative += v.weight;
    if (point < cumulative) return v.name;
  }
  return experiment.variants[experiment.variants.length - 1].name;
}

/**
 * Decide whether a user is eligible for the experiment.
 * Only new users without a photo who reach step 3 are included.
 */
function isEligible(user) {
  return Boolean(
    user &&
      user.isNewSignup &&
      !user.hasProfilePhoto &&
      !user.isInternal
  );
}

module.exports = { EXPERIMENT, assignVariant, hashToUnit, isEligible };
