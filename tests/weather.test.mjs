import test from 'node:test';
import assert from 'node:assert/strict';
import { parseWeather, isFreshWeather, selectWeatherScene } from '../src/components/weather.ts';
import { SunnySky } from '../src/components/asciiSunny.ts';
import { Rain } from '../src/components/asciiRain.ts';
import { CloudySky } from '../src/components/asciiCloudy.ts';
import { Snow } from '../src/components/asciiSnow.ts';
import { NightSky } from '../src/components/asciiNight.ts';

const day = {
  conditionId: 0, description: '快晴', temperature: 10.5,
  observedAt: 1800000000, sunrise: 1799980000, sunset: 1800020000,
};

test('clear sky switches exactly at sunrise and sunset, irrespective of viewer timezone', () => {
  assert.equal(selectWeatherScene(day, day.sunrise - 1), 'night');
  assert.equal(selectWeatherScene(day, day.sunrise), 'sunny');
  assert.equal(selectWeatherScene(day, day.sunset - 1), 'sunny');
  assert.equal(selectWeatherScene(day, day.sunset), 'night');
  assert.equal(selectWeatherScene({ ...day, conditionId: 1 }, day.sunset), 'night');
});

test('clouds, rain, drizzle, thunder, snow and mist retain their weather at night', () => {
  for (const [conditionId, scene] of [[2, 'cloudy'], [3, 'cloudy'], [45, 'cloudy'], [48, 'cloudy'],
    [51, 'rain'], [53, 'rain'], [55, 'rain'], [56, 'rain'], [57, 'rain'],
    [61, 'rain'], [63, 'rain'], [65, 'rain'], [66, 'rain'], [67, 'rain'],
    [71, 'snow'], [73, 'snow'], [75, 'snow'], [77, 'snow'], [85, 'snow'], [86, 'snow'],
    [80, 'rain'], [81, 'rain'], [82, 'rain'], [95, 'rain'], [96, 'rain'], [97, 'rain'], [99, 'rain']]) {
    for (const now of [day.sunrise + 1, day.sunset + 1]) {
      assert.equal(selectWeatherScene({ ...day, conditionId }, now), scene);
    }
  }
});

test('missing, malformed and nonfinite weather is rejected', () => {
  assert.deepEqual(parseWeather(day), day);
  for (const value of [null, {}, { ...day, conditionId: '0' }, { ...day, conditionId: 800 }, { ...day, conditionId: 4 }, { ...day, temperature: NaN },
    { ...day, description: null }, { ...day, sunrise: day.sunset }, { ...day, observedAt: 0 }]) {
    assert.throws(() => parseWeather(value));
  }
});

test('stale and future data cannot be shown as current', () => {
  assert.equal(isFreshWeather(day, day.observedAt + 600), true);
  assert.equal(isFreshWeather(day, day.observedAt + 7201), false);
  assert.equal(isFreshWeather(day, day.observedAt - 301), false);
});

for (const Scene of [SunnySky, Rain, CloudySky, Snow, NightSky]) {
  test(`${Scene.name} animates within the 48 by 22 display`, () => {
    const scene = new Scene();
    const initial = scene.render();
    for (let frame = 0; frame < 24 * 20; frame++) scene.step(1 / 24);
    const animated = scene.render();
    assert.notEqual(animated, initial);
    for (const image of [initial, animated]) {
      const rows = image.split('\n');
      assert.equal(rows.length, 22);
      assert.ok(rows.every(row => row.length === 48));
      assert.ok(image.trim().length > 0);
      assert.ok(!image.includes('\x1b'));
    }
  });
}
