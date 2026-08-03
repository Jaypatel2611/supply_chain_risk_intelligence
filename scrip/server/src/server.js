// server/src/server.js
const app = require("./app");
const mongoose = require("mongoose");
require("dotenv").config();

const PORT = process.env.PORT || 5000;
const MONGODB_URI = process.env.MONGODB_URI;

if (!MONGODB_URI) {
  console.error("FATAL: MONGODB_URI is missing from environment variables.");
  process.exit(1);
}

mongoose
  .connect(MONGODB_URI)
  .then(() => {
    console.log("MongoDB connected successfully.");
    app.listen(PORT, () => {
      console.log(`SCRIP Server running on port :${PORT}`);
    });
  })
  .catch((err) => {
    console.error("MongoDB connection failed:", err.message);
    process.exit(1);
  });
// server/src/server.js
const http = require('http');
const app = require('./app'); // Import your Express setup
const { Server } = require('socket.io');

// 1. Wrap the Express app in a native HTTP server
const server = http.createServer(app);

// 2. Initialize Socket.io on the HTTP server
const io = new Server(server, {
  cors: {
    origin: "http://localhost:3000", // Your React frontend URL
    methods: ["GET", "POST"]
  }
});

// 3. Make 'io' globally accessible so your Mongoose hooks can use it
global.io = io;

// 4. Listen for frontend connections
io.on('connection', (socket) => {
  console.log(`[Socket] Frontend client connected: ${socket.id}`);
  
  socket.on('disconnect', () => {
    console.log(`[Socket] Client disconnected: ${socket.id}`);
  });
});

// 5. Start listening using 'server.listen' (NOT app.listen)
const PORT = process.env.PORT || 5000;
server.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
});