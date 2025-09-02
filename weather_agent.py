"""
weather_agent.py
────────────────
Gemini‑powered Weather Alert & Recommendation Agent.

• run_agent(city)  → returns a complete, human‑readable report **and**
  the line “Report saved to <city>_weather_report.txt.”
• When Gemini runs, it also writes that report to disk via the save_report
  tool, so the file is actually created next to this script.
"""

import os
import re
import requests
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()  # loads .env file into environment variables


# ── CONFIG ────────────────────────────────────────────────────────────────────
# For real projects, store the key in an env‑var:
#     setx GEMINI_API_KEY "your‑key"
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

# ── TOOLS ─────────────────────────────────────────────────────────────────────
def get_city_coords(city: str) -> dict:
    """Look up latitude & longitude using Open‑Meteo’s geocoding API."""
    url = (
        "https://geocoding-api.open-meteo.com/v1/search"
        f"?name={city}&count=1&language=en&format=json"
    )
    data = requests.get(url, timeout=10).json()
    if not data.get("results"):
        return {"error": "City not found"}
    r = data["results"][0]
    return {"lat": r["latitude"], "lon": r["longitude"], "name": r["name"]}


def get_weather(city: str) -> dict:
    """Return a small dict with current conditions for `city`."""
    coords = get_city_coords(city)
    if "error" in coords:
        return coords

    lat, lon = coords["lat"], coords["lon"]
    url = (
        "https://api.open-meteo.com/v1/forecast?"
        f"latitude={lat}&longitude={lon}&current_weather=true&"
        "hourly=precipitation,temperature_2m,weathercode"
    )
    data = requests.get(url, timeout=10).json()
    if "current_weather" not in data:
        return {"error": "Weather data not found"}

    cw = data["current_weather"]
    codes = {
        0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
        45: "Fog", 48: "Rime fog", 51: "Light drizzle", 53: "Drizzle",
        55: "Dense drizzle", 56: "Freezing drizzle", 57: "Dense freezing drizzle",
        61: "Slight rain", 63: "Rain", 65: "Heavy rain", 66: "Freezing rain",
        67: "Heavy freezing rain", 71: "Slight snow", 73: "Snow", 75: "Heavy snow",
        77: "Snow grains", 80: "Slight rain showers", 81: "Rain showers",
        82: "Violent rain showers", 85: "Slight snow showers", 86: "Heavy snow showers",
        95: "Thunderstorm", 96: "Thunderstorm with hail", 99: "Severe thunderstorm with hail"
    }
    desc = codes.get(cw["weathercode"], "Unknown")

    return {
        "city": coords["name"],
        "temp": cw["temperature"],
        "wind": cw["windspeed"],
        "desc": desc,
        "time": cw["time"],
    }


def save_report(filename: str, content: str) -> str:
    """Write `content` to disk and return confirmation string."""
    with open(filename, "w", encoding="utf-8") as f:
        f.write(content)
    return f"Report saved to {filename}."


# ── GEMINI SETUP ──────────────────────────────────────────────────────────────
SYSTEM_INSTRUCTION = """
You are a real‑time Weather Alert & Recommendation Agent for India.

Workflow:
1. Use get_weather(city) to obtain current conditions.
2. Summarise the weather in plain English.
3. Warn about severe conditions (heavy rain, storms, extreme heat, etc.).
4. Offer actionable advice (e.g., carry an umbrella, stay hydrated).
5. Call save_report("<city>_weather_report.txt", summary) with your summary.
6. **After you save, append this exact sentence as the last line
   of your answer (substituting the real city name):
   Report saved to <city>_weather_report.txt.
"""

model = genai.GenerativeModel(
    model_name="gemini-1.5-flash",
    tools=[get_weather, save_report],
    system_instruction=SYSTEM_INSTRUCTION,
)


# ── PUBLIC INTERFACE ─────────────────────────────────────────────────────────
def _safe_filename(city: str) -> str:
    """Turn 'New Delhi' -> 'new_delhi' etc. for filenames."""
    return re.sub(r"[^a-z0-9]+", "_", city.lower()).strip("_")


def run_agent(city: str) -> str:
    """
    Return Gemini's weather report for `city` **including**
    the 'Report saved to …' confirmation line.
    """
    fname = f"{_safe_filename(city)}_weather_report.txt"
    chat = model.start_chat(enable_automatic_function_calling=True)
    prompt = (
        f"Give me the current weather and recommendations for {city}. "
        f"Save the report as {fname}."
    )
    return chat.send_message(prompt).text


# ── OPTIONAL CLI ENTRYPOINT ───────────────────────────────────────────────────
if __name__ == "__main__":
    city_input = input("Enter city: ").strip()
    print(run_agent(city_input))
