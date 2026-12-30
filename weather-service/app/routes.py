from flask import Blueprint, request, jsonify
from datetime import datetime, timezone, timedelta
from app.services.open_meteo import fetch_weather, geocode_location
from app.events.publisher import publish_weather_updated
from pymongo import MongoClient
import os, logging

logger = logging.getLogger(__name__)

bp = Blueprint("weather", __name__)
mongo = MongoClient(os.getenv("MONGO_URI", "mongodb://localhost:27017/"))
db = mongo.weather_db
cache = db.weather_cache

CACHE_TTL_MINUTES = 10

def _is_stale(updated_at_str):
    if not updated_at_str:
        return True
    try:
        updated = datetime.fromisoformat(updated_at_str.replace("Z", "+00:00"))
        return datetime.now(timezone.utc) - updated > timedelta(minutes=CACHE_TTL_MINUTES)
    except Exception:
        return True

def _format_response(doc, stale=False):
    return {
        "location": doc.get("location"),
        "current": doc.get("current"),
        "forecast": doc.get("forecast"),
        "updated_at": doc.get("updated_at"),
        "stale": stale,
    }

def _save_cache(location, geo, data):
    now = datetime.now(timezone.utc).isoformat()
    doc = {
        "_id": location.lower(),
        "location": {
            "name": geo.get("name"),
            "country": geo.get("country"),
            "lat": geo.get("latitude"),
            "lon": geo.get("longitude"),
        },
        "current": data.get("current", {}),
        "forecast": data.get("daily", {}),
        "updated_at": now,
        "source": "open-meteo",
    }
    cache.replace_one({"_id": doc["_id"]}, doc, upsert=True)
    return doc

@bp.route("/weather/current")
def current_weather():
    location = request.args.get("location", os.getenv("DEFAULT_LOCATION", "Jakarta"))
    doc = cache.find_one({"_id": location.lower()})

    if doc and not _is_stale(doc.get("updated_at")):
        return jsonify(_format_response(doc, stale=False))

    try:
        geo = geocode_location(location)
        if not geo:
            return jsonify({"error": "location_not_found"}), 404
        data = fetch_weather(geo[0]["latitude"], geo[0]["longitude"])
        doc = _save_cache(location, geo[0], data)
        publish_weather_updated(location, geo[0], data)
        return jsonify(_format_response(doc, stale=False))
    except Exception as e:
        logger.error("weather fetch failed: %s", e)
        if doc:
            return jsonify(_format_response(doc, stale=True))
        return jsonify({"error": "weather_unavailable", "detail": str(e)}), 503

@bp.route("/weather/refresh", methods=["POST"])
def refresh_weather():
    body = request.get_json() or {}
    location = body.get("location", "Jakarta")
    try:
        geo = geocode_location(location)
        if not geo:
            return jsonify({"error": "location_not_found"}), 404
        data = fetch_weather(geo[0]["latitude"], geo[0]["longitude"])
        doc = _save_cache(location, geo[0], data)
        publish_weather_updated(location, geo[0], data)
        return jsonify(_format_response(doc, stale=False))
    except Exception as e:
        logger.error("refresh failed: %s", e)
        doc = cache.find_one({"_id": location.lower()})
        if doc:
            return jsonify(_format_response(doc, stale=True))
        return jsonify({"error": "weather_unavailable", "detail": str(e)}), 503

@bp.route("/weather/search")
def search_location():
    q = request.args.get("q", "")
    if not q:
        return jsonify({"results": []})
    try:
        results = geocode_location(q)
        return jsonify({"results": results})
    except Exception as e:
        return jsonify({"error": "search_failed", "detail": str(e)}), 503

@bp.route("/health")
def health():
    return jsonify({"status": "ok", "service": "weather-service"})