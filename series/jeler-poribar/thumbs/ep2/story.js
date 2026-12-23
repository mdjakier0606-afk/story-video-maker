const STORY = {
  lang: 'bn', seed: 90211, mark: '',
  cast: {
    tutul: { sex: 'm', age: 'child', top: 'tee', topCol: '#f2c23b', low: 'shorts', lowCol: '#4f5a7a', hair: 'curly', skin: '#a96c45', shape: 'round' },
    haroon: { sex: 'm', top: 'vest', topCol: '#ece6d6', low: 'lungi', lowCol: '#4a6f9a', pattern: 'check', scarf: '#c9473f', beard: '#2b2220', skin: '#9c6239', shape: 'square', build: 'thin', hair: 'short' },
  },
  music: [{ row: 1, mood: 'tense' }],
  rows: [
    { say: 'ঝড়ের রাত', set: 'river', time: 'night', place: 'ghat', look: { boat: false }, cam: { x: 130, y: -290, z: 1.9 }, by: 'tutul',
      people: [{ who: 'tutul', x: -140, y: 0, face: 1, act: 'up', item: 'lamp', mood: 'cry', tears: true, lookAt: [1, -.2] }],
      props: [{ p: 'boat', x: 330, y: -200, s: .22, roof: false }, { p: 'farLight', x: 330, y: -235, s: .5 }, { p: 'storm', x: 0, y: 0, front: true, tint: .1, n: 260, wind: 30 }] },
  ],
};
