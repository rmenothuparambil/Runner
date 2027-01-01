(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  return {
    name: 'friend', extends: 'firstdrug',
    wear: { top: { color: '#454c58' } }
  };
});
