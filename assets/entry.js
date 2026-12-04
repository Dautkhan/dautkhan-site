// Root page: send the visitor to the right language (FR-11, AC-03).
// Order: saved choice -> browser language -> Kazakh. The page also shows
// plain links, so it still works if this script does not run.
(function () {
  var supported = ['kk', 'ru', 'en'];
  var lang = null;

  try { lang = localStorage.getItem('lang'); } catch (e) { /* storage blocked */ }

  if (supported.indexOf(lang) === -1) {
    lang = null;
    var prefs = navigator.languages || [navigator.language || ''];
    for (var i = 0; i < prefs.length && !lang; i++) {
      var code = String(prefs[i]).slice(0, 2).toLowerCase();
      if (supported.indexOf(code) !== -1) { lang = code; }
    }
  }

  window.location.replace((lang || 'kk') + '/index.html');
})();
