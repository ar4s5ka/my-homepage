import test from 'node:test';
import assert from 'node:assert/strict';
import { createWeatherService } from '../src/server/openmeteo.ts';

const now = Math.floor(Date.now() / 1000);
const upstream = {
  current: { weather_code: 0, temperature_2m: 10.5, time: now },
  current_units: { temperature_2m: '°C', time: 'unixtime' },
  daily: { sunrise: [now - 1000], sunset: [now + 1000] },
  extra: 'must not be published',
};

test('API returns only weather fields and caches successful responses for 10 minutes on Vercel', async () => {
  let requested;
  const service = createWeatherService(async (url, options) => {
    requested = url;
    assert.ok(options.signal);
    return Response.json(upstream);
  });
  const response = await service();
  assert.equal(requested.origin, 'https://api.open-meteo.com');
  assert.equal(requested.searchParams.get('latitude'), '35.6812');
  assert.equal(requested.searchParams.get('timezone'), 'Asia/Tokyo');
  assert.equal(requested.searchParams.get('timeformat'), 'unixtime');
  assert.equal(requested.searchParams.get('forecast_days'), '1');
  assert.equal(requested.searchParams.get('current'), 'temperature_2m,weather_code');
  assert.equal(requested.searchParams.get('appid'), null);
  assert.equal(requested.searchParams.get('apikey'), null);
  assert.equal(response.status, 200);
  assert.match(response.headers.get('Vercel-CDN-Cache-Control'), /max-age=600/);
  const body = await response.text();
  assert.ok(!body.includes('test-secret'));
  assert.ok(!body.includes('must not be published'));
  const { attribution, ...weather } = JSON.parse(body);
  assert.match(response.headers.get('Link'), /rel="license"/);
  assert.equal(attribution.name, 'Open-Meteo');
  assert.equal(attribution.license, 'CC BY 4.0');
  assert.ok(attribution.modifications.includes('ASCII'));
  assert.deepEqual(weather, {
    conditionId: 0, description: '快晴', temperature: 10.5, observedAt: now,
    sunrise: now - 1000, sunset: now + 1000,
  });
});

test('API errors, timeouts, malformed and stale data return safe uncached errors', async () => {
  const cases = [
    async () => new Response('upstream secret', { status: 401 }),
    async () => { throw new Error('https://example.com?appid=test-secret'); },
    async () => Response.json({}),
    async () => Response.json({ ...upstream, current: { ...upstream.current, time: now - 7201 } }),
    async () => Response.json({ ...upstream, current_units: { temperature_2m: '°F', time: 'unixtime' } }),
    async () => new Response('not json'),
  ];
  for (const requestFetch of cases) {
    const response = await createWeatherService(requestFetch)();
    assert.equal(response.status, 502);
    assert.equal(response.headers.get('Cache-Control'), 'no-store');
    assert.equal(response.headers.get('Retry-After'), '600');
    const text = await response.text();
    assert.ok(!text.includes('test-secret'));
    assert.ok(!text.includes('upstream secret'));
  }
});

test('concurrent callers and subsequent requests reuse one upstream call until expiry', async () => {
  let calls = 0;
  let clock = now * 1000;
  const service = createWeatherService(async () => {
    calls++;
    return Response.json(upstream);
  }, () => clock);
  const responses = await Promise.all(Array.from({ length: 20 }, () => service()));
  assert.equal(calls, 1);
  for (const response of responses) assert.equal((await response.json()).conditionId, 0);
  clock += 599999;
  await service();
  assert.equal(calls, 1);
  clock++;
  await service();
  assert.equal(calls, 2);
});

test('rate limiting returns a temporary failure and prevents repeated upstream calls', async () => {
  let calls = 0;
  const service = createWeatherService(async () => {
    calls++;
    return new Response('rate limited', { status: 429 });
  });
  assert.equal((await service()).status, 503);
  assert.equal((await service()).status, 503);
  assert.equal(calls, 1);
});
