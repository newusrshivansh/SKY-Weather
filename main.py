import tkinter as tk
from tkinter import messagebox, ttk
from animation import SkyAnimation
from weather import get_weather
from geocoding import search_cities, get_countries

root = tk.Tk()
root.title("SKY Weather")
root.geometry("1100x850")
root.minsize(760, 650)
root.configure(bg="#080d1c")
root.withdraw()

splash = tk.Toplevel(root)
splash.overrideredirect(True)
sw = root.winfo_screenwidth()
sh = root.winfo_screenheight()
splash.geometry("760x480+{}+{}".format((sw-760)//2, (sh-480)//2))
splash.configure(bg="#090e1c")

splash_canvas = tk.Canvas(
    splash, bg="#090e1c",
    highlightthickness=0
)
splash_canvas.pack(fill="both", expand=True)

splash_canvas.create_text(
    380, 175, text="SKY",
    fill="#a5b4fc",
    font=("Sans", 58, "bold")
)
splash_canvas.create_text(
    380, 235, text="WEATHER EXPERIENCE",
    fill="#94a3b8",
    font=("Sans", 12, "bold")
)
splash_canvas.create_text(
    380, 275, text="A NEW WAY TO FEEL THE SKY",
    fill="#64748b",
    font=("Sans", 9)
)

splash_canvas.create_rectangle(
    170, 340, 590, 344,
    fill="#1d2940", outline=""
)
progress = splash_canvas.create_rectangle(
    170, 340, 170, 344,
    fill="#a5b4fc", outline=""
)
loading_text = splash_canvas.create_text(
    380, 375, text="INITIALIZING ATMOSPHERE...",
    fill="#8195b8", font=("Sans", 9)
)

progress_value = 0

def animate_intro():
    global progress_value
    if not splash.winfo_exists():
        return
    progress_value = min(progress_value + 5, 420)
    splash_canvas.coords(progress, 170, 340, 170 + progress_value, 344)
    if progress_value < 420:
        splash.after(35, animate_intro)

def close_intro():
    if splash.winfo_exists():
        splash.destroy()
    root.deiconify()
    root.lift()

splash.after(35, animate_intro)
splash.after(3000, close_intro)


engine = None
refresh_job = None
current_city = "Delhi"
current_lat = 28.6139
current_lon = 77.2090
current_country_code = "IN"
country_map = {}

header = tk.Frame(root, bg="#080d1c")
header.pack(fill="x", padx=32, pady=(18, 10))

tk.Label(header, text="SKY", font=("Sans", 36, "bold"),
         fg="#a5b4fc", bg="#080d1c").pack(anchor="w")
tk.Label(header, text="WORLDWIDE WEATHER EXPERIENCE",
         font=("Sans", 10, "bold"), fg="#64748b",
         bg="#080d1c").pack(anchor="w")

search_bar = tk.Frame(root, bg="#080d1c")
search_bar.pack(fill="x", padx=25, pady=(0, 12), anchor="w")

country_var = tk.StringVar(value="Loading countries...")
country_box = ttk.Combobox(
    search_bar, textvariable=country_var,
    state="readonly", width=24, font=("Sans", 11)
)
country_box.pack(side="left", padx=(0, 12), ipady=9)


root.option_add("*TCombobox*Listbox.background", "#151d35")
root.option_add("*TCombobox*Listbox.foreground", "#a5b4fc")
root.option_add("*TCombobox*Listbox.selectBackground", "#5369a5")
root.option_add("*TCombobox*Listbox.selectForeground", "white")
style = ttk.Style()
style.theme_use("clam")
style.configure("TCombobox", fieldbackground="#151d35", background="#202d49", foreground="#a5b4fc", arrowcolor="#a5b4fc", bordercolor="#202d49", lightcolor="#202d49", darkcolor="#202d49", padding=9)
style.map("TCombobox", fieldbackground=[("readonly", "#151d35")], foreground=[("readonly", "#a5b4fc")], background=[("readonly", "#202d49")])

search_shell = tk.Frame(search_bar, bg="#202d49", width=46, height=46)
search_shell.pack(side="left")
search_shell.pack_propagate(False)

expanded = False
placeholder = "Search city..."

search_entry = tk.Entry(
    search_shell, font=("Sans", 12), bg="#202d49",
    fg="#94a3b8", insertbackground="white",
    relief="flat", bd=0
)
search_entry.insert(0, placeholder)

def animate_search(target):
    current = search_shell.winfo_width()
    if abs(current - target) <= 28:
        search_shell.config(width=target)
        return
    step = 28 if target > current else -28
    search_shell.config(width=current + step)
    root.after(10, lambda: animate_search(target))

def clear_placeholder(event=None):
    if search_entry.get() == placeholder:
        search_entry.delete(0, "end")
        search_entry.config(fg="white")

def restore_placeholder(event=None):
    if not search_entry.get().strip():
        search_entry.insert(0, placeholder)
        search_entry.config(fg="#94a3b8")

def toggle_search():
    global expanded
    if not expanded:
        expanded = True
        search_entry.place(x=12, y=4, width=270, height=38)
        animate_search(340)
        root.after(100, lambda: (search_entry.focus_set(), clear_placeholder()))
    else:
        query = search_entry.get().strip()
        if query and query != placeholder:
            find_city()
        else:
            expanded = False
            search_entry.place_forget()
            animate_search(46)

search_button = tk.Button(
    search_shell, text="⌕", command=toggle_search,
    font=("Sans", 23), bg="#5369a5", fg="white",
    relief="flat", bd=0, cursor="hand2"
)
search_button.place(relx=1.0, x=-46, y=0, width=46, height=46)

search_entry.bind("<FocusIn>", clear_placeholder)
search_entry.bind("<FocusOut>", restore_placeholder)
search_entry.bind("<Return>", lambda event: find_city())

hero = tk.Frame(root, bg="#172638")
hero.pack(fill="both", expand=True, padx=25)

canvas = tk.Canvas(hero, height=340, highlightthickness=0,
                   bg="#101d35")
canvas.pack(fill="both", expand=True)

details = tk.Frame(root, bg="#151d35", padx=30, pady=18)
details.pack(fill="x", padx=25, pady=(12, 8))

city_label = tk.Label(details, text="DELHI  |  LIVE WEATHER",
                      font=("Sans", 11, "bold"),
                      fg="#a5b4fc", bg="#151d35")
city_label.pack(anchor="w")

temp_label = tk.Label(details, text="--°C",
                      font=("Sans", 54, "bold"),
                      fg="white", bg="#151d35")
temp_label.pack(anchor="w")

condition_label = tk.Label(details, text="Connecting...",
                           font=("Sans", 16),
                           fg="#cbd5e1", bg="#151d35")
condition_label.pack(anchor="w")
mood_label = tk.Label(
    details,
    text="Preparing atmosphere...",
    font=("Sans", 11),
    fg="#a5b4fc",
    bg="#151d35"
)
mood_label.pack(anchor="w", pady=(8, 2))


stats = tk.Frame(root, bg="#080d1c")
stats.pack(fill="x", padx=25, pady=8)

def make_stat(title):
    box = tk.Frame(stats, bg="#151d35", padx=12, pady=10)
    box.pack(side="left", fill="both", expand=True, padx=4)
    tk.Label(box, text=title, font=("Sans", 9),
             fg="#94a3b8", bg="#151d35").pack(anchor="w")
    value = tk.Label(box, text="--", font=("Sans", 19, "bold"),
                     fg="white", bg="#151d35")
    value.pack(anchor="w", pady=(5, 0))
    return value

feels_value = make_stat("FEELS LIKE")
humidity_value = make_stat("HUMIDITY")
wind_value = make_stat("WIND")

status = tk.Label(root, text="Starting SKY...",
                  font=("Sans", 9), fg="#64748b", bg="#080d1c")
status.pack(pady=(0, 10))

def describe(code):
    conditions = {0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast", 45: "Fog", 48: "Rime fog", 51: "Light drizzle", 53: "Drizzle", 55: "Heavy drizzle", 61: "Light rain", 63: "Moderate rain", 65: "Heavy rain", 71: "Light snow", 73: "Snow", 75: "Heavy snow", 80: "Rain showers", 81: "Rain showers", 82: "Heavy showers", 95: "Thunderstorm", 96: "Thunderstorm", 99: "Heavy thunderstorm"}
    return conditions.get(code, "Current conditions")

def update_country(event=None):
    global current_country_code
    current_country_code = country_map.get(country_var.get(), "IN")

def load_countries():
    global country_map
    try:
        countries = get_countries()
        country_map = {item["name"]: item["code"] for item in countries}
        names = list(country_map.keys())
        country_box["values"] = names

        selected = "India" if "India" in country_map else names[0]
        country_var.set(selected)
        update_country()
        status.config(text="Worldwide country database loaded")
    except Exception as error:
        country_box["values"] = ["India"]
        country_var.set("India")
        country_map = {"India": "IN"}
        update_country()
        status.config(text="Country list unavailable: " + str(error))

def find_city():
    global current_city, current_lat, current_lon

    query = search_entry.get().strip()
    if not query or query == placeholder:
        return

    try:
        results = search_cities(query, current_country_code)
    except Exception as error:
        messagebox.showerror("Search Error", str(error))
        return

    if not results:
        messagebox.showinfo("SKY Search", "No cities found.")
        return

    popup = tk.Toplevel(root)
    popup.title("Choose a city")
    popup.geometry("380x320")
    popup.configure(bg="#151d35")

    tk.Label(popup, text="SELECT YOUR CITY",
             bg="#151d35", fg="#a5b4fc",
             font=("Sans", 12, "bold")).pack(pady=12)

    listing = tk.Listbox(
        popup, bg="#202d49", fg="white",
        selectbackground="#5369a5",
        font=("Sans", 11), relief="flat",
        bd=0, height=12
    )
    listing.pack(fill="both", expand=True, padx=15, pady=10)

    for city in results:
        parts = [city.get("name", "Unknown")]
        if city.get("admin1"):
            parts.append(city["admin1"])
        if city.get("country"):
            parts.append(city["country"])
        listing.insert("end", "  |  ".join(parts))

    def choose(event=None):
        global current_city, current_lat, current_lon
        selection = listing.curselection()
        if not selection:
            return
        city = results[selection[0]]
        current_city = city.get("name", "Unknown")
        current_lat = city["latitude"]
        current_lon = city["longitude"]
        popup.destroy()
        search_entry.delete(0, "end")
        search_entry.insert(0, placeholder)
        search_entry.config(fg="#94a3b8")
        load_weather()

    listing.bind("<Double-Button-1>", choose)
    listing.bind("<Return>", choose)
    listing.selection_set(0)
    listing.focus_set()

def apply_weather_theme(scene):
    themes = {
        "sunny": ("#211a0d", "#292113", "#b89445"),
        "cloudy": ("#111c2b", "#192638", "#788da3"),
        "rainy": ("#080f1c", "#111d2e", "#426783"),
        "night": ("#080817", "#111126", "#7770ad")
    }

    background, glass, accent = themes.get(scene, themes["cloudy"])

    glow_colors = {
        "sunny": "#49391b",
        "cloudy": "#26364a",
        "rainy": "#142b43",
        "night": "#211b3d"
    }
    glow = glow_colors.get(scene, glow_colors["cloudy"])

    root.configure(bg=background)
    for widget in (header, search_bar, stats):
        widget.configure(bg=background)

    hero.configure(bg=background)
    canvas.configure(bg=glow)
    details.configure(bg=glass)

    for widget in details.winfo_children():
        widget.configure(bg=glass)

    for box in stats.winfo_children():
        box.configure(bg=glass)
        for child in box.winfo_children():
            child.configure(bg=glass)

    status.configure(bg=background)
    search_shell.configure(bg=glass)
    search_button.configure(bg=accent)
    search_entry.configure(bg=glass)


def load_weather():
    global engine, refresh_job

    status.config(text="Updating weather...")
    try:
        data = get_weather(current_lat, current_lon)
        apply_weather_theme(data["scene"])

        city_label.config(text=current_city.upper() + "  |  LIVE WEATHER")
        temp_label.config(text="{:.1f}°C".format(data["temperature"]))
        condition_label.config(text=describe(data["weather_code"]))
        moods = {
            "sunny": "☀ Golden skies  |  Bright and peaceful",
            "cloudy": "☁ Calm & dreamy  |  Soft moving clouds",
            "rainy": "🌧 Rainy atmosphere  |  Moody and cinematic",
            "night": "🌙 Midnight calm  |  Deep blue atmosphere"
        }
        mood_label.config(text=moods.get(data["scene"], "A beautiful day in the sky"))

        feels_value.config(text="{:.1f}°C".format(data["feels_like"]))
        humidity_value.config(text="{}%".format(data["humidity"]))
        wind_value.config(text="{} km/h".format(data["wind"]))

        if engine:
            engine.stop()

        canvas.delete("all")
        engine = SkyAnimation(canvas, weather=data["scene"], mode="auto")
        status.config(text="Live weather connected  |  " + data["time"])

    except Exception as error:
        status.config(text="Weather unavailable: " + str(error))

    if refresh_job:
        root.after_cancel(refresh_job)
    refresh_job = root.after(600000, load_weather)

def close():
    if refresh_job:
        root.after_cancel(refresh_job)
    if engine:
        engine.stop()
    root.destroy()

country_box.bind("<<ComboboxSelected>>", update_country)
root.protocol("WM_DELETE_WINDOW", close)
root.after(100, load_countries)
root.after(300, load_weather)
root.mainloop()
