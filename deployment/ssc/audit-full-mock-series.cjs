'use strict';
// Read-only SSC full-length mock inventory gate. Never publishes, edits, or generates content.
// Usage: node deployment/ssc/audit-full-mock-series.cjs
const fs = require('node:fs'), path = require('node:path'), crypto = require('node:crypto');
const dir = path.resolve(__dirname, '../../content/ssc');
const norm = v => String(v || '').normalize('NFKC').toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');
const digest = v => crypto.createHash('sha256').update(v, 'utf8').digest('hex');
const must = (v, reason) => { if (!v) throw Error('SSC mock audit: ' + reason); };
const index = JSON.parse(fs.readFileSync(path.join(dir, 'source-index.json'), 'utf8'));
function load(ref) {
  must(/^mocks\/[a-z0-9-]+\/(?:manifest|reasoning|general-awareness|quant|english)\.json$/.test(ref.path), 'unsafe path ' + ref.path);
  const raw = fs.readFileSync(path.join(dir, ref.path), 'utf8');
  must(digest(raw) === ref.sha256, 'source checksum ' + ref.path);
  const data = JSON.parse(raw);
  must(ref.count === (Array.isArray(data) ? data.length : 1), 'count mismatch ' + ref.path);
  return data;
}
const manifests = index.mockManifests.map(load);
const refs = index.questionBatches.filter(x => x.path.startsWith('mocks/'));
const all = new Map(), stems = new Map(), objectives = new Map();
const profiles = {};
for (const m of manifests) {
  const prefix = 'mocks/' + m.id + '/';
  const sources = refs.filter(x => x.path.startsWith(prefix));
  const questions = sources.flatMap(load);
  must(questions.length === m.questions && m.questionIds.length === m.questions, 'incomplete ' + m.id);
  must(new Set(m.questionIds).size === m.questions, 'repeated manifest ID ' + m.id);
  const local = new Set(questions.map(q => q.id));
  must(local.size === m.questions && m.questionIds.every(x => local.has(x)), 'manifest mismatch ' + m.id);
  for (const q of questions) {
    must(q.purpose === 'mock' && q.mockId === m.id && q.reviewed === true, 'unreviewed/wrong owner ' + q.id);
    for (const [key, map] of [[q.id, all], [norm(q.text), stems], [norm(q.objective), objectives]]) {
      must(key && !map.has(key), 'duplicate ' + q.id + ' versus ' + map.get(key));
      map.set(key, q.id);
    }
    must(Array.isArray(q.options) && q.options.length === 4 && Number.isInteger(q.answer) && q.answer >= 0 && q.answer < 4, 'answer shape ' + q.id);
  }
  if (m.profileId === 'cgl-2026-tier1') {
    must(m.questions === 100 && m.minutes === 60 && m.correctMarks === 2 && m.penalty === 0.5, 'CGL 2026 pattern ' + m.id);
    must(sources.length === 4 && ['reasoning','general-awareness','quant','english'].every(section =>
      sources.some(r => r.path === prefix + section + '.json' && r.count === 25)), 'CGL four 25-question sections ' + m.id);
  }
  profiles[m.profileId] = (profiles[m.profileId] || 0) + 1;
}
must(manifests.length === index.expectedCounts.mockCount && all.size === index.expectedCounts.mockQuestionCount, 'index aggregate mismatch');
const target = 100;
const specialIds = new Set(require('../../website/practice-schedule.js').specialCandidates.filter(row=>row.family==='ssc').map(row=>row.id));
const specialFullMocks = manifests.filter(m=>specialIds.has(m.id)).length;
const regularFullMocks = manifests.length-specialFullMocks;
console.log(JSON.stringify({
  inventory: 'canonical reviewed SSC source only; deployed production availability not asserted',
  fullMocks: manifests.length, regularFullMocks, specialFullMocks, target, remainingRegularMocks: Math.max(0, target-regularFullMocks),
  mockExclusiveQuestions: all.size, byProfile: profiles,
  exclusions: 'practice banks, chapter quizzes and drafts are excluded; special papers are shown separately from the regular target'
}, null, 2));
