const express = require('express');
const router = express.Router();
const healthController = require('../controllers/healthController');

// NOTE: We deliberately DO NOT use authMiddleware here.
// Cloud load balancers (AWS/GCP) do not have JWT tokens, they need public access to ping these.

router.get('/health', healthController.checkHealth);
router.get('/metrics', healthController.getMetrics);

module.exports = router;