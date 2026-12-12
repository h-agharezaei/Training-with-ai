/* Landing page: show study-plan progress saved by assets/progress.js, if any. */
(function () {
  "use strict";
  const box = document.getElementById("home-progress");
  if (!box) return;
  let state = {};
  try { state = JSON.parse(localStorage.getItem("training-with-ai:study-plan:v1")) || {}; } catch { return; }
  const done = Object.keys(state).length;
  if (!done) return;
  const fa = (n) => String(n).replace(/\d/g, (d) => "۰۱۲۳۴۵۶۷۸۹"[d]);
  box.textContent = `تا اینجا ${fa(done)} کار را تیک زده‌ای — ادامه بده ←`;
  box.hidden = false;
})();
