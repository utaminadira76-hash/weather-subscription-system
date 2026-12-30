const express = require("express");
const axios = require("axios");
const { authRequired } = require("../middleware/auth");

const router = express.Router();
const SUBSCRIPTION_URL =
  process.env.SUBSCRIPTION_SERVICE_URL || "http://localhost:8000";

async function proxy(req, res, method, path) {
  try {
    const result = await axios({
      method,
      url: `${SUBSCRIPTION_URL}/api${path}`,
      data: req.body,
      params: req.query,
      timeout: 5000,
      headers: {
        Authorization: req.headers.authorization,
        "x-request-id": req.id,
        "X-User-Id": String(req.user.sub),
      },
    });
    res.status(result.status).json(result.data);
  } catch (err) {
    const status = err.response?.status || 503;
    res.status(status).json(
      err.response?.data || { error: "subscription_service_unavailable" }
    );
  }
}

router.use(authRequired);

router.get("/favorites", (req, res) => proxy(req, res, "get", "/favorites"));
router.post("/favorites", (req, res) => proxy(req, res, "post", "/favorites"));
router.delete("/favorites/:id", (req, res) =>
  proxy(req, res, "delete", `/favorites/${req.params.id}`)
);

router.get("/subscriptions", (req, res) => proxy(req, res, "get", "/subscriptions"));
router.post("/subscriptions", (req, res) => proxy(req, res, "post", "/subscriptions"));
router.delete("/subscriptions/:id", (req, res) =>
  proxy(req, res, "delete", `/subscriptions/${req.params.id}`)
);

router.get("/notifications", (req, res) =>
  proxy(req, res, "get", "/notifications")
);
router.patch("/notifications/:id/read", (req, res) =>
  proxy(req, res, "patch", `/notifications/${req.params.id}/read`)
);

module.exports = router;