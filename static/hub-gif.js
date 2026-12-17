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

  /* ---------- LZW + GIF89a writer ---------- */
  function lzw(idx, minCode) {
    var clear = 1 << minCode, eoi = clear + 1, out = [], cur = 0, nb = 0, size = minCode + 1, next = eoi + 1, dict = new Map(), buf = [];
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
  function encode(frames, W, H, delayCs) {
    var samples = [], step = 11;
    [0, frames.length >> 1].forEach(function (fi) { var d = frames[fi]; for (var i = 0; i < d.length; i += 4 * step) samples.push([d[i], d[i + 1], d[i + 2]]); });
    var pal = palette(samples, 255); while (pal.length < 256) pal.push([0, 0, 0]);
    var cache = new Int16Array(32768).fill(-1);
    function near(r, g, b) {
      var key = (r >> 3) << 10 | (g >> 3) << 5 | (b >> 3), c = cache[key]; if (c >= 0) return c;
      var bd = 1e9, bi = 0; for (var i = 0; i < 255; i++) { var p = pal[i], dr = p[0] - r, dg = p[1] - g, db = p[2] - b, d = dr * dr + dg * dg + db * db; if (d < bd) { bd = d; bi = i; } }
      return (cache[key] = bi);
    }
    var o = [71, 73, 70, 56, 57, 97, W & 255, W >> 8, H & 255, H >> 8, 0xF7, 0, 0];
    pal.forEach(function (p) { o.push(p[0], p[1], p[2]); });
    o.push(0x21, 0xFF, 11); 'NETSCAPE2.0'.split('').forEach(function (c) { o.push(c.charCodeAt(0)); }); o.push(3, 1, 0, 0, 0);
    frames.forEach(function (d) {
      var idx = new Uint8Array(W * H);
      for (var i = 0, j = 0; j < idx.length; i += 4, j++) idx[j] = near(d[i], d[i + 1], d[i + 2]);
      o.push(0x21, 0xF9, 4, 0, delayCs & 255, delayCs >> 8, 0, 0, 0x2C, 0, 0, 0, 0, W & 255, W >> 8, H & 255, H >> 8, 0);
      var z = lzw(idx, 8); for (var k = 0; k < z.length; k++) o.push(z[k]);
    });
    o.push(0x3B); return new Blob([new Uint8Array(o)], { type: 'image/gif' });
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
    return new XMLSerializer().serializeToString(clone);
  }
  function load(svg) {
    return new Promise(function (res, rej) { var im = new Image(); im.onload = function () { res(im); }; im.onerror = function () { rej(new Error('frame')); }; im.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg); });
  }
  /* live: the on-screen card <svg>. opts: {width, fps, secs, progress(fraction)} → Promise<Blob> */
  function record(live, opts) {
    opts = opts || {};
    var W = opts.width || 600, fps = opts.fps || 14, secs = opts.secs || 3.6, n = Math.round(fps * secs);
    var vb = live.viewBox.baseVal, H = Math.round(W * vb.height / vb.width);
    var anims = live.getAnimations ? live.getAnimations({ subtree: true }) : [];
    anims.forEach(function (a) { a.pause(); });
    var cv = document.createElement('canvas'); cv.width = W; cv.height = H; var cx = cv.getContext('2d', { willReadFrequently: true }), frames = [], i = 0;
    function done() { anims.forEach(function (a) { try { a.play(); } catch (e) {} }); }
    function next() {
      if (i >= n) { var blob = encode(frames, W, H, Math.round(100 / fps)); done(); return blob; }
      var t = i * 1000 / fps;
      anims.forEach(function (a) { try { a.currentTime = t; } catch (e) {} });
      return load(bake(live, anims)).then(function (im) {
        cx.drawImage(im, 0, 0, W, H); frames.push(cx.getImageData(0, 0, W, H).data); i++;
        if (opts.progress) opts.progress(i / n * .85);
        return new Promise(function (r) { setTimeout(r, 0); }).then(next);
      });
    }
    return Promise.resolve().then(next).then(function (b) { if (opts.progress) opts.progress(1); return b; }, function (e) { done(); throw e; });
  }
  w.HubGif = { record: record, encode: encode };
})(window);
