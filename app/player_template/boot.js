/* Head 早期套用（防閃爍）：同步讀取快取，載入後由 IndexedDB 校正 */
(function () {
  var pref = 'auto';
  var subPref = 'auto';
  var palette = 'riso-orange';
  var bgTheme = 'ambient';
  try {
    var sp = new URLSearchParams(location.search);
    var q = sp.get('theme');
    var saved = localStorage.getItem('hustle-orange-theme');
    if (q === 'auto' || q === 'light' || q === 'dark') pref = q;
    else if (saved === 'auto' || saved === 'light' || saved === 'dark') pref = saved;

    var sq = sp.get('subtheme');
    var sSaved = localStorage.getItem('hustle-orange-subtheme');
    if (sq === 'dark' || sq === 'light' || sq === 'auto') subPref = sq;
    else if (sSaved === 'dark' || sSaved === 'light' || sSaved === 'auto') subPref = sSaved;

    var pq = sp.get('palette');
    var pSaved = localStorage.getItem('hustle-orange-palette');
    if (pq) palette = pq;
    else if (pSaved) palette = pSaved;

    var bq = sp.get('bgtheme');
    var bSaved = localStorage.getItem('hustle-orange-bgtheme');
    if (bq) bgTheme = bq;
    else if (bSaved) bgTheme = bSaved;
  } catch (e) {}
  var dark = pref === 'dark' || (pref === 'auto' && window.matchMedia('(prefers-color-scheme: dark)').matches);
  var resolvedSub = (subPref === 'dark' || subPref === 'light') ? subPref : (dark ? 'dark' : 'light');
  document.documentElement.dataset.theme = pref;
  document.documentElement.dataset.mode = dark ? 'dark' : 'light';
  document.documentElement.dataset.subtheme = resolvedSub;
  document.documentElement.dataset.palette = palette;
  document.documentElement.dataset.bgtheme = bgTheme;
  document.documentElement.style.colorScheme = dark ? 'dark' : 'light';
})();
