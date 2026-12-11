/* Search the story passages, timeline and sources. Works on search.html;
   the home page form submits there. */
(function () {
  "use strict";
  var out = document.getElementById("results");
  if (!out) return;
  var input = document.getElementById("q");
  var params = new URLSearchParams(location.search);
  var q = (params.get("q") || "").trim();
  input.value = q;
  if (!q) return;
  function esc(s) { return s.replace(/[&<>"]/g, function (c) { return {"&": "&amp;", "<": "&lt;", ">": "&gt;", "\"": "&quot;"}[c]; }); }
  var words = q.toLowerCase().split(/\s+/).filter(Boolean);
  function hit(t) { t = t.toLowerCase(); return words.every(function (w) { return t.indexOf(w) >= 0; }); }
  function mark(t) {
    var s = esc(t);
    words.forEach(function (w) {
      var re = new RegExp("(" + w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + ")", "ig");
      s = s.replace(re, "<mark>$1</mark>");
    });
    return s;
  }
  function snippet(t) {
    var i = t.toLowerCase().indexOf(words[0]);
    var a = Math.max(0, i - 120), b = Math.min(t.length, i + 220);
    return (a > 0 ? "…" : "") + t.slice(a, b) + (b < t.length ? "…" : "");
  }
  Promise.all(["data/passages.json", "data/timeline.json", "data/sources.json"].map(function (u) {
    return fetch(u).then(function (r) { return r.json(); });
  })).then(function (d) {
    var p = d[0].filter(function (x) { return hit(x.text + " " + x.section); });
    var e = d[1].filter(function (x) { return hit(x.text + " " + x.date + " " + x.label); });
    var s = d[2].filter(function (x) { return hit(x.title + " " + x.short + " " + x.date); });
    var h = "<h2>" + (p.length + e.length + s.length) + " results for “" + esc(q) + "”</h2>";
    if (p.length) h += "<h3>In the story (" + p.length + ")</h3><ol>" + p.map(function (x) {
      return '<li><a href="' + x.page + "#" + x.id + '"><span class="res-section">File ' + x.chapter + " · " + esc(x.section) + "</span>" + mark(snippet(x.text)) + "</a></li>";
    }).join("") + "</ol>";
    if (e.length) h += "<h3>On the timeline (" + e.length + ")</h3><ol>" + e.map(function (x) {
      return '<li><a href="' + x.section + '"><span class="res-section">' + esc(x.date) + "</span>" + mark(x.text) + "</a></li>";
    }).join("") + "</ol>";
    if (s.length) h += "<h3>Sources (" + s.length + ")</h3><ol>" + s.map(function (x) {
      return '<li><span class="tag tag-' + x.tag.toLowerCase() + '">' + x.tag + '</span> <a href="' + esc(x.url) + '">' + mark(x.title) + "</a></li>";
    }).join("") + "</ol>";
    out.innerHTML = h;
  }).catch(function () { out.textContent = "Search could not load its data."; });
})();
