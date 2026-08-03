const express = require('express');
const router = express.Router();
const eventController = require('../controllers/eventController');
const authMiddleware = require('../middleware/authMiddleware');

// Protect all /events routes with the authentication middleware
router.use(authMiddleware);

router.get('/', eventController.getEvents);
router.post('/', eventController.createEvent);
router.get('/:id', eventController.getEventById);
// Add this line where your other event routes are defined
router.get('/:id/explain', eventController.getEventExplanation);

module.exports = router;