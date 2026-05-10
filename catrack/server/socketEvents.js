const { getCountryByCommand } = require('./countryMap');
const db = require('./database');
const config = require('./config');

/*
Socket.io event reference

Servidor -> Clientes
- game:state
- game:phase
- game:countdown
- game:timer
- game:move
- game:round_end
- game:event
- game:viewers
- game:follow
- game:country_assigned
- game:chat_response
- admin:gift_map_updated
- admin:config_saved

Clientes -> Servidor
- state:request
- ttls:gift
- ttls:chat
- ttls:viewer
- ttls:follow
- admin:lobby
- admin:start
- admin:end_round
- admin:reset
- admin:config
- admin:manual_gift
- admin:gift_upsert
- admin:gift_delete
- admin:gift_map_request
*/

function toOptionalNumber(value) {
  if (value === undefined || value === null || value === '') {
    return null;
  }

  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed : null;
}

function registerSocketEvents(io, engine) {
  io.on('connection', (socket) => {
    console.log(` Cliente conectado: ${socket.id}`);

    socket.on('state:request', () => {
      socket.emit('game:state', engine._buildState());
    });

    socket.on('admin:lobby', () => engine.startLobby());
    socket.on('admin:start', () => engine.startCountdown());
    socket.on('admin:end_round', () => engine._endRound(null));
    socket.on('admin:reset', () => engine.startLobby());

    socket.on('admin:config', ({ trackLength, roundDuration, metersPerDiamond } = {}) => {
      const nextTrackLength = toOptionalNumber(trackLength);
      const nextRoundDuration = toOptionalNumber(roundDuration);
      const nextMetersPerDiamond = toOptionalNumber(metersPerDiamond);

      if (nextTrackLength) {
        config.GAME.TRACK_LENGTH = nextTrackLength;
      }
      if (nextRoundDuration) {
        config.GAME.ROUND_DURATION = nextRoundDuration;
      }
      if (nextMetersPerDiamond) {
        config.GAME.METERS_PER_DIAMOND = nextMetersPerDiamond;
      }

      socket.emit('admin:config_saved', config.GAME);
      io.emit('game:state', engine._buildState());
    });

    socket.on('admin:manual_gift', (data) => {
      engine.processGift(data);
    });

    socket.on('admin:gift_upsert', ({ giftId, giftName, diamondValue, meters, effect, label }) => {
      db.upsertGift.run(giftId, giftName, diamondValue, meters, effect, label);
      engine.reloadGiftMap();
      io.emit('admin:gift_map_updated', db.loadGiftMap());
    });

    socket.on('admin:gift_delete', ({ giftId }) => {
      db.deleteGift.run(giftId);
      engine.reloadGiftMap();
      io.emit('admin:gift_map_updated', db.loadGiftMap());
    });

    socket.on('admin:gift_map_request', () => {
      socket.emit('admin:gift_map_updated', db.loadGiftMap());
    });

    socket.on('ttls:gift', (giftData) => {
      engine.processGift(giftData);
    });

    socket.on('ttls:chat', ({ userId, nickname, comment }) => {
      if (config.LOG_ALL_CHAT) {
        console.log(` @${nickname}: ${comment}`);
      }

      const countryCode = getCountryByCommand(comment);
      if (countryCode) {
        engine.assignCountry(userId, nickname, countryCode);
      }
    });

    socket.on('ttls:viewer', ({ viewerCount }) => {
      io.emit('game:viewers', { count: viewerCount });
    });

    socket.on('ttls:follow', ({ userId, nickname }) => {
      void userId;
      io.emit('game:follow', { nickname });
    });

    socket.on('disconnect', () => {
      console.log(` Cliente desconectado: ${socket.id}`);
    });
  });
}

module.exports = { registerSocketEvents };
