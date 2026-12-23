from flask import Flask, request, jsonify, send_from_directory
from datetime import datetime, timezone
from threading import Lock
import os

app = Flask(__name__, static_folder="static")
lock = Lock()
sessions = {}

@app.get("/")
def home():
    return send_from_directory("static", "index.html")

@app.post("/api/location")
def update_location():
    d = request.get_json(silent=True) or {}
    for k in ("session", "bus", "lat", "lng"):
        if k not in d:
            return jsonify(error=f"Missing {k}"), 400
    try:
        lat, lng = float(d["lat"]), float(d["lng"])
        if not (-90 <= lat <= 90 and -180 <= lng <= 180): raise ValueError()
    except (TypeError, ValueError):
        return jsonify(error="Invalid GPS coordinates"), 400
    session = str(d["session"]).strip().upper()[:32]
    bus = str(d["bus"]).strip()[:40]
    route = str(d.get("route", "")).strip()[:120]
    with lock:
        sessions.setdefault(session, {})[bus] = {
            "bus": bus, "route": route, "lat": lat, "lng": lng,
            "updated": datetime.now(timezone.utc).isoformat()
        }
    return jsonify(ok=True)

@app.get("/api/buses")
def buses():
    session = request.args.get("session", "").strip().upper()[:32]
    with lock:
        data = list(sessions.get(session, {}).values())
    return jsonify(buses=data)

@app.get("/health")
def health():
    return jsonify(status="ok")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")))
