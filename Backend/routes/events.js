const express = require('express');
const router = express.Router();
const authMiddleware = require('../middleware/authMiddleware');
const { getAllEvents, getEventById, registerEvent, createEvent } = require('../controllers/eventController');

router.get('/', getAllEvents);
router.get('/:id', getEventById);
router.post('/:id/register', authMiddleware, registerEvent);
router.post('/', authMiddleware, createEvent);

module.exports = router;