import { isFreshWeather, parseWeather, weatherDescriptions } from '../components/weather.ts';

const interval = 10 * 60 * 1000;
const attribution = {
  name: 'Open-Meteo', url: 'https://open-meteo.com/',
  license: 'CC BY 4.0', licenseUrl: 'https://creativecommons.org/licenses/by/4.0/',
  modifications: '天気コードを日本語表記とASCIIアートに変換',
};

const failure = (status: number) => Response.json({ error: '天気を取得できません。しばらくしてから再度お試しください。' }, {
  status,
  headers: { 'Cache-Control': 'no-store', 'Vercel-CDN-Cache-Control': 'no-store', 'Retry-After': '600' },
});

// Coalesce simultaneous requests and reuse results (including failures) per warm instance.
// CDN caching provides another layer; neither layer is an account-wide quota guarantee.
export function createWeatherService(requestFetch: typeof fetch = fetch, now = Date.now) {
  let cached: Response | undefined;
  let expiresAt = 0;
  let inFlight: Promise<Response> | undefined;

  const load = async (): Promise<Response> => {
    const url = new URL('https://api.open-meteo.com/v1/forecast');
    url.search = new URLSearchParams({
      latitude: '35.6812', longitude: '139.7671',
      current: 'temperature_2m,weather_code', daily: 'sunrise,sunset',
      temperature_unit: 'celsius', timezone: 'Asia/Tokyo', timeformat: 'unixtime', forecast_days: '1',
    }).toString();
    try {
      const response = await requestFetch(url, { signal: AbortSignal.timeout(10000) });
      if (!response.ok) return failure(response.status === 429 ? 503 : 502);
      const data = await response.json();
      if (data?.current_units?.temperature_2m !== '°C' || data?.current_units?.time !== 'unixtime') return failure(502);
      const weather = parseWeather({
        conditionId: data?.current?.weather_code,
        description: weatherDescriptions[data?.current?.weather_code],
        temperature: data?.current?.temperature_2m,
        observedAt: data?.current?.time,
        sunrise: data?.daily?.sunrise?.[0],
        sunset: data?.daily?.sunset?.[0],
      });
      if (!isFreshWeather(weather, now() / 1000)) return failure(502);
      return Response.json({ ...weather, attribution }, {
        headers: {
          'Cache-Control': 'public, max-age=0, must-revalidate',
          'Vercel-CDN-Cache-Control': 'max-age=600, stale-while-revalidate=60',
          Link: `<${attribution.licenseUrl}>; rel="license", <${attribution.url}>; rel="author"`,
        },
      });
    } catch {
      return failure(502);
    }
  };

  return async (): Promise<Response> => {
    if (cached && now() < expiresAt) return cached.clone();
    if (!inFlight) {
      inFlight = load().then(response => {
        cached = response;
        expiresAt = now() + interval;
        return response;
      }).finally(() => { inFlight = undefined; });
    }
    return (await inFlight).clone();
  };
}

export const weatherResponse = createWeatherService();
