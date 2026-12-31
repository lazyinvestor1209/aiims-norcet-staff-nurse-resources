// Held draft only. Run from repo root with exact source commit present:
// node Drafts/SSC/Mocks/chsl-2026-tier1-mock-08/verify-locale-parity.cjs
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const { execFileSync } = require('node:child_process');
const meta = JSON.parse(fs.readFileSync(path.join(__dirname, 'evidence.json'), 'utf8'));
const sourceDir = 'content/ssc/mocks/chsl-2026-tier1-mock-08/';
const getSource = name => {
  const p = sourceDir + name + '.json';
  const pin = meta.sourceFiles.find(x => x.path === p);
  assert.ok(pin, p);
  const bytes = execFileSync('git', ['show', meta.sourceCommit + ':' + p], { maxBuffer: 8 * 1024 * 1024 });
  assert.equal(crypto.createHash('sha256').update(bytes).digest('hex'), pin.sha256, p);
  assert.equal(execFileSync('git', ['rev-parse', meta.sourceCommit + ':' + p], { encoding: 'utf8' }).trim(), pin.blob, p);
  return JSON.parse(bytes.toString('utf8'));
};
assert.equal(meta.releaseState, 'held');
const manifest = getSource('manifest');
assert.equal(manifest.questions, 100);
assert.equal(manifest.minutes, 60);
assert.equal(manifest.correctMarks, 2);
assert.equal(manifest.penalty, 0.5);
const en = getSource('english');
assert.equal(en.length, 25);
assert.equal(fs.existsSync(path.join(__dirname, 'locales/hi/english.json')), false);
const ids = new Set(en.map(q => q.id));
let rows = 0;
const names = ['reasoning','quant','general-awareness'];
assert.deepEqual(meta.localeFiles, names.map(n => 'locales/hi/' + n + '.json'));
for (const name of names) {
  const src = getSource(name);
  const hi = JSON.parse(fs.readFileSync(path.join(__dirname, 'locales/hi', name + '.json'), 'utf8'));
  assert.equal(src.length, 25);
  assert.equal(hi.length, 25);
  for (let i = 0; i < src.length; i++) {
    const s = src[i], h = hi[i];
    assert.deepEqual(Object.keys(h).sort(), ['id','language','text','options','answer','optionRationales','rationale','reviewed'].sort());
    assert.equal(h.id, s.id);
    assert.ok(!ids.has(h.id), h.id);
    ids.add(h.id);
    assert.equal(h.answer, s.answer);
    assert.equal(h.language, 'hi');
    assert.equal(h.reviewed, false);
    assert.match(h.text, /[\u0900-\u097F]/u);
    assert.equal(h.options.length, 4);
    assert.equal(h.optionRationales.length, 4);
    assert.equal(new Set(h.options).size, 4);
    assert.ok(h.options.every(v => typeof v === 'string' && v.trim()));
    assert.ok(h.optionRationales.every(v => typeof v === 'string' && /[\u0900-\u097F]/u.test(v)));
    assert.equal(h.rationale, h.optionRationales.map((v, j) => 'ABCD'[j] + '. ' + (j === s.answer ? 'सही' : 'गलत') + '। ' + v).join('\n\n'));
    rows++;
  }
}
assert.equal(rows, 75);
assert.equal(ids.size, 100);
assert.deepEqual([...ids].sort(), [...manifest.questionIds].sort());
assert.equal(meta.counts.hindiReviewed, 0);
assert.equal(meta.difficulty.level, 'L3');
const dims = meta.difficulty.dimensions;
assert.equal(Math.round((dims.conceptualComplexity*.30 + dims.itemDifficulty*.25 + dims.timeDemand*.20 + dims.multiStepReasoning*.15 + dims.distractorComplexity*.10)*100)/100, meta.difficulty.weightedScore);
console.log('Held CHSL08: 75 complete locale rows, 25 English-only, 300 options/rationales, exact IDs and answer indices, source SHA-256 and Git blob pins, L3 evidence. Independent language review and safe runtime integration still required.');
