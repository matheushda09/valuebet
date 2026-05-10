const { COUNTRIES_ORDERED } = require('./countryMap');

const FAKE_USERS = [
  { userId: 'u001', nickname: 'brunasilva' },
  { userId: 'u002', nickname: 'carlos_mx' },
  { userId: 'u003', nickname: 'argie_fan' },
  { userId: 'u004', nickname: 'peruano99' },
  { userId: 'u005', nickname: 'chilensis' },
  { userId: 'u006', nickname: 'usa_pride' },
  { userId: 'u007', nickname: 'colombiana' },
  { userId: 'u008', nickname: 'vzla_go' },
  { userId: 'u009', nickname: 'maple_leaf' },
  { userId: 'u010', nickname: 'espanol_fc' }
];

const GIFT_POOL = [
  { giftId: 5655, giftName: 'Rosa', diamondCount: 1 },
  { giftId: 5655, giftName: 'Rosa', diamondCount: 1 },
  { giftId: 5655, giftName: 'Rosa', diamondCount: 1 },
  { giftId: 5461, giftName: 'Coração', diamondCount: 5 },
  { giftId: 7781, giftName: 'Dinheiro', diamondCount: 10 },
  { giftId: 5357, giftName: 'Foguete', diamondCount: 20 }
];

class DemoSimulator {
  constructor(engine) {
    this.engine = engine;
    this.interval = null;
    this.active = false;

    FAKE_USERS.forEach((user, index) => {
      const country = COUNTRIES_ORDERED[index % COUNTRIES_ORDERED.length];
      engine.userCountries[user.userId] = country.code;
    });
  }

  start() {
    if (this.active) {
      return;
    }

    this.active = true;
    console.log(' Modo demo ativado — simulando doações...');
    this._tick();
  }

  stop() {
    this.active = false;

    if (this.interval) {
      clearTimeout(this.interval);
      this.interval = null;
    }

    console.log(' Modo demo desativado.');
  }

  _tick() {
    if (!this.active) {
      return;
    }

    const user = FAKE_USERS[Math.floor(Math.random() * FAKE_USERS.length)];
    const gift = GIFT_POOL[Math.floor(Math.random() * GIFT_POOL.length)];

    this.engine.processGift({
      ...user,
      ...gift,
      giftCount: 1,
      repeatEnd: true
    });

    const delay = 500 + Math.random() * 2500;
    this.interval = setTimeout(() => this._tick(), delay);
  }
}

module.exports = { DemoSimulator };
