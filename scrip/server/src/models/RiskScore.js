// server/src/models/RiskScore.js
const mongoose = require("mongoose");
const baseFields = require("./_baseFields");

const riskScoreSchema = new mongoose.Schema(
  {
    event_id: { type: mongoose.Schema.Types.ObjectId, ref: "Event" },
    supplier_id: { type: mongoose.Schema.Types.ObjectId, ref: "Supplier" },
    score: { type: Number, min: 0, max: 100, required: true },
    factors: { type: Map, of: String },
    ...baseFields
  },
  { timestamps: { createdAt: "created_at", updatedAt: "updated_at" } }
);

const Alert = require('./Alert'); // Ensure this path points to your Alert model

// Updated to match the ML team's 70 threshold
const RISK_THRESHOLD = 70; 

// This middleware runs automatically AFTER a RiskScore is saved to the database
riskScoreSchema.post('save', async function(doc) {
  // Check if the newly saved score crosses the threshold
  if (doc.score >= RISK_THRESHOLD) {
    try {
      // Prevent duplicate alerts for the same event
      const existingAlert = await Alert.findOne({ event_id: doc.event_id });
      
      if (!existingAlert) {
        // FIXED: Assigned the creation to 'const newAlert'
        const newAlert = await Alert.create({
          event_id: doc.event_id,
          supplier_id: doc.supplier_id,
          status: 'open', 
          severity: doc.score >= 90 ? 'critical' : 'high', 
          created_by: 'system_auto' 
        });
        
        console.log(`[System] Auto-created Alert for Event: ${doc.event_id}`);
        
        // FIXED: Moved this block INSIDE so it only emits when a new alert is made
        if (global.io) {
          global.io.emit('new_risk_alert', {
            success: true,
            data: newAlert,
            message: 'A new high-severity supply chain risk has been detected.'
          });
        }
      }
    } catch (error) {
      console.error('[System] Failed to auto-create alert:', error);
    }
  }
}); 

module.exports = mongoose.model("RiskScore", riskScoreSchema);