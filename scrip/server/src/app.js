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
const cron = require('node-cron');
const { runRiskPipeline } = require('./services/pipelineService');

// Run the pipeline every 4 hours
cron.schedule('0 */4 * * *', () => {
  runRiskPipeline();
});

module.exports = app;