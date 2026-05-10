const config = require('./config');
const db = require('./database');
const { COUNTRIES, COUNTRIES_ORDERED } = require('./countryMap');
const { resolveGift } = require('./giftResolver');
const { DEFAULT_GIFT_MAP } = require('./giftMap');

const PHASES = {
  LOBBY: 'lobby',
  COUNTDOWN: 'countdown',
  RACING: 'racing',
  FINISHED: 'finished',
  COOLDOWN: 'cooldown'
};

class GameEngine {
  constructor(io) {
    this.io = io;
    this.phase = PHASES.LOBBY;
    this.racers = this._initRacers();
    this.timer = config.GAME.ROUND_DURATION;
    this.timerInterval = null;
    this.sessionId = null;
    this.roundId = null;
    this.roundNumber = 0;
    this.giftMap = { ...DEFAULT_GIFT_MAP, ...db.loadGiftMap() };
    this.userCountries = {};
    this.userDonatedThisRound = new Set();
    this.leaderboardUsersThisRound = new Set();
    this.globalMultiplier = 1.0;
    this.activeEvent = null;
    this._startSession();
  }

  _initRacers() {
    return COUNTRIES_ORDERED.map((country) => ({
      countryCode: country.code,
      position: 0,
      totalDiamonds: 0,
      totalMeters: 0,
      topDonor: null,
      state: 'idle',
      frame: 0
    }));
  }

  _startSession() {
    const result = db.startSession.run();
    this.sessionId = result.lastInsertRowid;
    console.log(` Sessão iniciada (ID: ${this.sessionId})`);
  }

  startLobby() {
    clearInterval(this.timerInterval);
    this.timerInterval = null;
    this.phase = PHASES.LOBBY;
    this.timer = config.GAME.ROUND_DURATION;
    this.roundId = null;
    this.racers = this._initRacers();
    this.userDonatedThisRound.clear();
    this.leaderboardUsersThisRound.clear();
    this.globalMultiplier = 1.0;
    this.activeEvent = null;
    this._emit('game:phase', { phase: PHASES.LOBBY });
    this._emit('game:state', this._buildState());
    console.log(' Lobby aberto. Aguardando início da corrida...');
  }

  async startCountdown() {
    if (this.phase !== PHASES.LOBBY) {
      return;
    }

    this.phase = PHASES.COUNTDOWN;
    this.roundNumber += 1;
    this.timer = config.GAME.ROUND_DURATION;
    this.userDonatedThisRound.clear();
    this.leaderboardUsersThisRound.clear();
    this.globalMultiplier = 1.0;

    const result = db.startRound.run(
      this.sessionId,
      this.roundNumber,
      config.GAME.TRACK_LENGTH
    );
    this.roundId = result.lastInsertRowid;

    this._emit('game:phase', { phase: PHASES.COUNTDOWN });
    this._emit('game:state', this._buildState());

    for (let i = config.GAME.COUNTDOWN_SECONDS; i >= 1; i -= 1) {
      if (this.phase !== PHASES.COUNTDOWN) {
        return;
      }

      this._emit('game:countdown', { count: i });
      await this._sleep(1000);
    }

    if (this.phase !== PHASES.COUNTDOWN) {
      return;
    }

    this._emit('game:countdown', { count: 0 });
    this._startRacing();
  }

  _startRacing() {
    this.phase = PHASES.RACING;
    this.timer = config.GAME.ROUND_DURATION;
    this.racers.forEach((racer) => {
      racer.state = 'idle';
    });

    this._emit('game:phase', { phase: PHASES.RACING });
    this._emit('game:timer', { seconds: this.timer });
    this._emit('game:state', this._buildState());

    this.timerInterval = setInterval(() => {
      this.timer -= 1;
      this._emit('game:timer', { seconds: this.timer });

      if (this.timer <= 0) {
        this._endRound(null);
      }
    }, 1000);

    if (config.ENABLE_RACE_EVENTS) {
      this._scheduleNextEvent();
    }

    console.log(` Corrida ${this.roundNumber} iniciada!`);
  }

