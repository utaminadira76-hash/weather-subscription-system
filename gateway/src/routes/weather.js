const express = require("express");
const axios = require("axios");
const CircuitBreaker = require("opossum");
const { authRequired } = require("../middleware/auth");

const router = express.Router();
const WEATHER_URL = process.env.WEATHER_SERVICE_URL || "http://localhost:5001";

// Circuit breaker untuk panggilan ke Weather Service
const weatherBreaker = new CircuitBreaker(
  (path, params) =>
    axios.get(`${WEATHER_URL}${path}`, { params, timeout: 5000 }),
  { timeout: 6000, errorThresholdPercentage: 50, resetTimeout: 15000 }
);

weatherBreaker.on("open", () => console.warn("[CB] weather breaker OPEN"));
weatherBreaker.on("halfOpen", () => console.warn("[CB] weather breaker HALF-OPEN"));
weatherBreaker.on("close", () => console.log("[CB] weather breaker CLOSED"));

weatherBreaker.fallback(() => ({
  status: 503,
  data: { error: "weather_service_unavailable", stale: true },
}));

// Public: current weather
router.get("/current", async (req, res) => {
  try {
    const result = await weatherBreaker.fire("/weather/current", req.query);
    res.status(result.status || 200).json(result.data);
  } catch (err) {
    res.status(503).json({ error: "weather_unavailable", detail: err.message });
  }
});

// Public: search location
router.get("/search", async (req, res) => {
  try {
    const result = await weatherBreaker.fire("/weather/search", req.query);
    res.status(result.status || 200).json(result.data);
  } catch (err) {
    res.status(503).json({ error: "search_unavailable", detail: err.message });
  }
});

// Protected: manual refresh
router.post("/refresh", authRequired, async (req, res) => {
  try {
    const result = await axios.post(`${WEATHER_URL}/weather/refresh`, req.body, {
      timeout: 8000,
      headers: { "x-request-id": req.id },
    });
    res.json(result.data);
  } catch (err) {
    res.status(503).json({ error: "refresh_failed", detail: err.message });
  }
});

module.exports = router;