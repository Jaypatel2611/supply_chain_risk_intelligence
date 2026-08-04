const Event = require('../models/Event'); // Adjust path to your Event model if needed
const RiskScore = require('../models/RiskScore'); // Adjust if needed

// 1. Search Endpoint (/api/search)
const searchEvents = async (req, res) => {
    try {
        const { q, riskType, severity } = req.query;
        let query = {};

        // General text search if 'q' is provided
        if (q) {
            query.$or = [
                { title: { $regex: q, $options: 'i' } },
                { content: { $regex: q, $options: 'i' } }
            ];
        }

        // Filter by riskType if provided
        if (riskType) {
            query.riskType = riskType;
        }

        // Filter by severity if provided
        if (severity) {
            query.severity = Number(severity);
        }

        const events = await Event.find(query).sort({ createdAt: -1 }).limit(50);

        return res.status(200).json({
            success: true,
            data: events,
            meta: { count: events.length },
            timestamp: new Date().toISOString()
        });
    } catch (error) {
        console.error('Search error:', error);
        return res.status(500).json({
            success: false,
            error: 'Server error during search'
        });
    }
};

// 2. Dashboard Analytics Endpoint (/api/dashboard/analytics)
const getAnalytics = async (req, res) => {
    try {
        // Aggregate event counts grouped by riskType
        const riskTypeBreakdown = await Event.aggregate([
            { $group: { _id: '$riskType', count: { $sum: 1 } } }
        ]);

        // Aggregate severity distribution
        const severityBreakdown = await Event.aggregate([
            { $group: { _id: '$severity', count: { $sum: 1 } } },
            { $sort: { _id: 1 } }
        ]);

        // Total events count
        const totalEvents = await Event.countDocuments();

        return res.status(200).json({
            success: true,
            data: {
                totalEvents,
                riskTypeBreakdown,
                severityBreakdown
            },
            timestamp: new Date().toISOString()
        });
    } catch (error) {
        console.error('Analytics error:', error);
        return res.status(500).json({
            success: false,
            error: 'Server error fetching analytics'
        });
    }
};

module.exports = { searchEvents, getAnalytics };