  processGift(giftData) {
    if (this.phase !== PHASES.RACING) {
      return false;
    }

    const userId = String(giftData.userId || '').trim();
    const nickname = giftData.nickname || 'viewer';
    const giftId = Number(giftData.giftId);
    const giftCount = Number(giftData.giftCount) || 1;
    const diamondCount = Number(giftData.diamondCount) || 0;
    const totalDiamonds = diamondCount * giftCount;

    if (!userId || Number.isNaN(giftId)) {
      if (config.DEBUG_GIFTS) {
        console.log('⚠️  Gift recebido com payload inválido. Ignorando.');
      }
      return false;
    }

    let countryCode = giftData.countryCode || this.userCountries[userId];
    if (!countryCode) {
      const inRound = this.roundId ? db.getUserCountryInRound.get(userId, this.roundId) : null;
      const fallback = inRound || db.getUserCountry.get(userId);
      if (fallback) {
        countryCode = fallback.country_code;
        this.userCountries[userId] = countryCode;
      }
    }

    if (!countryCode) {
      if (config.DEBUG_GIFTS) {
        console.log(`⚠️  @${nickname} doou mas não tem país. Ignorando.`);
      }
      return false;
    }

    this.userDonatedThisRound.add(userId);

    const { meters, effect, label } = resolveGift(giftData, this.giftMap);
    const finalMeters = meters * this.globalMultiplier;

    if (config.DEBUG_GIFTS) {
      console.log(
        ` [GIFT] ID:${giftId} | ${giftData.giftName} | ${totalDiamonds} diamantes | @${nickname} | ${countryCode} | +${finalMeters}m`
      );
    }

    const racer = this.racers.find((entry) => entry.countryCode === countryCode);
    if (!racer) {
      return false;
    }

    racer.position = Math.min(racer.position + finalMeters, config.GAME.TRACK_LENGTH);
    racer.totalDiamonds += totalDiamonds;
    racer.totalMeters += finalMeters;
    racer.state = effect === 'legendary' || effect === 'turbo' ? 'boost' : 'run';

    if (!racer.topDonor || totalDiamonds > racer.topDonor.diamonds) {
      racer.topDonor = { userId, nickname, diamonds: totalDiamonds };
    }

    db.saveDonation.run(
      this.sessionId,
      this.roundId,
      userId,
      nickname,
      countryCode,
      giftId,
      giftData.giftName,
      totalDiamonds,
      finalMeters,
      effect
    );
    db.incSessionGifts.run(giftCount, this.sessionId);
    db.recordLeaderboardDonation(
      userId,
      nickname,
      totalDiamonds,
      countryCode,
      !this.leaderboardUsersThisRound.has(userId)
    );
    this.leaderboardUsersThisRound.add(userId);

    this._emit('game:move', {
      countryCode,
      meters: finalMeters,
      effect,
      label,
      nickname,
      newPosition: racer.position
    });
    this._emit('game:state', this._buildState());

    if (racer.position >= config.GAME.TRACK_LENGTH) {
      this._endRound(countryCode);
    }

    return true;
  }

  assignCountry(userId, nickname, countryCode) {
    if (!COUNTRIES[countryCode]) {
      return false;
    }

    if (this.userDonatedThisRound.has(userId)) {
      this._emit('game:chat_response', {
        userId,
        message: `@${nickname} já doou neste round e não pode trocar de país!`
      });
      return false;
    }

    this.userCountries[userId] = countryCode;
    db.setUserCountry.run(userId, nickname, countryCode, this.roundId);
    this._emit('game:country_assigned', { userId, nickname, countryCode });
    this._emit('game:chat_response', {
      userId,
      message: `@${nickname} entrou no time ${countryCode.toUpperCase()}!`
    });
    return true;
  }

  _endRound(winnerCode) {
    if (![PHASES.COUNTDOWN, PHASES.RACING].includes(this.phase)) {
      return;
    }

    clearInterval(this.timerInterval);
    this.timerInterval = null;
    this.phase = PHASES.FINISHED;
    this.globalMultiplier = 1.0;
    this.activeEvent = null;

    if (!winnerCode) {
      const leader = this.racers.reduce((a, b) => (a.position >= b.position ? a : b));
      winnerCode = leader.countryCode;
    }

    const duration = Math.max(0, config.GAME.ROUND_DURATION - this.timer);
    const countriesJson = JSON.stringify(
      this.racers.map((racer) => ({
        code: racer.countryCode,
        finalPosition: racer.position,
        totalDiamonds: racer.totalDiamonds
      }))
    );

    if (this.roundId) {
      db.endRound.run(winnerCode, duration, countriesJson, this.roundId);
    }
    db.incSessionRounds.run(this.sessionId);

    this.racers.forEach((racer) => {
      racer.state = racer.countryCode === winnerCode ? 'celebrate' : 'lose';
    });

    if (this.roundId) {
      const winners = db.getWinningUsersForRound.all(this.roundId, winnerCode);
      winners.forEach((winner) => {
        db.incrementWin.run(winner.user_id);
      });
    }

    this._emit('game:round_end', {
      winner: winnerCode,
      racers: this.racers,
      duration
    });
    this._emit('game:state', this._buildState());

    console.log(` Round ${this.roundNumber} encerrado! Vencedor: ${winnerCode}`);

    setTimeout(() => this._startCooldown(), config.GAME.VICTORY_DISPLAY_SECONDS * 1000);
  }

