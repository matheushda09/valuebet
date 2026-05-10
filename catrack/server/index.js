require('dotenv').config();
const express = require('express');
const http = require('http');
const path = require('path');
const cors = require('cors');
const { Server } = require('socket.io');
const config = require('./config');
const db = require('./database');
const { GameEngine } = require('./gameEngine');
const { registerSocketEvents } = require('./socketEvents');
const { DemoSimulator } = require('./demo');

const app = express();
const server = http.createServer(app);
const io = new Server(server, {
  cors: { origin: '*' }
});

const publicRoot = path.join(__dirname, '../public');
const overlayIndex = path.join(publicRoot, 'overlay/index.html');
const adminIndex = path.join(publicRoot, 'admin/index.html');

app.use(cors());
app.use(express.json());

app.get('/', (req, res) => res.redirect('/overlay'));
app.get(['/overlay', '/overlay/'], (req, res) => res.sendFile(overlayIndex));
app.get(['/admin', '/admin/'], (req, res) => res.sendFile(adminIndex));

app.use('/overlay', express.static(path.join(publicRoot, 'overlay')));
app.use('/admin', express.static(path.join(publicRoot, 'admin')));
app.use('/assets', express.static(path.join(publicRoot, 'assets')));

const engine = new GameEngine(io);
registerSocketEvents(io, engine);
engine.startLobby();

app.get('/api/gift-map', (req, res) => {
  res.json(db.loadGiftMap());
});

app.get('/api/leaderboard', (req, res) => {
  res.json(db.getLeaderboard.all());
});

app.get('/api/game-state', (req, res) => {
  res.json(engine._buildState());
});

app.post('/api/gift-map', (req, res) => {
  const { giftId, giftName, diamondValue, meters, effect, label } = req.body;
  db.upsertGift.run(giftId, giftName, diamondValue, meters, effect, label);
  engine.reloadGiftMap();
  res.json({ ok: true, giftMap: db.loadGiftMap() });
});

app.delete('/api/gift-map/:giftId', (req, res) => {
  db.deleteGift.run(parseInt(req.params.giftId, 10));
  engine.reloadGiftMap();
  res.json({ ok: true, giftMap: db.loadGiftMap() });
});

let demo = null;
if (config.DEMO_MODE) {
  demo = new DemoSimulator(engine);
  setTimeout(() => {
    engine.startCountdown();
    setTimeout(() => demo.start(), (config.GAME.COUNTDOWN_SECONDS + 1) * 1000);
  }, 3000);
}

function shutdown(signal) {
  console.log(`\n⏹ Encerrando servidor (${signal})...`);

  if (demo) {
    demo.stop();
  }

  if (engine.sessionId) {
    db.endSession.run(engine.sessionId);
  }

  db.close();
  process.exit(0);
}

server.listen(config.PORT, () => {
  console.log('\n Cat Race Live rodando!');
  console.log(`   Overlay: http://localhost:${config.PORT}/overlay`);
  console.log(`   Admin:   http://localhost:${config.PORT}/admin`);
  console.log(`   Modo demo: ${config.DEMO_MODE ? '✅ ATIVO' : '❌ desativado'}\n`);
});

process.on('SIGINT', () => shutdown('SIGINT'));
process.on('SIGTERM', () => shutdown('SIGTERM'));
