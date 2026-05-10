const fs = require('fs');
const path = require('path');
const Database = require('better-sqlite3');
const config = require('./config');

const dbFile = path.resolve(config.DB_PATH);
fs.mkdirSync(path.dirname(dbFile), { recursive: true });

const database = new Database(dbFile);
database.pragma('journal_mode = WAL');

database.exec(`
  CREATE TABLE IF NOT EXISTS sessions (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    started_at   DATETIME DEFAULT CURRENT_TIMESTAMP,
    ended_at     DATETIME,
    total_rounds INTEGER DEFAULT 0,
    total_gifts  INTEGER DEFAULT 0
  );

  CREATE TABLE IF NOT EXISTS rounds (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id       INTEGER REFERENCES sessions(id),
    round_number     INTEGER,
    winner_country   TEXT,
    track_length     INTEGER,
    duration_seconds INTEGER,
    countries_json   TEXT,
    started_at       DATETIME DEFAULT CURRENT_TIMESTAMP,
    ended_at         DATETIME
  );

  CREATE TABLE IF NOT EXISTS donations (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id      INTEGER REFERENCES sessions(id),
    round_id        INTEGER REFERENCES rounds(id),
    user_id         TEXT NOT NULL,
    nickname        TEXT,
    country_code    TEXT NOT NULL,
    gift_id         INTEGER,
    gift_name       TEXT,
    diamonds        INTEGER NOT NULL,
    meters_advanced REAL NOT NULL,
    effect          TEXT,
    donated_at      DATETIME DEFAULT CURRENT_TIMESTAMP
  );

  CREATE TABLE IF NOT EXISTS user_countries (
    user_id      TEXT PRIMARY KEY,
    nickname     TEXT,
    country_code TEXT,
    round_id     INTEGER,
    assigned_at  DATETIME DEFAULT CURRENT_TIMESTAMP
  );

  CREATE TABLE IF NOT EXISTS gift_map (
    gift_id       INTEGER PRIMARY KEY,
    gift_name     TEXT,
    diamond_value INTEGER,
    meters        REAL DEFAULT 1.0,
    effect        TEXT DEFAULT 'normal',
    label         TEXT,
    updated_at    DATETIME DEFAULT CURRENT_TIMESTAMP
  );

  CREATE TABLE IF NOT EXISTS leaderboard (
    user_id           TEXT PRIMARY KEY,
    nickname          TEXT,
    total_diamonds    INTEGER DEFAULT 0,
    total_races       INTEGER DEFAULT 0,
    country_most_used TEXT,
    wins              INTEGER DEFAULT 0,
    last_seen         DATETIME
  );
`);

const startSession = database.prepare(`INSERT INTO sessions DEFAULT VALUES`);
const endSession = database.prepare(`
  UPDATE sessions
  SET ended_at = CURRENT_TIMESTAMP
  WHERE id = ?
`);
const incSessionRounds = database.prepare(`
  UPDATE sessions
  SET total_rounds = total_rounds + 1
  WHERE id = ?
`);
const incSessionGifts = database.prepare(`
  UPDATE sessions
  SET total_gifts = total_gifts + ?
  WHERE id = ?
`);

const startRound = database.prepare(`
  INSERT INTO rounds (session_id, round_number, track_length, started_at)
  VALUES (?, ?, ?, CURRENT_TIMESTAMP)
`);
const endRound = database.prepare(`
  UPDATE rounds
  SET winner_country = ?, duration_seconds = ?, countries_json = ?, ended_at = CURRENT_TIMESTAMP
  WHERE id = ?
`);

const saveDonation = database.prepare(`
  INSERT INTO donations (
    session_id, round_id, user_id, nickname, country_code,
    gift_id, gift_name, diamonds, meters_advanced, effect
  )
  VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
`);

const setUserCountry = database.prepare(`
  INSERT INTO user_countries (user_id, nickname, country_code, round_id)
  VALUES (?, ?, ?, ?)
  ON CONFLICT(user_id) DO UPDATE SET
    nickname = excluded.nickname,
    country_code = excluded.country_code,
    round_id = excluded.round_id,
    assigned_at = CURRENT_TIMESTAMP
`);
const getUserCountry = database.prepare(`
  SELECT country_code
  FROM user_countries
  WHERE user_id = ?
`);
const getUserCountryInRound = database.prepare(`
  SELECT country_code
  FROM user_countries
  WHERE user_id = ? AND round_id = ?
`);

const getGiftMap = database.prepare(`SELECT * FROM gift_map`);
const upsertGift = database.prepare(`
  INSERT INTO gift_map (gift_id, gift_name, diamond_value, meters, effect, label, updated_at)
  VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
  ON CONFLICT(gift_id) DO UPDATE SET
    gift_name = excluded.gift_name,
    diamond_value = excluded.diamond_value,
    meters = excluded.meters,
    effect = excluded.effect,
    label = excluded.label,
    updated_at = CURRENT_TIMESTAMP
`);
const deleteGift = database.prepare(`
  DELETE FROM gift_map
  WHERE gift_id = ?
`);

const upsertLeaderboard = database.prepare(`
  INSERT INTO leaderboard (user_id, nickname, total_diamonds, total_races, country_most_used, last_seen)
  VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
  ON CONFLICT(user_id) DO UPDATE SET
    nickname = excluded.nickname,
    total_diamonds = leaderboard.total_diamonds + excluded.total_diamonds,
    total_races = leaderboard.total_races + excluded.total_races,
    country_most_used = excluded.country_most_used,
    last_seen = CURRENT_TIMESTAMP
`);
const getLeaderboard = database.prepare(`
  SELECT *
  FROM leaderboard
  ORDER BY total_diamonds DESC, wins DESC, last_seen DESC
  LIMIT 20
`);
const incrementWin = database.prepare(`
  UPDATE leaderboard
  SET wins = wins + 1
  WHERE user_id = ?
`);
const getWinningUsersForRound = database.prepare(`
  SELECT DISTINCT user_id
  FROM donations
  WHERE round_id = ? AND country_code = ?
`);

function loadGiftMap() {
  const rows = getGiftMap.all();
  const map = {};

  rows.forEach((row) => {
    map[row.gift_id] = {
      name: row.gift_name,
      diamondValue: row.diamond_value,
      meters: row.meters,
      effect: row.effect,
      label: row.label
    };
  });

  return map;
}

function recordLeaderboardDonation(userId, nickname, diamonds, countryCode, isFirstDonationInRound) {
  upsertLeaderboard.run(
    userId,
    nickname,
    diamonds,
    isFirstDonationInRound ? 1 : 0,
    countryCode
  );
}

function close() {
  database.close();
}

const db = {
  startSession,
  endSession,
  incSessionRounds,
  incSessionGifts,
  startRound,
  endRound,
  saveDonation,
  setUserCountry,
  getUserCountry,
  getUserCountryInRound,
  getGiftMap,
  upsertGift,
  deleteGift,
  loadGiftMap,
  upsertLeaderboard,
  recordLeaderboardDonation,
  getLeaderboard,
  incrementWin,
  getWinningUsersForRound,
  close
};

module.exports = db;
