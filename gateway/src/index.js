const express = require("express");
const pinoHttp = require("pino-http");
const crypto = require("crypto");

const authRoutes = require("./routes/auth");
const weatherRoutes = require("./routes/weather");
const subscriptionRoutes = require("./routes/subscription");

const app = express();

// Structured logging + request id
app.use(
  pinoHttp({
    genReqId: (req) =>
      req.headers["x-request-id"] || crypto.randomUUID(),
    customProps: (req) => ({ request_id: req.id }),
  })
);

app.use(express.json());

// CORS sederhana untuk frontend
app.use((req, res, next) => {
  res.header("Access-Control-Allow-Origin", "*");
  res.header("Access-Control-Allow-Headers", "Content-Type, Authorization");
  res.header("Access-Control-Allow-Methods", "GET,POST,PUT,PATCH,DELETE,OPTIONS");
  if (req.method === "OPTIONS") return res.sendStatus(204);
  next();
});

// Health check gateway
app.get("/health", (req, res) =>
  res.json({ status: "ok", service: "api-gateway" })
);

// Routes
app.use("/api/auth", authRoutes);
app.use("/api/weather", weatherRoutes);
app.use("/api", subscriptionRoutes); // /api/favorites, /api/subscriptions, /api/notifications

// Error handler
app.use((err, req, res, next) => {
  req.log.error(err);
  res.status(500).json({ error: "gateway_error", detail: err.message });
});

const PORT = process.env.PORT || 8080;
app.listen(PORT, () => console.log(`API Gateway running on :${PORT}`));