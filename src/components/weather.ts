export interface WeatherData {
  conditionId: number;
  description: string;
  temperature: number;
  observedAt: number;
  sunrise: number;
  sunset: number;
}

export type WeatherScene = 'sunny' | 'night' | 'cloudy' | 'rain' | 'snow';

// WMO codes returned by Open-Meteo, rather than OpenWeather condition IDs.
export const weatherDescriptions: Record<number, string> = {
  0: '快晴', 1: '晴れ', 2: '一部曇り', 3: '曇り', 45: '霧', 48: '着氷性の霧',
  51: '弱い霧雨', 53: '霧雨', 55: '強い霧雨', 56: '弱い着氷性の霧雨', 57: '強い着氷性の霧雨',
  61: '弱い雨', 63: '雨', 65: '強い雨', 66: '弱い着氷性の雨', 67: '強い着氷性の雨',
  71: '弱い雪', 73: '雪', 75: '強い雪', 77: '雪粒',
  80: '弱いにわか雨', 81: 'にわか雨', 82: '強いにわか雨',
  85: '弱いにわか雪', 86: '強いにわか雪', 95: '雷雨', 96: 'ひょうを伴う雷雨', 97: '激しい雷雨', 99: '激しいひょうを伴う雷雨',
};

export function parseWeather(value: unknown): WeatherData {
  if (!value || typeof value !== 'object') throw new Error('Invalid weather data');
  const data = value as Record<string, unknown>;
  for (const key of ['conditionId', 'temperature', 'observedAt', 'sunrise', 'sunset']) {
    if (typeof data[key] !== 'number' || !Number.isFinite(data[key])) throw new Error('Invalid weather data');
  }
  if (typeof data.description !== 'string' || !data.description.trim() || data.description.length > 100 ||
      !Number.isInteger(data.conditionId) || !Object.hasOwn(weatherDescriptions, Number(data.conditionId)) ||
      Number(data.observedAt) <= 0 || Number(data.sunrise) <= 0 || Number(data.sunrise) >= Number(data.sunset)) {
    throw new Error('Invalid weather data');
  }
  return data as unknown as WeatherData;
}

// Never present an old static build's weather as current weather.
export function isFreshWeather(data: WeatherData, now = Date.now() / 1000) {
  return now - data.observedAt <= 2 * 60 * 60 && data.observedAt <= now + 5 * 60;
}

export function selectWeatherScene(data: WeatherData, now = Date.now() / 1000): WeatherScene {
  const id = data.conditionId;
  if (id === 0 || id === 1) return now >= data.sunrise && now < data.sunset ? 'sunny' : 'night';
  if ([71, 73, 75, 77, 85, 86].includes(id)) return 'snow';
  if ((id >= 51 && id <= 67) || (id >= 80 && id <= 82) || id >= 95) return 'rain';
  // Clouds and atmospheric conditions (mist, haze, etc.) use the cloudy art.
  return 'cloudy';
}
