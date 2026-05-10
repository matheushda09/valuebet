const COUNTRIES = {
  mx: {
    code: 'mx',
    name: 'México',
    flag: '',
    chatCommands: ['!mx', '!mexico', '!mex'],
    primaryColor: '#006847',
    secondaryColor: '#CE1126',
    catAccent: '#006847',
    accessory: 'sombrero',
    laneIndex: 0
  },
  br: {
    code: 'br',
    name: 'Brasil',
    flag: '',
    chatCommands: ['!br', '!brasil', '!brazil'],
    primaryColor: '#009C3B',
    secondaryColor: '#FFDF00',
    catAccent: '#009C3B',
    accessory: 'straw_hat',
    laneIndex: 1
  },
  ar: {
    code: 'ar',
    name: 'Argentina',
    flag: '',
    chatCommands: ['!ar', '!argentina', '!arg'],
    primaryColor: '#74ACDF',
    secondaryColor: '#FFFFFF',
    catAccent: '#74ACDF',
    accessory: 'scarf',
    laneIndex: 2
  },
  pe: {
    code: 'pe',
    name: 'Peru',
    flag: '',
    chatCommands: ['!pe', '!peru'],
    primaryColor: '#D91023',
    secondaryColor: '#FFFFFF',
    catAccent: '#D91023',
    accessory: 'chullo',
    laneIndex: 3
  },
  cl: {
    code: 'cl',
    name: 'Chile',
    flag: '',
    chatCommands: ['!cl', '!chile'],
    primaryColor: '#D52B1E',
    secondaryColor: '#003087',
    catAccent: '#003087',
    accessory: 'huaso_hat',
    laneIndex: 4
  },
  us: {
    code: 'us',
    name: 'EUA',
    flag: '',
    chatCommands: ['!us', '!usa', '!eua', '!america'],
    primaryColor: '#B22234',
    secondaryColor: '#3C3B6E',
    catAccent: '#B22234',
    accessory: 'cap',
    laneIndex: 5
  },
  co: {
    code: 'co',
    name: 'Colômbia',
    flag: '',
    chatCommands: ['!co', '!colombia', '!col'],
    primaryColor: '#FCD116',
    secondaryColor: '#003893',
    catAccent: '#CE1126',
    accessory: 'vueltiao',
    laneIndex: 6
  },
  ve: {
    code: 've',
    name: 'Venezuela',
    flag: '',
    chatCommands: ['!ve', '!venezuela', '!ven'],
    primaryColor: '#CF142B',
    secondaryColor: '#00247D',
    catAccent: '#CF142B',
    accessory: 'llano_hat',
    laneIndex: 7
  },
  ca: {
    code: 'ca',
    name: 'Canadá',
    flag: '',
    chatCommands: ['!ca', '!canada', '!can'],
    primaryColor: '#FF0000',
    secondaryColor: '#FFFFFF',
    catAccent: '#FF0000',
    accessory: 'toque',
    laneIndex: 8
  },
  es: {
    code: 'es',
    name: 'Espanha',
    flag: '',
    chatCommands: ['!es', '!espanha', '!spain', '!esp'],
    primaryColor: '#AA151B',
    secondaryColor: '#F1BF00',
    catAccent: '#AA151B',
    accessory: 'flamenco',
    laneIndex: 9
  }
};

function getCountryByCommand(text) {
  const lower = String(text || '').toLowerCase().trim();

  for (const country of Object.values(COUNTRIES)) {
    if (country.chatCommands.includes(lower)) {
      return country.code;
    }
  }

  return null;
}

const COUNTRIES_ORDERED = Object.values(COUNTRIES).sort(
  (a, b) => a.laneIndex - b.laneIndex
);

module.exports = { COUNTRIES, COUNTRIES_ORDERED, getCountryByCommand };
