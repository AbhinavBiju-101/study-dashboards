/* Shared helpers: safe localStorage, read-marks, dashboard behaviour. */
(function () {
  var KEY_READ = "bahum101.read";
  var KEY_ACC = "bahum101.acc";
  var KEY_EXTRA = "bahum101.hideExtra";

  var store = {
    get: function (k, d) {
      try { var v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; }
    },
    set: function (k, v) {
      try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* private mode */ }
    }
  };
  window.bahumStore = store;
  window.bahumKeys = { read: KEY_READ, acc: KEY_ACC };

  /* ---- notes pages: "mark as read" button on every subtopic heading ---- */
  document.querySelectorAll(".notes h3[id]").forEach(function (h) {
    var read = store.get(KEY_READ, {});
    var b = document.createElement("button");
    b.type = "button"; b.className = "rd";
    function paint() {
      var on = !!store.get(KEY_READ, {})[h.id];
      b.textContent = on ? "✓ Read" : "Mark as read";
      h.classList.toggle("read", on);
    }
    b.addEventListener("click", function () {
      var r = store.get(KEY_READ, {});
      if (r[h.id]) delete r[h.id]; else r[h.id] = 1;
      store.set(KEY_READ, r); paint();
    });
    h.appendChild(b); paint();
  });

  /* ---- dashboard ---- */
  var tree = document.querySelector("[data-dash]");
  if (tree) {
    var read = store.get(KEY_READ, {});
    var acc = store.get(KEY_ACC, {});
    var nRead = 0, nSubs = 0;
    tree.querySelectorAll("li[data-sub]").forEach(function (li) {
      nSubs++;
      var id = li.getAttribute("data-sub");
      if (read[id]) { nRead++; li.classList.add("done"); }
      var a = acc[id];
      var slot = li.querySelector(".acc");
      if (a && a.t && slot) {
        var pc = Math.round(100 * a.c / a.t);
        slot.textContent = pc + "% (" + a.c + "/" + a.t + ")";
        slot.className = "chip acc " + (pc >= 70 ? "ok" : "warn");
      }
    });
    var sr = document.getElementById("stat-read");
    if (sr) sr.textContent = nSubs ? Math.round(100 * nRead / nSubs) + "%" : "0%";
    var tc = 0, tt = 0;
    Object.keys(acc).forEach(function (k) { tc += acc[k].c; tt += acc[k].t; });
    var sa = document.getElementById("stat-acc");
    if (sa) sa.textContent = tt ? Math.round(100 * tc / tt) + "%" : "–";

    function setOpen(topic, open) {
      var btn = topic.querySelector(".chev");
      var list = topic.querySelector(".subs");
      if (!btn || !list) return;
      list.hidden = !open;
      btn.setAttribute("aria-expanded", open ? "true" : "false");
      btn.textContent = open ? "▾" : "▸";
      var lbl = topic.querySelector(".chevlbl");
      if (lbl) lbl.textContent = open ? "Hide subtopics" : "Show subtopics";
    }
    tree.querySelectorAll(".topic").forEach(function (t) {
      setOpen(t, false);
      t.querySelectorAll(".chev, .chevlbl").forEach(function (b) {
        b.addEventListener("click", function () {
          setOpen(t, t.querySelector(".subs").hidden);
        });
      });
    });
    function all(open) {
      tree.querySelectorAll("details.modcard").forEach(function (d) { d.open = true; });
      tree.querySelectorAll(".topic").forEach(function (t) { setOpen(t, open); });
    }
    var ea = document.getElementById("expand-all");
    var ca = document.getElementById("collapse-all");
    if (ea) ea.addEventListener("click", function () { all(true); });
    if (ca) ca.addEventListener("click", function () { all(false); });

    var ex = document.getElementById("toggle-extra");
    if (ex) {
      ex.checked = !store.get(KEY_EXTRA, false);
      var apply = function () {
        document.body.classList.toggle("hide-extra", !ex.checked);
        store.set(KEY_EXTRA, !ex.checked);
      };
      ex.addEventListener("change", apply); apply();
    }
  }
})();
