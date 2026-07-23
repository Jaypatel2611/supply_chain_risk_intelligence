// server/src/models/Supplier.js
const mongoose = require("mongoose");
const baseFields = require("./_baseFields");

const supplierSchema = new mongoose.Schema(
  {
    name: { type: String, required: true },
    risk_score: { type: Number, min: 0, max: 100, default: 0 },
    region: { type: String },
    category: { type: String },
    ...baseFields
  },
  { timestamps: { createdAt: "created_at", updatedAt: "updated_at" } }
);

module.exports = mongoose.model("Supplier", supplierSchema);