/* HubGif: records the (animated) profile card as a looping GIF, entirely in the browser.
   The live card SVG is stepped through its CSS animations; each step is baked into a plain SVG, drawn on a canvas and encoded. */
(function (w) {
  'use strict';
  if (w.HubGif) return;

  /* ---------- colour quantiser (median cut) ---------- */
  function palette(samples, n) {
    var boxes = [samples.slice()];
    while (boxes.length < n) {
      var bi = -1, best = 0, ch = 0, i;
      boxes.forEach(function (b, k) {
        if (b.length < 2) return;
        var mn = [255, 255, 255], mx = [0, 0, 0];
        b.forEach(function (p) { for (var c = 0; c < 3; c++) { if (p[c] < mn[c]) mn[c] = p[c]; if (p[c] > mx[c]) mx[c] = p[c]; } });
        for (var c = 0; c < 3; c++) { var r = (mx[c] - mn[c]); if (r > best) { best = r; bi = k; ch = c; } }
      });
      if (bi < 0) break;
      var b = boxes[bi]; b.sort(function (p, q) { return p[ch] - q[ch]; });
      var mid = b.length >> 1; boxes.splice(bi, 1, b.slice(0, mid), b.slice(mid));
    }
    return boxes.map(function (b) {
      var s = [0, 0, 0]; b.forEach(function (p) { s[0] += p[0]; s[1] += p[1]; s[2] += p[2]; });
      var L = Math.max(1, b.length); return [Math.round(s[0] / L), Math.round(s[1] / L), Math.round(s[2] / L)];
    });
  }

  /* ---------- LZW ---------- */
  function lzw(idx, minCode) {
    var clear = 1 << minCode, eoi = clear + 1, cur = 0, nb = 0, size = minCode + 1, next = eoi + 1, dict = new Map(), buf = [];
    function put(code) { cur |= code << nb; nb += size; while (nb >= 8) { buf.push(cur & 255); cur >>= 8; nb -= 8; } }
    put(clear);
    var pre = idx[0];
    for (var i = 1; i < idx.length; i++) {
      var k = idx[i], key = pre * 256 + k, hit = dict.get(key);
      if (hit !== undefined) { pre = hit; continue; }
      put(pre);
      if (next < 4096) { dict.set(key, next++); if (next > (1 << size) && size < 12) size++; }
      else { put(clear); dict.clear(); next = eoi + 1; size = minCode + 1; }
      pre = k;
    }
    put(pre); put(eoi); if (nb > 0) buf.push(cur & 255);
    var blocks = [minCode];
    for (var j = 0; j < buf.length; j += 255) { var n = Math.min(255, buf.length - j); blocks.push(n); for (var q = 0; q < n; q++) blocks.push(buf[j + q]); }
    blocks.push(0); return blocks;
  }
  var BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
  /* one shared 255-colour palette for the whole animation + ordered dithering keeps gradients smooth */
  function makeQuant(sampleFrames) {
    var samples = [], step = 5;
    sampleFrames.forEach(function (d) { for (var i = 0; i < d.length; i += 4 * step) samples.push([d[i], d[i + 1], d[i + 2]]); });
    var pal = palette(samples, 255); while (pal.length < 256) pal.push([0, 0, 0]);
    var cache = new Int16Array(262144).fill(-1);
    function near(r, g, b) {
      var key = (r >> 2) << 12 | (g >> 2) << 6 | (b >> 2), c = cache[key]; if (c >= 0) return c;
      var bd = 1e9, bi = 0; for (var i = 0; i < 255; i++) { var p = pal[i], dr = p[0] - r, dg = p[1] - g, db = p[2] - b, d = dr * dr + dg * dg + db * db; if (d < bd) { bd = d; bi = i; } }
      return (cache[key] = bi);
    }
    return { pal: pal, index: function (d, W, H) {
      var idx = new Uint8Array(W * H), j = 0, x, y, t, r, g, b;
      for (y = 0; y < H; y++) for (x = 0; x < W; x++, j++) {
        t = (BAYER[(y & 3) << 2 | (x & 3)] - 7.5) * .8; var o = j * 4;
        r = d[o] + t; g = d[o + 1] + t; b = d[o + 2] + t;
        idx[j] = near(r < 0 ? 0 : r > 255 ? 255 : r | 0, g < 0 ? 0 : g > 255 ? 255 : g | 0, b < 0 ? 0 : b > 255 ? 255 : b | 0);
      }
      return idx;
    } };
  }
  function gifHeader(W, H, pal) {
    var o = [71, 73, 70, 56, 57, 97, W & 255, W >> 8, H & 255, H >> 8, 0xF7, 0, 0];
    pal.forEach(function (p) { o.push(p[0], p[1], p[2]); });
    o.push(0x21, 0xFF, 11); 'NETSCAPE2.0'.split('').forEach(function (c) { o.push(c.charCodeAt(0)); }); o.push(3, 1, 0, 0, 0);
    return o;
  }
  function gifFrame(out, idx, W, H, delayCs) {
    out.push(0x21, 0xF9, 4, 0, delayCs & 255, delayCs >> 8, 0, 0, 0x2C, 0, 0, 0, 0, W & 255, W >> 8, H & 255, H >> 8, 0);
    var z = lzw(idx, 8); for (var k = 0; k < z.length; k++) out.push(z[k]);
  }

  /* ---------- bake one animation step of a live SVG into static markup ---------- */
  var PROPS = ['transform', 'transformOrigin', 'transformBox', 'opacity', 'fillOpacity', 'strokeOpacity', 'visibility'];
  function bake(live, anims) {
    var clone = live.cloneNode(true), a = live.querySelectorAll('*'), b = clone.querySelectorAll('*'), seen = new Set(anims.map(function (x) { return x.effect && x.effect.target; }));
    for (var i = 0; i < a.length; i++) {
      if (!seen.has(a[i])) continue;
      var cs = getComputedStyle(a[i]);
      PROPS.forEach(function (p) { var v = cs[p]; if (v && v !== 'none') b[i].style[p] = v; });
      b[i].style.animation = 'none';
    }
    clone.removeAttribute('class'); clone.setAttribute('xmlns', 'http://www.w3.org/2000/svg');
    return clone;
  }
  /* keep only the top-level layers wanted (defs always stay) */
  function only(clone, want, size) {
    Array.prototype.slice.call(clone.children).forEach(function (c) {
      if (c.tagName.toLowerCase() === 'defs') return;
      if (!want(c.getAttribute('data-layer') || '')) c.remove();
    });
    if (size) { clone.setAttribute('width', size[0]); clone.setAttribute('height', size[1]); }
    return new XMLSerializer().serializeToString(clone);
  }
  function load(svg) {
    return new Promise(function (res, rej) { var im = new Image(); im.onload = function () { res(im); }; im.onerror = function () { rej(new Error('frame')); }; im.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg); });
  }
  var tick = function () { return new Promise(function (r) { setTimeout(r, 0); }); };

  /* The card is drawn in separate layers: still background, a slow low-resolution pattern layer (only if the pattern moves),
     the still foreground, and a full-quality animated layer (character + league badges). They are composited per frame. */
  function record(live, opts) {
    opts = opts || {};
    var W = opts.width || 840, fps = opts.fps || 14, secs = opts.secs || 3.6, n = Math.round(fps * secs), patEvery = 2;
    var vb = live.viewBox.baseVal, H = Math.round(W * vb.height / vb.width), pw = Math.round(W / 2), ph = Math.round(H / 2);
    var anims = live.getAnimations ? live.getAnimations({ subtree: true }) : [];
    var hasPat = anims.some(function (a) { var t = a.effect && a.effect.target; return t && t.closest && t.closest('[data-layer=pat]'); });
    anims.forEach(function (a) { a.pause(); });
    function at(t) { anims.forEach(function (a) { try { a.currentTime = t; } catch (e) {} }); }
    function done() { anims.forEach(function (a) { try { a.play(); } catch (e) {} }); }
    var cv = document.createElement('canvas'); cv.width = W; cv.height = H; var cx = cv.getContext('2d', { willReadFrequently: true });
    cx.imageSmoothingQuality = 'high';
    var L = {}, patF = [], step = 0, total = n + (hasPat ? Math.ceil(n / patEvery) : 0) + 3, count = 0;
    function prog() { count++; if (opts.progress) opts.progress(Math.min(.95, count / total)); }

    function compose(i) {
      cx.clearRect(0, 0, W, H); cx.drawImage(L.bg, 0, 0, W, H);
      if (hasPat) cx.drawImage(patF[Math.floor(i / patEvery)], 0, 0, W, H);
      cx.drawImage(L.above, 0, 0, W, H);
      return load(only(bake(live, anims), function (l) { return l === 'fg'; }, [W, H])).then(function (im) { cx.drawImage(im, 0, 0, W, H); prog(); return cx.getImageData(0, 0, W, H).data; });
    }
    function chain(items, fn) { return items.reduce(function (p, x) { return p.then(function () { return fn(x); }).then(tick); }, Promise.resolve()); }

    at(0);
    var sizeFull = [W, H];
    return Promise.all([load(only(bake(live, anims), function (l) { return l === 'bg' || (!hasPat && l === 'pat'); }, sizeFull)), load(only(bake(live, anims), function (l) { return l === ''; }, sizeFull))]).then(function (r) {
      L.bg = r[0]; L.above = r[1];
      var idxs = []; for (var k = 0; k < Math.ceil(n / patEvery); k++) idxs.push(k);
      return hasPat ? chain(idxs, function (k) { at(k * patEvery * 1000 / fps); return load(only(bake(live, anims), function (l) { return l === 'pat'; }, [pw, ph])).then(function (im) { patF[k] = im; prog(); }); }) : null;
    }).then(function () {
      var picks = [0, Math.floor(n / 3), Math.floor(2 * n / 3)], samp = [];
      return chain(picks, function (i) { at(i * 1000 / fps); return compose(i).then(function (d) { samp.push(new Uint8ClampedArray(d)); }); }).then(function () { return makeQuant(samp); });
    }).then(function (q) {
      var out = gifHeader(W, H, q.pal), idxs = []; for (var i = 0; i < n; i++) idxs.push(i);
      return chain(idxs, function (i) { at(i * 1000 / fps); return compose(i).then(function (d) { gifFrame(out, q.index(d, W, H), W, H, Math.round(100 / fps)); }); }).then(function () { out.push(0x3B); return new Blob([new Uint8Array(out)], { type: 'image/gif' }); });
    }).then(function (b) { done(); if (opts.progress) opts.progress(1); return b; }, function (e) { done(); throw e; });
  }
  w.HubGif = { record: record };
})(window);
