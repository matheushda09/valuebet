const config = require('./config');
const { resolveEffectByMeters } = require('./giftMap');

function resolveGift(giftData, giftMap) {
  const giftId = Number(giftData.giftId);
  const giftName = giftData.giftName || 'Gift';
  const diamondCount = Number(giftData.diamondCount) || 0;
  const giftCount = Number(giftData.giftCount) || 1;
  const mapping = giftMap[giftId];

  if (mapping) {
    const totalMeters = Number(mapping.meters) * giftCount;
    return {
      meters: totalMeters,
      effect: mapping.effect,
      label: mapping.label
    };
  }

  const totalMeters = diamondCount * giftCount * config.GAME.METERS_PER_DIAMOND;

  return {
    meters: totalMeters,
    effect: resolveEffectByMeters(totalMeters),
    label: `${giftName} +${totalMeters}m`
  };
}

module.exports = { resolveGift };
