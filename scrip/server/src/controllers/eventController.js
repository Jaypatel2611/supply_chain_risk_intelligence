const mongoose = require('mongoose');
const Event = require('../models/Event');
const { sendSuccess, sendError } = require('../utils/apiResponse');

/**
 * GET /api/v1/events
 * Supports query params: ?page=1&limit=20&risk_type=geopolitical&severity=5
 */
exports.getEvents = async (req, res) => {
  try {
    // 1. Setup pagination
    const page = parseInt(req.query.page) || 1;
    const limit = parseInt(req.query.limit) || 20;
    const skip = (page - 1) * limit;

    // 2. Build the filter object
    // Always exclude soft-deleted items by default
    const filter = { is_active: true, deleted_at: null };
    
    if (req.query.risk_type) {
      filter.risk_type = req.query.risk_type;
    }
    
    if (req.query.severity) {
      filter.severity = parseInt(req.query.severity);
    }

    // 3. Run queries in parallel for performance
    const [events, total] = await Promise.all([
      Event.find(filter)
        .sort({ created_at: -1 }) // Sort newest first
        .skip(skip)
        .limit(limit)
        .lean(), // .lean() strips Mongoose overhead for faster reads
      Event.countDocuments(filter)
    ]);

    // 4. Return standard envelope with pagination metadata
    const meta = {
      page,
      limit,
      total,
      has_next: (skip + limit) < total
    };

    return sendSuccess(res, events, 200, meta);
  } catch (error) {
    console.error('getEvents Error:', error);
    return sendError(res, 'InternalServerError', 'Failed to retrieve events', 500);
  }
};

/**
 * GET /api/v1/events/:id
 */
exports.getEventById = async (req, res) => {
  try {
    const { id } = req.params;

    // Validate the ID format before querying MongoDB to prevent casting errors
    if (!mongoose.Types.ObjectId.isValid(id)) {
      return sendError(res, 'ValidationError', 'Invalid event ID format', 400);
    }

    const event = await Event.findById(id).lean();

    if (!event || !event.is_active) {
      return sendError(res, 'NotFoundError', 'Event not found', 404);
    }

    return sendSuccess(res, event, 200);
  } catch (error) {
    console.error('getEventById Error:', error);
    return sendError(res, 'InternalServerError', 'Failed to retrieve event', 500);
  }
};

/**
 * POST /api/v1/events
 */
exports.createEvent = async (req, res) => {
  try {
    const { title, description, risk_type, severity, source_url } = req.body;

    // Basic validation
    if (!title) {
      return sendError(res, 'ValidationError', 'Event title is required', 422);
    }

    // Create the event, assigning the logged-in user as the creator
    const newEvent = await Event.create({
      title,
      description,
      risk_type,
      severity,
      source_url,
      created_by: req.userId, // Pulled from authMiddleware
      updated_by: req.userId
    });

    return sendSuccess(res, newEvent, 201);
  } catch (error) {
    console.error('createEvent Error:', error);
    return sendError(res, 'InternalServerError', 'Failed to create event', 500);
  }
};

// GET /api/v1/events/:id/explain
exports.getEventExplanation = async (req, res) => {
  try {
    const event = await Event.findById(req.params.id);
    if (!event) {
      return res.status(404).json({ success: false, error: 'Event not found' });
    }

    // Extract the specific explanation fields (assuming the ML pipeline saves these to the DB)
    const explanation = {
      confidence: event.confidence || null, 
      matched_keywords: event.matched_keywords || [],
      matched_entities: event.matched_entities || [],
      source_system: event.source_system || 'unknown' // e.g., 'DistilBERT' or 'rule-based'
    };

    res.status(200).json({ success: true, data: explanation });
  } catch (error) {
    res.status(400).json({ success: false, error: 'Invalid ID format' });
  }
};