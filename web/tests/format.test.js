import test from 'node:test';
import assert from 'node:assert/strict';
import { bytes, duration } from '../src/format.ts';

test('formats measurements and missing data', () => {
  assert.equal(bytes(null), 'Unavailable');
  assert.equal(bytes(2 ** 30), '1.0 GiB');
  assert.equal(bytes(2 ** 20), '1.0 MiB');
});
test('formats uptime and clamps negative values', () => {
  assert.equal(duration(90060), '1d 1h 1m');
  assert.equal(duration(-1), '0d 0h 0m');
});
