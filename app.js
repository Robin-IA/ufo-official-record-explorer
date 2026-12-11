/* Filters for sources.html, kept in the address so a filtered list can be linked. */
(function () {
  "use strict";
  var form = document.getElementById("filters");
  if (!form) return;
  var rows = Array.prototype.slice.call(document.querySelectorAll("table.sources tbody tr"));
  var boxes = Array.prototype.slice.call(form.querySelectorAll("input[name=tag]"));
  var ch = document.getElementById("chapter");
  var q = document.getElementById("fq");
  var shown = document.getElementById("shown");
  var p = new URLSearchParams(location.search);
  if (p.get("tag")) { var want = p.get("tag").split(","); boxes.forEach(function (b) { b.checked = want.indexOf(b.value) >= 0; }); }
  if (p.get("chapter")) ch.value = p.get("chapter");
  if (p.get("q")) q.value = p.get("q");
  function apply() {
    var tags = boxes.filter(function (b) { return b.checked; }).map(function (b) { return b.value; });
    var word = q.value.trim().toLowerCase();
    var n = 0;
    rows.forEach(function (r) {
      var ok = tags.indexOf(r.dataset.tag) >= 0 && (!ch.value || r.dataset.chapter.split(",").indexOf(ch.value) >= 0) &&
        (!word || r.textContent.toLowerCase().indexOf(word) >= 0);
      r.hidden = !ok;
      if (ok) n++;
    });
    shown.textContent = n === rows.length ? "Showing all " + n + " sources." : "Showing " + n + " of " + rows.length + " sources.";
    var np = new URLSearchParams();
    if (tags.length !== boxes.length) np.set("tag", tags.join(","));
    if (ch.value) np.set("chapter", ch.value);
    if (word) np.set("q", q.value.trim());
    history.replaceState(null, "", location.pathname + (np.toString() ? "?" + np.toString() : ""));
  }
  form.addEventListener("input", apply);
  form.addEventListener("submit", function (e) { e.preventDefault(); apply(); });
  apply();
})();
