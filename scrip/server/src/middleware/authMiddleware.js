const jwt = require('jsonwebtoken');
const { sendError } = require('../utils/apiResponse');

module.exports = function authMiddleware(req, res, next) {
  try {
    // 1. Read Authorization header
    const authHeader = req.headers.authorization;

    if (!authHeader || !authHeader.startsWith('Bearer ')) {
      return sendError(
        res,
        'UnauthorizedError',
        'Access denied. No bearer token provided in Authorization header.',
        401
      );
    }

    // 2. Extract token string
    const token = authHeader.split(' ')[1];

    // 3. Validate Access Token with ACCESS secret
    const decoded = jwt.verify(token, process.env.JWT_ACCESS_SECRET);

    // 4. Attach user context to request
    req.userId = decoded.userId;
    req.user = {
      id: decoded.userId,
      role: decoded.role
    };

    // 5. Continue request execution
    return next();
  } catch (error) {
    if (error.name === 'TokenExpiredError') {
      return sendError(res, 'UnauthorizedError', 'Access token has expired', 401);
    }
    if (error.name === 'JsonWebTokenError') {
      return sendError(res, 'UnauthorizedError', 'Invalid access token', 401);
    }
    return sendError(res, 'InternalServerError', 'Authentication failed', 500);
  }
};