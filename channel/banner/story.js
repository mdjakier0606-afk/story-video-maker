const STORY = {
  lang: 'bn', seed: 90211, mark: '',
  cast: {
    haroon: { sex: 'm', top: 'vest', topCol: '#ece6d6', low: 'lungi', lowCol: '#4a6f9a', pattern: 'check', scarf: '#c9473f', beard: '#2b2220', skin: '#9c6239', shape: 'square', build: 'thin', hair: 'short' },
    amena: { sex: 'f', top: 'saree', topCol: '#3d6fb0', trim: '#f0c64a', hair: 'bun', skin: '#c98d62', shape: 'oval' },
    minu: { sex: 'f', age: 'teen', top: 'kameez', topCol: '#d64b5a', low: 'salwar', lowCol: '#3f9a6a', hair: 'braid', skin: '#b97a52', shape: 'heart' },
    tutul: { sex: 'm', age: 'child', top: 'tee', topCol: '#f2c23b', low: 'shorts', lowCol: '#4f5a7a', hair: 'curly', skin: '#a96c45', shape: 'round' },
    dadi: { sex: 'f', age: 'old', top: 'saree', topCol: '#f1efe8', trim: '#9aa6b8', hair: 'bun', hairCol: '#e9e6ee', glasses: 'round', skin: '#b47b55', shape: 'long' },
    dada: { sex: 'm', top: 'kurta', topCol: '#d9cfb4', low: 'lungi', lowCol: '#6b7f5a', cover: 'cap', coverCol: '#f3f0e6', beard: '#3a2b24', skin: '#8f5a37', shape: 'long', build: 'thin' },
    youngDadi: { sex: 'f', top: 'saree', topCol: '#c9475d', trim: '#f2c14e', hair: 'bun', skin: '#b47b55', shape: 'long' },
    nb1: { sex: 'm', top: 'shirt', topCol: '#7a9cc6', low: 'lungi', lowCol: '#8a5a7a' },
    nb2: { sex: 'm', age: 'old', top: 'kurta', topCol: '#e3d9c0', beard: '#ddd', cover: 'cap' },
    nb3: { sex: 'f', top: 'saree', topCol: '#7fae5a', hair: 'bun' },
  },
  music: [{ row: 1, mood: 'warm' }],
  rows: [
    { say: 'গল্পের গাঁও', set: 'river', time: 'morning', place: 'ghat', look: { boat: false }, cam: { x: 0, y: -250, z: 0.62 }, outdoors: true,
      people: [{ who: 'amena', x: -990, face: 1, mood: 'happy' }, { who: 'haroon', x: -790, face: 1, mood: 'happy', act: 'wave' }, { who: 'minu', x: 770, face: -1, mood: 'happy' }, { who: 'tutul', x: 930, face: -1, mood: 'laugh', act: 'wave' }, { who: 'dadi', x: 1090, face: -1, mood: 'happy' }],
      props: [{ p: 'tree', x: -1700, y: -10 }, { p: 'tree', x: 1700, y: -10 }, { p: 'boat', x: -1380, y: -175, s: .55, roof: true }, { p: 'boat', x: 1420, y: -178, s: .5, roof: false }] },
  ],
};