  _startCooldown() {
    this.phase = PHASES.COOLDOWN;
    this._emit('game:phase', { phase: PHASES.COOLDOWN });
    this._emit('game:state', this._buildState());
    setTimeout(() => this.startLobby(), config.GAME.COOLDOWN_SECONDS * 1000);
  }

  _scheduleNextEvent() {
    const delaySeconds =
      config.GAME.RACE_EVENT_MIN_INTERVAL +
      Math.random() * (config.GAME.RACE_EVENT_MAX_INTERVAL - config.GAME.RACE_EVENT_MIN_INTERVAL);

    setTimeout(() => {
      if (this.phase === PHASES.RACING) {
        this._triggerRandomEvent();
        this._scheduleNextEvent();
      }
    }, delaySeconds * 1000);
  }

  _triggerRandomEvent() {
    const events = [
      {
        name: '⚡ TURBO ZONE!',
        description: 'Próximos 15s: doações valem o dobro de metros!',
        effect: 'double',
        duration: 15
      },
      {
        name: 'Casca de Banana!',
        description: 'O gatinho líder escorregou! -100m!',
        effect: 'penalty',
        value: -100
      },
      {
        name: 'Chuva de Sorte!',
        description: 'País com menos metros avança 150m de graça!',
        effect: 'underdog',
        value: 150
      },
      {
        name: 'Subida Íngreme!',
        description: 'Próximos 20s: doações valem metade dos metros.',
        effect: 'half',
        duration: 20
      },
      {
        name: 'Warp Zone!',
        description: 'Um país aleatório teleporta +200m para frente!',
        effect: 'warp',
        value: 200
      }
    ];

    const event = events[Math.floor(Math.random() * events.length)];
    this.activeEvent = event;
    this._applyEvent(event);
    this._emit('game:event', event);
    this._emit('game:state', this._buildState());
    console.log(` Evento surpresa: ${event.name}`);
  }

  _applyEvent(event) {
    if (event.effect === 'double') {
      this.globalMultiplier = 2.0;
      setTimeout(() => {
        this.globalMultiplier = 1.0;
        this.activeEvent = null;
        this._emit('game:state', this._buildState());
      }, event.duration * 1000);
      return;
    }

    if (event.effect === 'half') {
      this.globalMultiplier = 0.5;
      setTimeout(() => {
        this.globalMultiplier = 1.0;
        this.activeEvent = null;
        this._emit('game:state', this._buildState());
      }, event.duration * 1000);
      return;
    }

    if (event.effect === 'penalty') {
      const leader = this.racers.reduce((a, b) => (a.position >= b.position ? a : b));
      leader.position = Math.max(0, leader.position + event.value);
      this._emit('game:move', {
        countryCode: leader.countryCode,
        meters: event.value,
        effect: 'penalty',
        label: `${event.value}m`,
        newPosition: leader.position
      });
      this.activeEvent = null;
      return;
    }

    if (event.effect === 'underdog') {
      const last = this.racers.reduce((a, b) => (a.position <= b.position ? a : b));
      last.position = Math.min(last.position + event.value, config.GAME.TRACK_LENGTH);
      this._emit('game:move', {
        countryCode: last.countryCode,
        meters: event.value,
        effect: 'boost',
        label: `+${event.value}m`,
        newPosition: last.position
      });
      this.activeEvent = null;
      return;
    }

    if (event.effect === 'warp') {
      const target = this.racers[Math.floor(Math.random() * this.racers.length)];
      target.position = Math.min(target.position + event.value, config.GAME.TRACK_LENGTH);
      this._emit('game:move', {
        countryCode: target.countryCode,
        meters: event.value,
        effect: 'legendary',
        label: `+${event.value}m`,
        newPosition: target.position
      });
      this.activeEvent = null;
    }
  }

  _buildState() {
    return {
      phase: this.phase,
      racers: this.racers,
      timer: this.timer,
      roundNumber: this.roundNumber,
      trackLength: config.GAME.TRACK_LENGTH,
      globalMultiplier: this.globalMultiplier
    };
  }

  _emit(event, data) {
    this.io.emit(event, data);
  }

  _sleep(ms) {
    return new Promise((resolve) => setTimeout(resolve, ms));
  }

  reloadGiftMap() {
    this.giftMap = { ...DEFAULT_GIFT_MAP, ...db.loadGiftMap() };
  }
}

module.exports = { GameEngine, PHASES };
