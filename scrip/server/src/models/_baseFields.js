// server/src/models/_baseFields.js
module.exports = {
  created_by: { type: String, default: "system" },
  updated_by: { type: String, default: "system" },
  deleted_at: { type: Date, default: null },
  is_active: { type: Boolean, default: true },
  version: { type: Number, default: 1 }
};