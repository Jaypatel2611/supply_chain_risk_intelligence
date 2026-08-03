const mongoose = require('mongoose');
const Alert = require('../models/Alert');
const { sendSuccess, sendError } = require('../utils/apiResponse');

/**
 * GET /api/v1/alerts
 * Filters: ?status=open&severity=high&page=1&limit=20
 */
exports.getAlerts = async (req, res) => {
  try {
    const page = parseInt(req.query.page) || 1;
    const limit = parseInt(req.query.limit) || 20;
    const skip = (page - 1) * limit;

    const filter = { is_active: true, deleted_at: null };
    
    if (req.query.status) filter.status = req.query.status;
    if (req.query.severity) filter.severity = req.query.severity;
    if (req.query.event_id) filter.event_id = req.query.event_id;

    const [alerts, total] = await Promise.all([
      Alert.find(filter)
        .sort({ created_at: -1 })
        .skip(skip)
        .limit(limit)
        .lean(),
      Alert.countDocuments(filter)
    ]);

    const meta = {
      page,
      limit,
      total,
      has_next: (skip + limit) < total
    };

    return sendSuccess(res, alerts, 200, meta);
  } catch (error) {
    console.error('getAlerts Error:', error);
    return sendError(res, 'InternalServerError', 'Failed to retrieve alerts', 500);
  }
};

/**
 * POST /api/v1/alerts/:id/acknowledge
 */
exports.acknowledgeAlert = async (req, res) => {
  try {
    const { id } = req.params;

    if (!mongoose.Types.ObjectId.isValid(id)) {
      return sendError(res, 'ValidationError', 'Invalid alert ID format', 400);
    }

    // We use findById (instead of findOneAndUpdate) so we can trigger Mongoose middleware/validation
    const alert = await Alert.findById(id);

    if (!alert || !alert.is_active) {
      return sendError(res, 'NotFoundError', 'Alert not found', 404);
    }

    if (alert.status === 'resolved') {
      return sendError(res, 'ConflictError', 'Cannot acknowledge an already resolved alert', 409);
    }

    if (alert.status === 'acknowledged') {
      return sendSuccess(res, alert, 200); // Idempotent: return success if already acknowledged
    }

    alert.status = 'acknowledged';
    alert.updated_by = req.userId; // Audit tracking
    
    await alert.save();

    return sendSuccess(res, alert, 200);
  } catch (error) {
    console.error('acknowledgeAlert Error:', error);
    return sendError(res, 'InternalServerError', 'Failed to acknowledge alert', 500);
  }
};

/**
 * POST /api/v1/alerts/:id/resolve
 * Body: { "message": "Supplier confirmed safe" }
 */
exports.resolveAlert = async (req, res) => {
  try {
    const { id } = req.params;
    const { message } = req.body; // Map to the message/resolution note

    if (!mongoose.Types.ObjectId.isValid(id)) {
      return sendError(res, 'ValidationError', 'Invalid alert ID format', 400);
    }

    const alert = await Alert.findById(id);

    if (!alert || !alert.is_active) {
      return sendError(res, 'NotFoundError', 'Alert not found', 404);
    }

    if (alert.status === 'resolved') {
      return sendSuccess(res, alert, 200); // Idempotent
    }

    alert.status = 'resolved';
    if (message) {
      // Append resolution note to existing message or handle appropriately
      alert.message = `[RESOLVED]: ${message}`;
    }
    alert.updated_by = req.userId;
    
    await alert.save();

    return sendSuccess(res, alert, 200);
  } catch (error) {
    console.error('resolveAlert Error:', error);
    return sendError(res, 'InternalServerError', 'Failed to resolve alert', 500);
  }
};