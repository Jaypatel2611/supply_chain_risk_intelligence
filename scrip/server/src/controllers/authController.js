const bcrypt = require('bcryptjs');
const jwt = require('jsonwebtoken');
const User = require('../models/User');
const { sendSuccess, sendError } = require('../utils/apiResponse');

/**
 * Helper to generate dual JWT tokens
 */
const generateTokens = (user) => {
  const payload = {
    userId: user._id,
    role: user.role
  };

  const accessToken = jwt.sign(
    payload,
    process.env.JWT_ACCESS_SECRET,
    { expiresIn: process.env.JWT_ACCESS_EXPIRES || '15m' }
  );

  const refreshToken = jwt.sign(
    { userId: user._id },
    process.env.JWT_REFRESH_SECRET,
    { expiresIn: process.env.JWT_REFRESH_EXPIRES || '7d' }
  );

  return { accessToken, refreshToken };
};

/**
 * POST /api/v1/auth/register
 */
exports.register = async (req, res) => {
  try {
    const { email, password, role } = req.body;

    if (!email || !password) {
      return sendError(res, 'ValidationError', 'Email and password are required', 422, [
        { field: !email ? 'email' : 'password', issue: 'required' }
      ]);
    }

    // 1. Check existing user
    const existingUser = await User.findOne({ email: email.toLowerCase() });
    if (existingUser) {
      return sendError(res, 'ConflictError', 'User with this email already exists', 409);
    }

    // 2. Hash password
    const salt = await bcrypt.genSalt(12);
    const password_hash = await bcrypt.hash(password, salt);

    // 3. Save user
    const newUser = await User.create({
      email: email.toLowerCase(),
      password_hash,
      role: role || 'viewer',
      created_by: 'system',
      updated_by: 'system'
    });

    // 4. Return success response (never expose password_hash)
    return sendSuccess(
      res,
      {
        user: {
          id: newUser._id,
          email: newUser.email,
          role: newUser.role,
          created_at: newUser.created_at
        }
      },
      201
    );
  } catch (error) {
    console.error('Register Error:', error);
    return sendError(res, 'InternalServerError', 'Failed to register user', 500);
  }
};

/**
 * POST /api/v1/auth/login
 */
exports.login = async (req, res) => {
  try {
    const { email, password } = req.body;

    if (!email || !password) {
      return sendError(res, 'ValidationError', 'Email and password are required', 422);
    }

    // 1. Verify user exists
    const user = await User.findOne({ email: email.toLowerCase(), is_active: true });
    if (!user) {
      return sendError(res, 'UnauthorizedError', 'Invalid credentials', 401);
    }

    // 2. Compare passwords
    const isMatch = await bcrypt.compare(password, user.password_hash);
    if (!isMatch) {
      return sendError(res, 'UnauthorizedError', 'Invalid credentials', 401);
    }

    // 3. Generate Access and Refresh Tokens
    const { accessToken, refreshToken } = generateTokens(user);

    // Optional: Store hashed refresh token in DB if tracking active sessions
    user.updated_by = user._id.toString();
    await user.save();

    // 4. Return response
    return sendSuccess(res, {
      user: {
        id: user._id,
        email: user.email,
        role: user.role
      },
      tokens: {
        accessToken,
        refreshToken
      }
    });
  } catch (error) {
    console.error('Login Error:', error);
    return sendError(res, 'InternalServerError', 'Failed to process login', 500);
  }
};

/**
 * POST /api/v1/auth/refresh
 */
exports.refresh = async (req, res) => {
  try {
    const { refreshToken } = req.body;

    if (!refreshToken) {
      return sendError(res, 'ValidationError', 'Refresh token is required', 400);
    }

    // 1. Verify Refresh Token with dedicated secret
    let decoded;
    try {
      decoded = jwt.verify(refreshToken, process.env.JWT_REFRESH_SECRET);
    } catch (err) {
      return sendError(res, 'UnauthorizedError', 'Invalid or expired refresh token', 401);
    }

    // 2. Verify user still exists and is active
    const user = await User.findById(decoded.userId);
    if (!user || !user.is_active) {
      return sendError(res, 'UnauthorizedError', 'User no longer exists or is deactivated', 401);
    }

    // 3. Issue new access token
    const newAccessToken = jwt.sign(
      { userId: user._id, role: user.role },
      process.env.JWT_ACCESS_SECRET,
      { expiresIn: process.env.JWT_ACCESS_EXPIRES || '15m' }
    );

    return sendSuccess(res, {
      accessToken: newAccessToken
    });
  } catch (error) {
    console.error('Refresh Error:', error);
    return sendError(res, 'InternalServerError', 'Failed to refresh token', 500);
  }
};