// server/src/models/Alert.js
const mongoose = require("mongoose");
const baseFields = require("./_baseFields");

const alertSchema = new mongoose.Schema(
  {
    event_id: { type: mongoose.Schema.Types.ObjectId, ref: "Event" },
    supplier_id: { type: mongoose.Schema.Types.ObjectId, ref: "Supplier" },
    status: { type: String, enum: ["open", "acknowledged", "resolved"], default: "open" },
    message: { type: String },
    ...baseFields
  },
  { timestamps: { createdAt: "created_at", updatedAt: "updated_at" } }
);

module.exports = mongoose.model("Alert", alertSchema);