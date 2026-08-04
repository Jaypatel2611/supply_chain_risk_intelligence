const express = require('express');
const cors = require('cors');
const authMiddleware = require('./middleware/authMiddleware');

const app = express();

app.use(cors());
app.use(express.json());

// Public Health Check

// DevOps Routes (Unprotected)
app.use('/', require('./routes/health'));

// API Routes (Protected)
app.use('/api/v1/auth', require('./routes/auth'));


// Event Routes (NEW)
app.use('/api/v1/events', require('./routes/events'));

// Alert Routes
app.use('/api/v1/alerts', require('./routes/alerts'));

// Risk Score Routes (NEW)
app.use('/api/v1/risk-scores', require('./routes/riskScores'));

// ... existing route mounts ...
app.use('/api/v1/suppliers', require('./routes/suppliers'));

const authRoutes = require('./routes/auth.routes');
app.use('/api/v1/auth', authRoutes); // This mounts all your login/register endpoints under /api/auth

// 1. Import your new analytics and search routes (adjust the path if you saved it elsewhere)
const analyticsSearchRoutes = require('./routes/analyticsSearch.routes');

// 2. Mount them onto your app (this will make them accessible at /api/search and /api/dashboard/analytics)
app.use('/api/v1', analyticsSearchRoutes);

const metadataRoutes = require('./routes/metadata.routes');
app.use('/api/v1', metadataRoutes);

const exportRoutes = require('./routes/export.routes');
app.use('/api/v1', exportRoutes);


// Example Protected Route to test authMiddleware
app.get('/api/v1/protected-test', authMiddleware, (req, res) => {
  res.json({
    success: true,
    data: {
      message: 'You have accessed a protected route!',
      user: req.user
    },
    timestamp: new Date().toISOString()
  });
});
// const cron = require('node-cron');
// const { runRiskPipeline } = require('./services/pipelineService');

// Run the pipeline every 4 hours
// cron.schedule('0 */4 * * *', () => {
//   runRiskPipeline();
// });

module.exports = app;