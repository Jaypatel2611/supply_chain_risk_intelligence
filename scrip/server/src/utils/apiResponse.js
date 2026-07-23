const crypto = require('crypto');

exports.sendSuccess = (res, data, statusCode = 200, meta = null) => {
  const response = {
    success: true,
    data,
    request_id: crypto.randomUUID(),
    timestamp: new Date().toISOString()
  };
  if (meta) response.meta = meta;
  return res.status(statusCode).json(response);
};

exports.sendError = (res, type, message, statusCode = 400, details = null) => {
  const response = {
    success: false,
    error: {
      type,
      code: type.toUpperCase().replace(/\s+/g, '_'),
      message,
    },
    request_id: crypto.randomUUID(),
    timestamp: new Date().toISOString()
  };
  if (details) response.error.details = details;
  return res.status(statusCode).json(response);
};