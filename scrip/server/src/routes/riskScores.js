const express = require('express');
const router = express.Router();
const riskScoreController = require('../controllers/riskScoreController');
const authMiddleware = require('../middleware/authMiddleware');

router.use(authMiddleware);

router.get('/', riskScoreController.getRiskScores);
router.get('/:id', riskScoreController.getRiskScoreById);

module.exports = router;