(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  return {
    name: 'friend', look: 'v2',
    body: { height: 1.68, weight: 0.22, head: 1.34, legs: 0.92 },
    motion: { weight: 0.4, energy: 0.5, age: 'adult' },
    skin: '#e9e3d5',
    stick: { body: 'oval', eyeStyle: 'dots', fill: '#e9e3d5', ink: '#090d15', limbs: '#090d15', line: 1.8, outline: 2 },
    face: { smile: 0.1 },
    hair: { style: 'short', color: '#30323a' },
    wear: {
      top: { color: '#454c58', sleeves: 1.2, length: 0.55 },
      legs: { type: 'trousers', color: '#202633', length: 1.9 }
    },
    shoes: { style: 'plain', color: '#090d15' }
  };
});
