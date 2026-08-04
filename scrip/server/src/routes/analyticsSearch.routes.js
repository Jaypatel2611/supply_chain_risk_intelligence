const express = require('express');
const router = express.Router();
const { searchEvents, getAnalytics } = require('../controllers/analyticsSearchController');

router.get('/search', searchEvents);
router.get('/dashboard/analytics', getAnalytics);

module.exports = router;