const express = require('express');
const router = express.Router();
const bcrypt = require('bcryptjs');
const jwt = require('jsonwebtoken');
const nodemailer = require('nodemailer');
const NodeCache = require('node-cache');
const { OAuth2Client } = require('google-auth-library');

const User = require('../models/User.model');

// Google OAuth Client Setup
const GOOGLE_CLIENT_ID = '862027732415-nld70l0qrhs8tjgshhakn0sa7m54uika.apps.googleusercontent.com';
const googleClient = new OAuth2Client(GOOGLE_CLIENT_ID);

// Cache & JWT Config
const otpCache = new NodeCache({ stdTTL: 300, checkperiod: 60 });
const JWT_SECRET = process.env.JWT_SECRET || 'super_secret_jwt_key_change_me';

// Email Transporter Setup
const transporter = nodemailer.createTransport({
    service: 'gmail',
    auth: {
        user: 'scintelligence1@gmail.com',
        pass: 'itap iypl tbrk esyn' 
    }
});

const generateOTP = () => Math.floor(100000 + Math.random() * 900000).toString();
const sendOTPEmail = async (email, otp, context) => {
    await transporter.sendMail({
        from: 'scintelligence1@gmail.com',
        to: email,
        subject: `${context} - Your Verification OTP`,
        text: `Your OTP for ${context} is: ${otp}. It is valid for 5 minutes.`
    });
};

const isValidEmail = (email) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
const isValidUsername = (username) => /^[a-zA-Z0-9_]{3,20}$/.test(username);

// --- 1. REGISTRATION ROUTES ---

router.post('/register/initiate', async (req, res) => {
    const { username, email, password } = req.body;
    if (!isValidUsername(username)) return res.status(400).json({ error: 'Username must be 3-20 alphanumeric characters.' });
    if (!isValidEmail(email)) return res.status(400).json({ error: 'Invalid email format.' });
    if (password.length < 6) return res.status(400).json({ error: 'Password must be at least 6 characters long.' });

    try {
        const existingUser = await User.findOne({ $or: [{ email }, { username }] });
        if (existingUser) return res.status(409).json({ error: 'Username or email already linked to an account.' });

        const otp = generateOTP();
        const hashed_password = await bcrypt.hash(password, 10);
        otpCache.set(`reg_${email}`, { username, email, password: hashed_password, otp });

        await sendOTPEmail(email, otp, 'Account Registration');
        res.status(200).json({ message: 'OTP sent to email. Please verify to complete registration.' });
    } catch (error) {
        res.status(500).json({ error: 'Internal server error' });
    }
});

router.post('/register/verify', async (req, res) => {
    const { email, otp } = req.body;
    const cachedData = otpCache.get(`reg_${email}`);
    if (!cachedData) return res.status(400).json({ error: 'OTP expired or invalid session. Please register again.' });
    if (cachedData.otp !== otp) return res.status(401).json({ error: 'Invalid OTP.' });

    try {
        const newUser = new User({ 
            username: cachedData.username, 
            email: cachedData.email, 
            password: cachedData.password 
        });
        await newUser.save();
        otpCache.del(`reg_${email}`);
        res.status(201).json({ message: 'Registration successful! You can now log in.' });
    } catch (error) {
        res.status(500).json({ error: 'Error creating account.' });
    }
});

// --- 2. LOGIN ROUTES ---

router.post('/login/initiate', async (req, res) => {
    const { identifier, password, rememberMe } = req.body; // Captures rememberMe from frontend

    if (!identifier || !password) return res.status(400).json({ error: 'Identifier and password required.' });

    try {
        const user = await User.findOne({ 
            $or: [{ email: identifier.toLowerCase() }, { username: identifier }] 
        });

        if (!user) return res.status(404).json({ error: 'User not found.' });

        const isMatch = await bcrypt.compare(password, user.password);
        if (!isMatch) return res.status(401).json({ error: 'Invalid credentials.' });

        const otp = generateOTP();
        
        // Cache session credentials along with rememberMe flag
        otpCache.set(`login_${user.email}`, { userId: user._id, rememberMe, otp });

        await sendOTPEmail(user.email, otp, 'Login Attempt');
        res.status(200).json({ message: 'OTP sent to registered email. Please verify to log in.', email: user.email });

    } catch (error) {
        res.status(500).json({ error: 'Internal server error.' });
    }
});

router.post('/login/verify', async (req, res) => {
    const { email, otp } = req.body;

    const cachedData = otpCache.get(`login_${email}`);
    if (!cachedData) return res.status(400).json({ error: 'OTP expired. Please try logging in again.' });

    if (cachedData.otp !== otp) return res.status(401).json({ error: 'Invalid OTP.' });

    try {
        // Dynamically assign token lifetime based on the "Remember Me" toggle
        const expiresIn = cachedData.rememberMe ? '30d' : '1d';
        const token = jwt.sign({ id: cachedData.userId }, JWT_SECRET, { expiresIn });

        otpCache.del(`login_${email}`);

        // Set token inside a secure HttpOnly cookie instead of sending it in the JSON body
        res.cookie('token', token, {
            httpOnly: true,
            secure: process.env.NODE_ENV === 'production',
            maxAge: cachedData.rememberMe ? 30 * 24 * 60 * 60 * 1000 : 24 * 60 * 60 * 1000
        });

        res.status(200).json({ message: 'Login successful!' });

    } catch (error) {
        res.status(500).json({ error: 'Error generating token.' });
    }
});

// --- 3. GOOGLE 1-CLICK LOGIN ---

router.post('/login/google', async (req, res) => {
    const { idToken } = req.body;
    if (!idToken) return res.status(400).json({ error: 'Google ID token is required.' });

    try {
        const ticket = await googleClient.verifyIdToken({ idToken, audience: GOOGLE_CLIENT_ID });
        const { email, name, email_verified } = ticket.getPayload();
        
        if (!email_verified) return res.status(401).json({ error: 'Google email is not verified.' });

        let user = await User.findOne({ email });
        if (!user) {
            const randomPassword = await bcrypt.hash(Math.random().toString(36).slice(-12), 12);
            const baseUsername = name.replace(/\s+/g, '').toLowerCase();
            user = new User({ 
                username: `${baseUsername}${Math.floor(Math.random() * 10000)}`, 
                email, 
                password: randomPassword 
            });
            await user.save();
        }

        const token = jwt.sign({ id: user._id }, JWT_SECRET, { expiresIn: '30d' });

        // Deliver token securely via HTTP-only cookie for Google login too
        res.cookie('token', token, {
            httpOnly: true,
            secure: process.env.NODE_ENV === 'production',
            maxAge: 30 * 24 * 60 * 60 * 1000
        });

        res.status(200).json({ message: 'Google login successful!', username: user.username });

    } catch (error) {
        console.error('Google Auth Error:', error);
        res.status(401).json({ error: 'Invalid or expired Google token.' });
    }
});

// --- 4. LOGOUT ROUTE ---

router.post('/logout', (req, res) => {
    res.clearCookie('token');
    res.status(200).json({ message: 'Logged out successfully' });
});

module.exports = router;