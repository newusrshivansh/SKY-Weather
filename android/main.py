import json
import ssl
import threading
import urllib.parse
import urllib.request
import certifi

from datetime import datetime
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.graphics import Color, RoundedRectangle, Ellipse
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView


Window.clearcolor = (0.025, 0.04, 0.09, 1)
Window.softinput_mode = "pan"

BG = (0.025, 0.04, 0.09, 1)
WHITE = (0.91, 0.94, 1, 1)
MUTED = (0.59, 0.67, 0.81, 1)
ACCENT = (0.65, 0.72, 1, 1)


def api_json(url):
    request = urllib.request.Request(
        url, headers={"User-Agent": "SKY-Weather-Android/1.0"}
    )
    context = ssl.create_default_context(cafile=certifi.where())
    with urllib.request.urlopen(request, timeout=20, context=context) as response:
        return json.loads(response.read())


def weather_label(code, night=False):
    if code == 0:
        return "Clear Night" if night else "Clear Sky", "🌙" if night else "☀"
    if code in (1, 2):
        return "Partly Cloudy", "☁"
    if code == 3:
        return "Overcast", "☁"
    if code in (45, 48):
        return "Foggy", "🌫"
    if code in (51, 53, 55, 56, 57):
        return "Drizzle", "🌦"
    if code in (61, 63, 65, 66, 67):
        return "Rain", "🌧"
    if code in (71, 73, 75, 77):
        return "Snow", "❄"
    if code in (80, 81, 82):
        return "Rain Showers", "🌧"
    if code in (95, 96, 99):
        return "Thunderstorm", "⛈"
    return "Weather", "☁"


def get_weather(lat, lon):
    params = urllib.parse.urlencode({
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,is_day,precipitation,weather_code,wind_speed_10m",
        "hourly": "temperature_2m,precipitation_probability",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min",
        "forecast_days": 7,
        "timezone": "auto"
    })
    data = api_json("https://api.open-meteo.com/v1/forecast?" + params)
    return data


def search_city(name):
    params = urllib.parse.urlencode({
        "name": name, "count": 10, "language": "en", "format": "json"
    })
    data = api_json(
        "https://geocoding-api.open-meteo.com/v1/search?" + params
    )
    return data.get("results", [])


