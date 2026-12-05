import tkinter as tk
import random
import time

class SkyAnimation:
    def __init__(self, canvas, weather="cloudy", mode="auto"):
        self.canvas = canvas
        self.weather = weather
        self.running = True
        self.last = time.monotonic()
        self.clouds = []
        self.rain = []
        self.mode = mode
        self.count = {"low": 12, "auto": 24, "quality": 40}.get(mode, 24)
        self.draw_sky()
        self.create_sun()
        self.create_clouds()
        self.create_rain()
        self.animate()

    def draw_sky(self):
        colors = {
            "cloudy": ["#34465d", "#52677c", "#71869a", "#8999a8"],
            "rainy": ["#172638", "#26394d", "#35495e", "#43566a"],
            "sunny": ["#28618b", "#4786ae", "#75a9c5", "#a5c8d5"],
            "night": ["#050d20", "#101d35", "#1b2d47", "#293d55"]
        }
        palette = colors.get(self.weather, colors["cloudy"])
        for i in range(60):
            color = palette[min(i // 15, 3)]
            self.canvas.create_rectangle(0, i * 12, 1200, (i + 1) * 12 + 1, fill=color, outline="")

    def create_sun(self):
        if self.weather not in ("sunny", "cloudy"):
            return
        self.sun = self.canvas.create_oval(650, 55, 790, 195, fill="#f5dca5", outline="")

    def create_clouds(self):
        width = max(self.canvas.winfo_width(), 900)

        palettes = {
            "sunny": ("#71899a", "#a9bdc8", "#d5e0e3", "#edf2ef"),
            "cloudy": ("#526477", "#8293a1", "#aebbc3", "#d0d8dc"),
            "rainy": ("#293b4e", "#3b5063", "#566a7b", "#718291"),
            "night": ("#18283b", "#293b50", "#40556a", "#607184")
        }
        shadow, middle, light, highlight = palettes.get(
            self.weather, palettes["cloudy"]
        )

        for i in range(7):
            x = random.randint(-180, width)
            y = random.randint(55, 160)
            scale = random.uniform(0.8, 1.35)
            speed = random.uniform(0.10, 0.25)

            parts = []

            layers = [
                (shadow, [
                    (-75, 28, 100, 105),
                    (-30, 15, 155, 110),
                    (55, 28, 205, 105),
                    (0, 45, 180, 115)
                ]),
                (middle, [
                    (-60, 15, 45, 82),
                    (-28, -5, 75, 78),
                    (15, -22, 112, 78),
                    (65, -8, 145, 80),
                    (100, 14, 175, 83),
                    (-5, 20, 155, 88)
                ]),
                (light, [
                    (-22, 2, 52, 54),
                    (20, -15, 91, 52),
                    (66, -5, 125, 55)
                ]),
                (highlight, [
                    (5, -10, 54, 22),
                    (48, -23, 91, 13)
                ])
            ]

            for color, shapes in layers:
                for a, b, c, d in shapes:
                    item = self.canvas.create_oval(
                        x + a * scale, y + b * scale,
                        x + c * scale, y + d * scale,
                        fill=color, outline=""
                    )
                    parts.append((
                        item, a * scale, b * scale,
                        c * scale, d * scale
                    ))

            self.clouds.append([x, y, speed, parts, scale])

    def create_rain(self):
        if self.weather != "rainy":
            return
        for i in range(self.count):
            x = random.randint(0, 1000)
            y = random.randint(0, 650)
            speed = random.uniform(7, 13)
            item = self.canvas.create_line(x, y, x - 3, y + 15, fill="#b5d0e2", width=1)
            self.rain.append([item, x, y, speed])

    def animate(self):
        if not self.running:
            return
        if self.canvas.winfo_toplevel().state() == "iconic":
            self.canvas.after(500, self.animate)
            return

        width = max(self.canvas.winfo_width(), 900)
        height = max(self.canvas.winfo_height(), 600)

        for cloud in self.clouds:
            x, y, speed, parts, scale = cloud
            x += speed
            if x > width + 180:
                x = -180
                y = random.randint(55, 145)
            cloud[0] = x
            cloud[1] = y
            for item, a, b, c, d in parts:
                self.canvas.coords(item, x + a, y + b, x + c, y + d)

        for drop in self.rain:
            item, x, y, speed = drop
            y += speed
            if y > height:
                y = random.randint(-80, -10)
                x = random.randint(0, width)
            drop[1], drop[2] = x, y
            self.canvas.coords(item, x, y, x - 3, y + 15)

        self.canvas.after(33, self.animate)

    def stop(self):
        self.running = False


if __name__ == "__main__":
    root = tk.Tk()
    root.title("SKY Weather")
    root.geometry("900x600")
    canvas = tk.Canvas(root, highlightthickness=0)
    canvas.pack(fill="both", expand=True)
    canvas.create_text(30, 28, text="SKY WEATHER", fill="#ffffff", font=("Sans", 23, "bold"), anchor="nw")
    engine = SkyAnimation(canvas, weather="cloudy", mode="auto")
    def close():
        engine.stop()
        root.destroy()
    root.protocol("WM_DELETE_WINDOW", close)
    root.mainloop()
