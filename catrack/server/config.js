require('dotenv').config();

module.exports = {
  PORT: parseInt(process.env.PORT, 10) || 3000,
  NODE_ENV: process.env.NODE_ENV || 'development',
  DEMO_MODE: process.env.DEMO_MODE === 'true',
  DEBUG_GIFTS: process.env.DEBUG_GIFTS === 'true',
  LOG_ALL_CHAT: process.env.LOG_ALL_CHAT === 'true',
  ENABLE_RACE_EVENTS: process.env.ENABLE_RACE_EVENTS !== 'false',

  GAME: {
    TRACK_LENGTH: parseInt(process.env.DEFAULT_TRACK_LENGTH, 10) || 5000,
    ROUND_DURATION: parseInt(process.env.DEFAULT_ROUND_DURATION, 10) || 120,
    METERS_PER_DIAMOND: parseFloat(process.env.DEFAULT_METERS_PER_DIAMOND) || 1.0,
    COUNTDOWN_SECONDS: 3,
    COOLDOWN_SECONDS: 15,
    VICTORY_DISPLAY_SECONDS: 8,
    IDLE_TIMEOUT_SECONDS: 60,
    RACE_EVENT_MIN_INTERVAL: 45,
    RACE_EVENT_MAX_INTERVAL: 90
  },

  DB_PATH: './data/catrack.db'
};
