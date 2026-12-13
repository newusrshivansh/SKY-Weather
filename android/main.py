import json
import math
import random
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
from kivy.animation import Animation
from kivy.graphics import Color, RoundedRectangle, Ellipse, Rectangle, Line
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget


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
        return "Clear Night" if night else "Clear Sky", "MOON" if night else "SUN"
    if code in (1, 2):
        return "Partly Cloudy", "CLOUD"
    if code == 3:
        return "Overcast", "CLOUD"
    if code in (45, 48):
        return "Foggy", "FOG"
    if code in (51, 53, 55, 56, 57):
        return "Drizzle", "DRIZZLE"
    if code in (61, 63, 65, 66, 67):
        return "Rain", "RAIN"
    if code in (71, 73, 75, 77):
        return "Snow", "SNOW"
    if code in (80, 81, 82):
        return "Rain Showers", "RAIN"
    if code in (95, 96, 99):
        return "Thunderstorm", "STORM"
    return "Weather", "CLOUD"


def get_weather(lat, lon):
    params = urllib.parse.urlencode({
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,is_day,precipitation,weather_code,wind_speed_10m",
        "hourly": "temperature_2m,precipitation_probability,weather_code,is_day",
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
            Color(0.20, 0.29, 0.46, 0.38)
            self.panel = RoundedRectangle(
                pos=self.pos, size=self.size, radius=[dp(24)]
            )
            Color(0.78, 0.86, 1.0, 0.24)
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



class SkyBackdrop(Widget):
    """Lightweight, GPU-friendly animated weather scene for Android."""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.scene = "night"
        self.elapsed = 0.0
        self.clouds = []
        self.drops = []
        with self.canvas:
            self.base_color = Color(0.025, 0.04, 0.09, 1)
            self.base = Rectangle(pos=self.pos, size=self.size)
            self.bands = []
            for index in range(12):
                shade = Color(0.025, 0.04, 0.09, 1)
                rect = Rectangle(pos=(0, 0), size=(0, 0))
                self.bands.append((shade, rect, index))
            self.glow_color = Color(0.20, 0.40, 0.78, 0.16)
            self.glow = Ellipse(pos=(0, 0), size=(0, 0))
            self.sun_color = Color(1.0, 0.78, 0.40, 0)
            self.sun = Ellipse(pos=(0, 0), size=(0, 0))
            self.moon_color = Color(0.80, 0.88, 1.0, 0)
            self.moon = Ellipse(pos=(0, 0), size=(0, 0))
            self.star_color = Color(0.85, 0.91, 1.0, 0)
            self.stars = []
            for _ in range(16):
                self.stars.append((random.random(), random.random() * 0.68,
                                   random.uniform(1.2, 2.8),
                                   Ellipse(pos=(0, 0), size=(0, 0))))
            for i in range(4):
                shade = Color(0.72, 0.82, 0.91, 0.27)
                shapes = [Ellipse(pos=(0, 0), size=(0, 0)) for _ in range(3)]
                self.clouds.append({
                    "phase": random.random() * 1.25,
                    "y": random.uniform(0.68, 0.90),
                    "speed": random.uniform(0.012, 0.026),
                    "scale": random.uniform(0.75, 1.35),
                    "color": shade, "shapes": shapes
                })
            self.rain_color = Color(0.68, 0.82, 1.0, 0)
            for _ in range(16):
                line = Line(points=[0, 0, 0, 0], width=1.05)
                self.drops.append((random.random(), random.random(),
                                   random.uniform(0.55, 1.0), line))
        self.bind(pos=self._layout, size=self._layout)
        Clock.schedule_interval(self._animate, 1 / 24)
        self.set_scene("night")

    def _layout(self, *_):
        self.base.pos, self.base.size = self.pos, self.size
        w, h = self.size
        x, y = self.pos
        for shade, rect, index in self.bands:
            rect.pos = (x, y + h * index / 12)
            rect.size = (w, h / 18 + 1)
        self.glow.pos = (x + w * 0.35, y + h * 0.42)
        self.glow.size = (w * 0.78, w * 0.78)
        self.sun.pos = (x + w * 0.68, y + h * 0.62)
        self.sun.size = (w * 0.20, w * 0.20)
        self.moon.pos = (x + w * 0.72, y + h * 0.68)
        self.moon.size = (w * 0.12, w * 0.12)
        self._animate(0)

    def set_scene(self, scene):
        allowed = ("sunny", "cloudy", "rainy", "night", "morning", "afternoon", "evening", "sunset", "drizzle", "snow", "fog", "thunderstorm")
        self.scene = scene if scene in allowed else "cloudy"
        palettes = {
            "sunny": ((0.10, 0.35, 0.57, 1), (0.36, 0.66, 0.78, 1)),
            "morning": ((0.16, 0.30, 0.48, 1), (0.95, 0.58, 0.36, 1)),
            "afternoon": ((0.10, 0.34, 0.57, 1), (0.28, 0.58, 0.72, 1)),
            "evening": ((0.20, 0.16, 0.34, 1), (0.88, 0.39, 0.30, 1)),
            "sunset": ((0.20, 0.12, 0.30, 1), (0.95, 0.40, 0.24, 1)),
            "cloudy": ((0.10, 0.17, 0.27, 1), (0.25, 0.34, 0.43, 1)),
            "rainy": ((0.025, 0.06, 0.12, 1), (0.12, 0.20, 0.30, 1)),
            "night": ((0.008, 0.018, 0.065, 1), (0.035, 0.09, 0.20, 1)),
            "drizzle": ((0.06, 0.13, 0.23, 1), (0.19, 0.29, 0.40, 1)),
            "snow": ((0.18, 0.29, 0.42, 1), (0.43, 0.56, 0.68, 1)),
            "fog": ((0.18, 0.24, 0.32, 1), (0.38, 0.44, 0.50, 1)),
            "thunderstorm": ((0.012, 0.025, 0.065, 1), (0.10, 0.14, 0.25, 1))
        }
        top, bottom = palettes[self.scene]
        self.base_color.rgba = top
        for shade, rect, index in self.bands:
            t = index / 11
            shade.rgba = tuple(top[c] * (1 - t) + bottom[c] * t for c in range(3)) + (1,)
        self.glow_color.a = 0.22 if self.scene == "sunny" else 0.11
        self.sun_color.a = 0.95 if self.scene in ("sunny", "morning", "afternoon", "evening", "sunset") else 0
        self.moon_color.a = 0.92 if self.scene == "night" else 0
        self.star_color.a = 0.78 if self.scene == "night" else 0
        self.rain_color.a = 0.72 if self.scene in ("rainy", "drizzle", "thunderstorm") else 0
        cloud_tints = {
            "sunny": (0.78, 0.87, 0.92, 0.12),
            "cloudy": (0.62, 0.72, 0.82, 0.16),
            "rainy": (0.34, 0.45, 0.57, 0.18),
            "night": (0.28, 0.39, 0.55, 0.12)
        }
        for cloud in self.clouds:
            cloud["color"].rgba = cloud_tints[self.scene]

    def _animate(self, dt):
        self.elapsed += max(0, dt)
        x, y = self.pos
        w, h = self.size
        if w <= 0 or h <= 0:
            return
        for cloud in self.clouds:
            cloud["phase"] = (cloud["phase"] + cloud["speed"] * max(0, dt)) % 1.3
            cx = x + (cloud["phase"] - 0.15) * w
            cy = y + cloud["y"] * h
            scale = cloud["scale"] * min(w / 420, 1.0)
            positions = [(-0.035, 0.00, 0.105, 0.045),
                         (0.00, 0.015, 0.095, 0.055),
                         (0.035, 0.00, 0.105, 0.045)]
            for shape, (ox, oy, sw, sh) in zip(cloud["shapes"], positions):
                shape.pos = (cx + ox * w * scale, cy + oy * h * scale)
                shape.size = (sw * w * scale, sh * h * scale)
        if self.scene == "night":
            for sx, sy, radius, star in self.stars:
                twinkle = 0.72 + 0.28 * abs(math.sin(self.elapsed * 1.2 + sx * 18))
                star.pos = (x + sx * w, y + sy * h)
                star.size = (radius * twinkle, radius * twinkle)
        if self.scene in ("rainy", "drizzle", "thunderstorm"):
            for rx, ry, speed, line in self.drops:
                yy = (ry + self.elapsed * speed * 0.55) % 1.15 - 0.08
                px, py = x + rx * w, y + yy * h
                line.points = [px, py, px - w * 0.009, py - h * 0.027]


class SkyAndroid(App):
    def build(self):
        self.title = "SKY Weather"
        self.city = "Delhi"
        self.country = "India"
        self.lat = 28.6139
        self.lon = 77.2090
        self.loading = False

        root = FloatLayout()
        self.backdrop = SkyBackdrop()
        root.add_widget(self.backdrop)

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
        self.icon_label = text_label("CLOUD", 39, ACCENT, True, 55)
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
            size_hint_y=None, height=dp(126),
            padding=dp(10), spacing=dp(6)
        )
        self.hourly_scroll = ScrollView(
            do_scroll_x=True, do_scroll_y=False, size_hint=(1, 1),
            bar_width=dp(2), scroll_type=['bars', 'content']
        )
        self.hourly_rows = BoxLayout(
            orientation='horizontal', spacing=dp(8),
            size_hint=(None, 1), padding=[dp(2), dp(2)]
        )
        self.hourly_rows.bind(minimum_width=self.hourly_rows.setter('width'))
        self.hourly_scroll.add_widget(self.hourly_rows)
        self.hourly_card.add_widget(self.hourly_scroll)
        self.content.add_widget(self.hourly_card)

        self.content.add_widget(
            text_label("NEXT 7 DAYS", 11, MUTED, True)
        )
        self.daily_card = GlassCard(
            size_hint_y=None, height=dp(326),
            padding=dp(10), spacing=dp(3)
        )
        self.daily_rows = BoxLayout(orientation="vertical", spacing=dp(2))
        self.daily_card.add_widget(self.daily_rows)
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
        scene = self.scene_for_weather(code, datetime.now().hour)
        self.backdrop.set_scene(scene)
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
        times = hourly.get("time", [])
        temps = hourly.get("temperature_2m", [])
        rain = hourly.get("precipitation_probability", [])
        hourly_codes = hourly.get("weather_code", [])
        hourly_day = hourly.get("is_day", [])
        self.hourly_rows.clear_widgets()
        self.hourly_forecast = []
        now_text = datetime.now().strftime("%Y-%m-%dT%H:00")
        start = next((i for i, value in enumerate(times) if value >= now_text), 0)
        for index in range(start, min(start + 12, len(times))):
            temp = temps[index] if index < len(temps) else 0
            chance = rain[index] if index < len(rain) else 0
            hcode = hourly_codes[index] if index < len(hourly_codes) else code
            is_day = hourly_day[index] if index < len(hourly_day) else current["is_day"]
            hour_text = times[index][11:16]
            self.hourly_forecast.append({
                "time": times[index], "temp": temp, "rain": chance,
                "code": hcode, "is_day": is_day
            })
            tile = Button(
                text=f"{hour_text}\\n{round(temp)}°\\n{chance}% rain",
                size_hint=(None, 1), width=dp(88), font_size=dp(11),
                background_normal="", background_down="",
                background_color=(0.55, 0.68, 0.92, 0.20),
                color=WHITE, halign="center", valign="middle"
            )
            tile.bind(size=lambda obj, val: setattr(obj, "text_size", val))
            tile.bind(on_release=lambda btn, i=len(self.hourly_forecast)-1: self.preview_hour(i))
            self.hourly_rows.add_widget(tile)
            tile.opacity = 0
            Animation(opacity=1, d=0.28, t="out_quad").start(tile)

        daily = data.get("daily", {})
        dates = daily.get("time", [])
        highs = daily.get("temperature_2m_max", [])
        lows = daily.get("temperature_2m_min", [])
        codes = daily.get("weather_code", [])
        self.daily_rows.clear_widgets()
        self.daily_forecast = []
        for index, (date, high, low, day_code) in enumerate(zip(dates, highs, lows, codes)):
            label, symbol = weather_label(day_code)
            day = datetime.strptime(date, "%Y-%m-%d").strftime("%a, %d %b")
            self.daily_forecast.append({"date": date, "high": high, "low": low,
                                        "code": day_code, "label": label, "day": day})
            row = Button(
                text=f"{day}      {symbol}      {round(low)}° / {round(high)}°",
                size_hint_y=None, height=dp(40), font_size=dp(12),
                halign="left", background_normal="", background_down="",
                background_color=(0.35, 0.48, 0.72, 0.18), color=WHITE
            )
            row.bind(on_release=lambda btn, i=index: self.preview_day(i))
            self.daily_rows.add_widget(row)
            row.opacity = 0
            Animation(opacity=1, d=0.32, t="out_quad").start(row)

    def preview_hour(self, index):
        if index >= len(getattr(self, "hourly_forecast", [])):
            return
        item = self.hourly_forecast[index]
        hour = int(item["time"][11:13])
        scene = self.scene_for_weather(item["code"], hour)
        self.backdrop.set_scene(scene)
        self.status.text = "HOURLY FORECAST PREVIEW  •  TAP A TIME"
        self.condition_label.text = f'{weather_label(item["code"], item["is_day"] == 0)[0]}  •  {item["time"][11:16]}'
        self.temperature_label.text = f'{round(item["temp"])}°'
        self.feels_label.text = f'{item["rain"]}% chance of rain'
        self.icon_label.text = weather_label(item["code"], item["is_day"] == 0)[1]

    def scene_for_weather(self, code, hour):
        if code in (95, 96, 99): return 'thunderstorm'
        if code in (71, 73, 75, 77, 85, 86): return 'snow'
        if code in (45, 48): return 'fog'
        if code in (51, 53, 55, 56, 57): return 'drizzle'
        if code in (61, 63, 65, 66, 67, 80, 81, 82): return 'rainy'
        if code in (2, 3): return 'cloudy'
        if hour < 6 or hour >= 20: return 'night'
        if hour < 9: return 'morning'
        if hour < 16: return 'sunny' if code in (0, 1) else 'afternoon'
        if hour < 18: return 'evening'
        return 'sunset'

    def preview_day(self, index):
        if index >= len(getattr(self, "daily_forecast", [])):
            return
        day = self.daily_forecast[index]
        scene = self.scene_for_weather(day["code"], 13)
        self.backdrop.set_scene(scene)
        self.status.text = "7-DAY FORECAST PREVIEW  •  SELECT A DAY"
        self.condition_label.text = f'{day["label"]}  •  {day["day"]}'
        self.temperature_label.text = f'{round(day["high"])}°'
        self.feels_label.text = f'Low {round(day["low"])}°C  •  High {round(day["high"])}°'
        self.icon_label.text = weather_label(day["code"])[1]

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
