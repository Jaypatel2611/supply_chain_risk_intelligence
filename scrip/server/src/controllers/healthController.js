const mongoose = require('mongoose');

/**
 * GET /health
 * Standard heartbeat endpoint for load balancers and container orchestration
 */
exports.checkHealth = (req, res) => {
  // Mongoose readyState: 0 = disconnected, 1 = connected, 2 = connecting, 3 = disconnecting
  const dbState = mongoose.connection.readyState;
  const isHealthy = dbState === 1;

  const healthData = {
    status: isHealthy ? 'UP' : 'DOWN',
    service: 'scrip-node-api',
    database: isHealthy ? 'connected' : 'disconnected',
    timestamp: new Date().toISOString()
  };

  // If the DB is down, return a 503 Service Unavailable so cloud providers know there's an issue
  return res.status(isHealthy ? 200 : 503).json(healthData);
};

/**
 * GET /metrics
 * Exposes basic RAM, CPU, and uptime metrics mirroring the ML-service style
 */
exports.getMetrics = (req, res) => {
  const memoryUsage = process.memoryUsage();
  
  const metrics = {
    uptime_seconds: Math.floor(process.uptime()),
    memory: {
      rss_mb: Math.round(memoryUsage.rss / 1024 / 1024),       // Total memory allocated
      heap_total_mb: Math.round(memoryUsage.heapTotal / 1024 / 1024),
      heap_used_mb: Math.round(memoryUsage.heapUsed / 1024 / 1024)
    },
    node_version: process.version,
    timestamp: new Date().toISOString()
  };

  return res.status(200).json(metrics);
};