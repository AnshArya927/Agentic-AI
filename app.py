from flask import Flask, render_template, request
from weather_agent import run_agent
import re

app = Flask(__name__)

def parse_report(raw: str) -> dict:
    """
    Extract city, condition, temp, wind, warning, rec, saved from the AI text.
    If anything can't be parsed, return {'raw': raw}.
    """
    lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]
    if not lines:
        return {"raw": raw}

    headline = lines[0]

    # More forgiving regex:
    pattern = re.compile(
        r"The weather in (?P<city>.+?) is currently experiencing "
        r"(?P<condition>.+?) with a temperature of (?P<temp>[\d.]+).*?"
        r"(?:winds? (?:at|of|speed of) (?P<wind>[\d.]+) m/s)?",
        flags=re.I,
    )
    m = pattern.search(headline)
    if not m:
        return {"raw": raw}

    data = m.groupdict()

    # Grab the other sections
    for ln in lines[1:]:
        l = ln.lower()
        if l.startswith("warning:"):
            data["warning"] = ln
        elif l.startswith("recommendation:"):
            data["rec"] = ln
        elif "report saved to" in l:
            data["saved"] = ln

    data["raw"] = raw  # always keep a copy
    return data


@app.route("/", methods=["GET", "POST"])
def index():
    context = {}
    if request.method == "POST":
        city_input = request.form.get("city", "").strip()
        if city_input:
            raw = run_agent(city_input)
            context = parse_report(raw)
    return render_template("index.html", **context)

if __name__ == "__main__":
    app.run(debug=True)
