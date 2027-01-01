// Search in the help, and the topic list closed on a small screen.
(function () {
  var box = document.querySelector('.topics'), input = box.querySelector('input');
  var results = box.querySelector('.results'), menu = box.querySelector('.menu'), index;
  if (matchMedia('(max-width: 800px)').matches) box.open = false;
  if (!input) return;
  function load() {
    return index || (index = fetch(input.dataset.index).then(function (r) { return r.json(); })
      .catch(function () { index = null; return []; }));
  }
  input.addEventListener('focus', load);
  input.addEventListener('input', function () {
    var asked = input.value.trim().toLowerCase();
    menu.hidden = !!asked; results.hidden = !asked;
    if (!asked) return;
    load().then(function (topics) {
      if (input.value.trim().toLowerCase() !== asked) return;
      var words = asked.split(/\s+/);
      var found = topics.filter(function (t) {
        var all = (t.t + ' ' + t.x).toLowerCase();
        return words.every(function (w) { return all.includes(w); });
      }).sort(function (a, b) { return b.t.toLowerCase().includes(asked) - a.t.toLowerCase().includes(asked); });
      results.replaceChildren.apply(results, found.map(function (t) {
        var li = document.createElement('li'), a = document.createElement('a'), s = document.createElement('small');
        var at = Math.max(0, t.x.toLowerCase().indexOf(asked) - 30);
        a.href = t.u; a.textContent = t.t;
        s.textContent = (at ? '…' : '') + t.x.slice(at, at + 90) + '…';
        a.append(s); li.append(a); return li;
      }));
      if (!found.length) { var li = document.createElement('li'); li.textContent = 'Nothing found'; results.append(li); }
    });
  });
})();
