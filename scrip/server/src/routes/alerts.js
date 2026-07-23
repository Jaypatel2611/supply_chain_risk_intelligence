const express = require('express');
const router = express.Router();
const alertController = require('../controllers/alertController');
const authMiddleware = require('../middleware/authMiddleware');

router.use(authMiddleware);

router.get('/', alertController.getAlerts);
router.post('/:id/acknowledge', alertController.acknowledgeAlert);
router.post('/:id/resolve', alertController.resolveAlert);

module.exports = router;