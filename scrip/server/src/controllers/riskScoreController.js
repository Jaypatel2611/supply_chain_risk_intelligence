const mongoose = require('mongoose');
const RiskScore = require('../models/RiskScore');
const { sendSuccess, sendError } = require('../utils/apiResponse');

/**
 * GET /api/v1/risk-scores
 * Supports filtering by supplier_id or event_id
 */
exports.getRiskScores = async (req, res) => {
  try {
    const page = parseInt(req.query.page) || 1;
    const limit = parseInt(req.query.limit) || 20;
    const skip = (page - 1) * limit;

    const filter = { is_active: true, deleted_at: null };
    
    // Allow filtering by specific supplier or event
    if (req.query.supplier_id) filter.supplier_id = req.query.supplier_id;
    if (req.query.event_id) filter.event_id = req.query.event_id;

    const [scores, total] = await Promise.all([
      RiskScore.find(filter)
        .sort({ created_at: -1 })
        .skip(skip)
        .limit(limit)
        .populate('event_id', 'title risk_type severity') // LINK TO EVENT: Only fetch specific fields for performance
        .populate('supplier_id', 'name category')         // LINK TO SUPPLIER
        .lean(),
      RiskScore.countDocuments(filter)
    ]);

    const meta = {
      page,
      limit,
      total,
      has_next: (skip + limit) < total
    };

    return sendSuccess(res, scores, 200, meta);
  } catch (error) {
    console.error('getRiskScores Error:', error);
    return sendError(res, 'InternalServerError', 'Failed to retrieve risk scores', 500);
  }
};

/**
 * GET /api/v1/risk-scores/:id
 */
exports.getRiskScoreById = async (req, res) => {
  try {
    const { id } = req.params;

    if (!mongoose.Types.ObjectId.isValid(id)) {
      return sendError(res, 'ValidationError', 'Invalid risk score ID format', 400);
    }

    const score = await RiskScore.findById(id)
      .populate('event_id')    // Fetch the full event document
      .populate('supplier_id') // Fetch the full supplier document
      .lean();

    if (!score || !score.is_active) {
      return sendError(res, 'NotFoundError', 'Risk score not found', 404);
    }

    return sendSuccess(res, score, 200);
  } catch (error) {
    console.error('getRiskScoreById Error:', error);
    return sendError(res, 'InternalServerError', 'Failed to retrieve risk score', 500);
  }
};