class GlassCard(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = kwargs.get("orientation", "vertical")
        self.padding = kwargs.get("padding", dp(16))
        self.spacing = kwargs.get("spacing", dp(8))
        with self.canvas.before:
            Color(0.12, 0.17, 0.29, 0.72)
            self.panel = RoundedRectangle(
                pos=self.pos, size=self.size, radius=[dp(24)]
            )
            Color(0.52, 0.62, 0.92, 0.13)
            self.outline = RoundedRectangle(
                pos=self.pos, size=self.size, radius=[dp(24)]
            )
        self.bind(pos=self.draw, size=self.draw)

    def draw(self, *_):
        self.panel.pos = self.pos
        self.panel.size = self.size
        self.outline.pos = self.pos
        self.outline.size = self.size


def text_label(text, size=14, color=WHITE, bold=False, height=None):
    label = Label(
        text=str(text),
        font_size=dp(size),
        color=color,
        bold=bold,
        halign="left",
        valign="middle",
        size_hint_y=None,
        height=dp(height or size * 1.7),
    )
    label.bind(size=lambda obj, val: setattr(obj, "text_size", val))
    return label


class SkyAndroid(App):
    def build(self):
        self.title = "SKY Weather"
        self.city = "Delhi"
        self.country = "India"
        self.lat = 28.6139
        self.lon = 77.2090
        self.loading = False

        root = FloatLayout()

        with root.canvas.before:
            Color(*BG)
            self.background = RoundedRectangle(
                pos=root.pos, size=root.size
            )
            Color(0.19, 0.25, 0.55, 0.13)
            self.glow1 = Ellipse(
                pos=(-dp(130), dp(400)), size=(dp(330), dp(330))
            )
            Color(0.25, 0.42, 0.65, 0.09)
            self.glow2 = Ellipse(
                pos=(dp(180), dp(80)), size=(dp(300), dp(300))
            )

        root.bind(size=self.resize_bg, pos=self.resize_bg)

        scroll = ScrollView(
            size_hint=(1, 1), do_scroll_x=False,
            bar_width=dp(2)
        )
        self.content = BoxLayout(
            orientation="vertical",
            padding=[dp(19), dp(20), dp(19), dp(30)],
            spacing=dp(15),
            size_hint_y=None
        )
        self.content.bind(
            minimum_height=self.content.setter("height")
        )
        scroll.add_widget(self.content)
        root.add_widget(scroll)

        header = BoxLayout(
            orientation="horizontal",
            size_hint_y=None, height=dp(82)
        )
        brand = BoxLayout(orientation="vertical", spacing=dp(1))
        brand.add_widget(text_label("SKY", 29, ACCENT, True, 39))
        brand.add_widget(text_label("WEATHER EXPERIENCE", 9, MUTED, True, 18))
        header.add_widget(brand)

        clock_box = BoxLayout(
            orientation="vertical", spacing=dp(0),
            size_hint_x=None, width=dp(145)
        )
        self.clock_label = text_label("--:--:--", 21, WHITE, True, 32)
        self.date_label = text_label("--", 10, MUTED, False, 22)
        self.clock_label.halign = "right"
        self.date_label.halign = "right"
        clock_box.add_widget(self.clock_label)
        clock_box.add_widget(self.date_label)
        header.add_widget(clock_box)
        self.content.add_widget(header)

        search = BoxLayout(
            size_hint_y=None, height=dp(52), spacing=dp(8)
        )
        self.search_input = TextInput(
            hint_text="Search any city worldwide...",
            multiline=False,
            font_size=dp(14),
            foreground_color=WHITE,
            hint_text_color=MUTED,
            background_normal="",
            background_active="",
            background_color=(0.13, 0.18, 0.29, 1),
            padding=[dp(14), dp(14)],
            cursor_color=ACCENT
        )
        self.search_input.bind(on_text_validate=self.do_search)
        search.add_widget(self.search_input)

        search_button = Button(
            text="GO",
            size_hint_x=None, width=dp(60),
            background_normal="",
            background_color=(0.34, 0.40, 0.77, 1),
            color=WHITE, bold=True
        )
        search_button.bind(on_release=self.do_search)
        search.add_widget(search_button)
        self.content.add_widget(search)

        self.status = text_label("LOADING ATMOSPHERE...", 10, MUTED)
        self.content.add_widget(self.status)

        self.hero = GlassCard(
            size_hint_y=None, height=dp(265),
            padding=dp(21), spacing=dp(5)
        )
        self.location_label = text_label("DELHI, INDIA", 12, MUTED, True)
        self.condition_label = text_label("Preparing your sky...", 15, WHITE)
        self.icon_label = text_label("☁", 39, ACCENT, True, 55)
        self.temperature_label = text_label("--°", 65, WHITE, True, 77)
        self.feels_label = text_label("Feels like --°", 12, MUTED)
        for widget in (
            self.location_label, self.condition_label,
            self.icon_label, self.temperature_label, self.feels_label
        ):
            self.hero.add_widget(widget)
        self.content.add_widget(self.hero)

        self.content.add_widget(
            text_label("YOUR ATMOSPHERE", 11, MUTED, True)
        )

        stats = GridLayout(
            cols=3, spacing=dp(8),
            size_hint_y=None, height=dp(104)
        )
        self.humidity_value = text_label("--%", 21, WHITE, True, 32)
        self.wind_value = text_label("--", 21, WHITE, True, 32)
        self.precip_value = text_label("--", 21, WHITE, True, 32)

        for title, value, unit in (
            ("HUMIDITY", self.humidity_value, "Humidity"),
            ("WIND", self.wind_value, "km/h"),
            ("RAIN", self.precip_value, "mm"),
        ):
            card = GlassCard(padding=dp(9), spacing=dp(3))
            card.add_widget(text_label(title, 9, MUTED, True, 19))
            card.add_widget(value)
            card.add_widget(text_label(unit, 9, MUTED, False, 17))
            stats.add_widget(card)
        self.content.add_widget(stats)

        self.content.add_widget(
            text_label("HOURLY FORECAST", 11, MUTED, True)
        )
        self.hourly_card = GlassCard(
            size_hint_y=None, height=dp(94),
            padding=dp(14), spacing=dp(6)
        )
        self.hourly_label = text_label(
            "Waiting for forecast...", 12, WHITE, False, 52
        )
        self.hourly_card.add_widget(self.hourly_label)
        self.content.add_widget(self.hourly_card)

        self.content.add_widget(
            text_label("NEXT 7 DAYS", 11, MUTED, True)
        )
        self.daily_card = GlassCard(
            size_hint_y=None, height=dp(270),
            padding=dp(14), spacing=dp(5)
        )
        self.daily_label = text_label(
            "Forecast will appear here.", 12, WHITE, False, 230
        )
        self.daily_card.add_widget(self.daily_label)
        self.content.add_widget(self.daily_card)

        self.content.add_widget(
            text_label("MADE TO FEEL THE SKY  •  SKY WEATHER", 9, MUTED)
        )

        Clock.schedule_interval(self.update_clock, 1)
        Clock.schedule_interval(lambda dt: self.refresh(), 900)
        Clock.schedule_once(lambda dt: self.refresh(), 0.5)
        return root

    def resize_bg(self, widget, *_):
        self.background.pos = widget.pos
        self.background.size = widget.size

    def update_clock(self, *_):
        now = datetime.now()
        self.clock_label.text = now.strftime("%I:%M:%S %p")
        self.date_label.text = now.strftime("%A, %d %B")

    def refresh(self):
        if self.loading:
            return
        self.loading = True
        self.status.text = "UPDATING YOUR SKY..."
        threading.Thread(target=self.fetch_weather, daemon=True).start()

    def fetch_weather(self):
        try:
            data = get_weather(self.lat, self.lon)
            Clock.schedule_once(lambda dt: self.show_weather(data))
        except Exception as error:
            Clock.schedule_once(
                lambda dt: self.show_error(str(error))
            )

    def show_error(self, message):
        self.loading = False
        self.status.text = "WEATHER UNAVAILABLE  •  CHECK CONNECTION"
        self.feels_label.text = message[:100]

    def show_weather(self, data):
        self.loading = False
        current = data["current"]
        code = current["weather_code"]
        condition, icon = weather_label(
            code, current["is_day"] == 0
        )
        self.status.text = "LIVE WEATHER  •  OPEN-METEO"
        self.location_label.text = (
            f"{self.city.upper()}, {self.country.upper()}"
        )
        self.condition_label.text = condition
        self.icon_label.text = icon
        self.temperature_label.text = f"{round(current['temperature_2m'])}°"
        self.feels_label.text = (
            f"Feels like {round(current['apparent_temperature'])}°C"
        )
        self.humidity_value.text = f"{current['relative_humidity_2m']}%"
        self.wind_value.text = f"{round(current['wind_speed_10m'])}"
        self.precip_value.text = f"{current['precipitation']}"

        hourly = data.get("hourly", {})
        times = hourly.get("time", [])[:6]
        temps = hourly.get("temperature_2m", [])[:6]
        rain = hourly.get("precipitation_probability", [])[:6]
        parts = []
        for time, temp, chance in zip(times, temps, rain):
            parts.append(
                f"{time[11:16]}   {round(temp)}°   {chance}% rain"
            )
        self.hourly_label.text = "     •     ".join(parts) if parts else "No hourly data"

        daily = data.get("daily", {})
        dates = daily.get("time", [])
        highs = daily.get("temperature_2m_max", [])
        lows = daily.get("temperature_2m_min", [])
        codes = daily.get("weather_code", [])
        rows = []
        for date, high, low, day_code in zip(dates, highs, lows, codes):
            label, symbol = weather_label(day_code)
            day = datetime.strptime(date, "%Y-%m-%d").strftime("%a, %d %b")
            rows.append(
                f"{day}     {symbol} {label}     {round(low)}° / {round(high)}°"
            )
        self.daily_label.text = "\n".join(rows)

    def do_search(self, *_):
        query = self.search_input.text.strip()
        if not query:
            return
        self.status.text = f"SEARCHING FOR {query.upper()}..."
        threading.Thread(
            target=self.search_worker, args=(query,), daemon=True
        ).start()

    def search_worker(self, query):
        try:
            results = search_city(query)
            if not results:
                Clock.schedule_once(
                    lambda dt: self.search_error("No matching city found.")
                )
                return
            place = results[0]
            Clock.schedule_once(
                lambda dt: self.set_city(place)
            )
        except Exception as error:
            Clock.schedule_once(
                lambda dt: self.search_error(str(error))
            )

    def search_error(self, message):
        self.status.text = message[:100]

    def set_city(self, place):
        self.city = place.get("name", "Unknown")
        self.country = place.get("country", "")
        self.lat = place["latitude"]
        self.lon = place["longitude"]
        self.search_input.text = ""
        self.refresh()


if __name__ == "__main__":
    SkyAndroid().run()
