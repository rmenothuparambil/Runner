(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  return {
    name: 'firstdrug', look: 'v2',
    body: { height: 1.72, weight: 0.18, head: 1.38, legs: 0.92, neck: 0.9 },
    motion: { weight: 0.35, energy: 0.45, age: 'adult' },
    skin: '#eee9dc',
    stick: {
      body: 'oval', eyeStyle: 'dots', fill: '#eee9dc',
      ink: '#090d15', limbs: '#090d15', faceLine: '#151923',
      line: 7, outline: 3, hands: 'round'
    },
    face: { smile: 0, brow: { tilt: 0.12, t: 7, c: '#171b24' } },
    hair: { style: 'bald', color: '#171b24' },
    wear: {
      top: { color: '#1c222d', sleeves: 1.35, length: 0.62, loose: 0.35, hood: true },
      legs: { type: 'trousers', color: '#111722', length: 1.9, wide: 0.12 }
    },
    shoes: { style: 'plain', color: '#090d15' }
  };
});
