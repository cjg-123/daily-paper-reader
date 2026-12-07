const assert = require('node:assert/strict');
global.window = {};
global.document = {readyState: 'loading', addEventListener() {}};
require('../app/subscriptions.manager.js');
const api = window.SubscriptionsManager.__test;
const cfg = {subscriptions: {intent_profiles: [{tag: 'science', enabled: true,
  paper_sources: ['openalex'], keywords: [{keyword: 'discovery'}], intent_queries: []}]}};
const normalized = api.normalizeSubscriptions(cfg);
assert.deepEqual(normalized.subscriptions.intent_profiles[0].paper_sources, ['openalex']);
const updated = api.ensureSourceBackendsForProfiles(cfg);
assert.equal(Boolean(updated.source_backends && updated.source_backends.openalex), false);
console.log('OpenAlex subscription round-trip passed');
