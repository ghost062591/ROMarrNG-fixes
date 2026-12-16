import test from 'node:test';
import assert from 'node:assert/strict';
import { turnFor, standings } from '../romarr/pass-pad.mjs';
test('first player rotates, handicaps apply per turn, best remains raw', () => {
  const players = [
    { name: 'First', offset: 3 },
    { name: 'Second', offset: -1 },
  ];
  assert.deepEqual(
    [0, 1, 2, 3].map((n) => turnFor(n, 2)),
    [0, 1, 1, 0],
  );
  const scores = [5, 10, 4, 1];
  const rows = standings(players, scores, false);
  assert.equal(rows[0].total, 12);
  assert.equal(rows[1].total, 12);
  assert.equal(rows[0].best, 5);
  assert.equal(standings(players, [1, 8], true)[0].name, 'First');
});
