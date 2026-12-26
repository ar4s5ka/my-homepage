"""Offline tests: never call OpenWeather or use a real API key."""
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

spec = importlib.util.spec_from_file_location("openweather", Path(__file__).resolve().parents[1] / "API" / "openweather.py")
weather = importlib.util.module_from_spec(spec)
spec.loader.exec_module(weather)


class WeatherTests(unittest.TestCase):
    def test_feed_is_atomic_and_contains_only_display_data(self):
        response = Mock(ok=True)
        response.json.return_value = {
            "weather": [{"id": 800, "description": "晴天"}],
            "main": {"temp": 10.5}, "dt": 1800000000,
            "sys": {"sunrise": 1799980000, "sunset": 1800020000},
        }
        with patch.object(weather.requests, "get", return_value=response) as get:
            data = weather.fetch_weather("test-secret-key")
        self.assertEqual(get.call_args.kwargs["timeout"], 10)
        self.assertEqual(get.call_args.kwargs["params"]["appid"], "test-secret-key")
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "weather.json"
            with patch.object(weather, "OUTPUT", output):
                weather.save_weather(data)
            text = output.read_text(encoding="utf-8")
            self.assertNotIn("test-secret-key", text)
            self.assertEqual(json.loads(text)["description"], "晴天")
            self.assertFalse(output.with_suffix(".json.tmp").exists())

    def test_http_error_does_not_expose_url_or_key(self):
        with patch.object(weather.requests, "get", return_value=Mock(ok=False, status_code=401)):
            with self.assertRaisesRegex(ValueError, "^OpenWeather API: HTTP 401$"):
                weather.fetch_weather("test-secret-key")

    def test_network_error_does_not_expose_url_or_key(self):
        error = weather.requests.ConnectionError("https://example.com?appid=test-secret-key")
        with patch.dict(weather.os.environ, {"OPENWEATHER_API_KEY": "test-secret-key"}), \
                patch.object(weather.sys, "argv", ["openweather.py"]), \
                patch.object(weather.requests, "get", side_effect=error), \
                patch.object(weather.sys, "stderr", new_callable=io.StringIO) as stderr:
            self.assertEqual(weather.main(), 1)
        self.assertNotIn("test-secret-key", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
