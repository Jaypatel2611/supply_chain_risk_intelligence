// server/src/models/User.js
const mongoose = require("mongoose");
const baseFields = require("./_baseFields");

const userSchema = new mongoose.Schema(
  {
    email: { type: String, required: true, unique: true, lowercase: true, trim: true },
    password_hash: { type: String, required: true },
    role: { type: String, enum: ["admin", "manager", "viewer"], default: "viewer" },
    ...baseFields
  },
  { timestamps: { createdAt: "created_at", updatedAt: "updated_at" } }
);

module.exports = mongoose.model("User", userSchema);