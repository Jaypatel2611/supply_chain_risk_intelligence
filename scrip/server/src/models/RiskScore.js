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

module.exports = mongoose.model("RiskScore", riskScoreSchema);