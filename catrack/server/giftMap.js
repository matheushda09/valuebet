const DEFAULT_GIFT_MAP = {
  5655: { name: 'Rosa', diamondValue: 1, meters: 1, effect: 'normal', label: ' +1m' },
  6953: { name: 'TikTok', diamondValue: 1, meters: 1, effect: 'normal', label: ' +1m' },
  7082: { name: 'Like', diamondValue: 1, meters: 1, effect: 'normal', label: ' +1m' },
  5461: { name: 'Coração', diamondValue: 5, meters: 6, effect: 'small', label: '❤️ +6m' },
  7781: { name: 'Dinheiro', diamondValue: 10, meters: 12, effect: 'medium', label: ' +12m' },
  5357: { name: 'Foguete', diamondValue: 20, meters: 25, effect: 'boost', label: ' +25m BOOST!' },
  7204: { name: 'Carro', diamondValue: 50, meters: 65, effect: 'turbo', label: ' +65m TURBO!' },
  6829: { name: 'Lion', diamondValue: 500, meters: 650, effect: 'legendary', label: ' +650m LENDÁRIO!' },
  7366: { name: 'Drama Queen', diamondValue: 5000, meters: 5001, effect: 'legendary', label: ' FIM DE JOGO!' }
};

function resolveEffectByMeters(meters) {
  if (meters >= 500) return 'legendary';
  if (meters >= 50) return 'turbo';
  if (meters >= 20) return 'boost';
  if (meters >= 5) return 'medium';
  if (meters >= 2) return 'small';
  return 'normal';
}

module.exports = { DEFAULT_GIFT_MAP, resolveEffectByMeters };
