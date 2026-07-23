// server/src/models/Event.js
const mongoose = require("mongoose");
const baseFields = require("./_baseFields");

const eventSchema = new mongoose.Schema(
  {
    title: { type: String, required: true },
    description: { type: String },
    risk_type: {
      type: String,
      enum: [
        "port_congestion",
        "natural_disaster",
        "geopolitical",
        "labor_strike",
        "transport_delay",
        "other"
      ],
      default: "other"
    },
    severity: { type: Number, min: 0, max: 5, default: 0 },
    source_url: { type: String },
    ...baseFields
  },
  { timestamps: { createdAt: "created_at", updatedAt: "updated_at" } }
);

module.exports = mongoose.model("Event", eventSchema);