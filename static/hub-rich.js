/* HubRich.html(text): safe HTML for question text. Keeps line breaks, turns ```fenced``` blocks, indented / code-looking
   runs of lines and `inline code` into monospace blocks. Everything else is escaped plain text. */
(function (w) {
  'use strict';
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  var STRONG = /^\s*(#\s*include|#\s*define|import\s+\w|from\s+\w+\s+import|def\s+\w+\s*\(|class\s+\w+|public\s+(static|class)|using\s+namespace|int\s+main\s*\(|void\s+\w+\s*\(|System\.out|printf\s*\(|scanf\s*\(|cout\s*<<|cin\s*>>|print\s*\(|return\b.*;|for\s*\(.*\)|while\s*\(.*\)|if\s*\(.*\)|else\s*\{?|\}\s*else|do\s*\{|switch\s*\()/;
  function codeish(l) { return /^(\t| {2,})\S/.test(l) || STRONG.test(l) || /[;{}]\s*$/.test(l) || /^\s*[{}]\s*$/.test(l) || /^\s*(int|char|float|double|long|short|string|String|bool|var|let|const|auto)\s+[\w\[\]*]+\s*(=|;|\()/.test(l) || /^\s*[\w.\[\]]+\s*(\+\+|--|[+\-*\/%]?=)\s*[^=].*;?\s*$/.test(l) && /[;=]/.test(l) && /^\s*[A-Za-z_]/.test(l) && !/[.?!]\s*$/.test(l) && l.trim().split(/\s+/).length < 9; }
  function inline(t) { return esc(t).replace(/`([^`\n]+)`/g, '<code>$1</code>'); }
  function prose(t) { return inline(t).replace(/\n/g, '<br>'); }
  function block(lines) {
    var ind = Math.min.apply(null, lines.filter(function (l) { return l.trim(); }).map(function (l) { return l.match(/^[ \t]*/)[0].length; }).concat([99]));
    return '<pre class="rich-code"><code>' + esc(lines.map(function (l) { return l.slice(ind === 99 ? 0 : ind); }).join('\n')) + '</code></pre>';
  }
  function html(text) {
    var t = String(text == null ? '' : text).replace(/\r\n?/g, '\n'), out = '', re = /```[a-zA-Z0-9+#_-]*\n?([\s\S]*?)```/g, last = 0, m;
    while ((m = re.exec(t))) { out += plain(t.slice(last, m.index).replace(/^\n/, '').replace(/\n$/, '')) + block(m[1].replace(/\n$/, '').split('\n')); last = re.lastIndex; }
    return out + plain(t.slice(last).replace(/^\n/, ''));
  }
  function plain(t) {
    if (!t) return '';
    if (t.indexOf('\n') < 0) return prose(t);
    var lines = t.split('\n'), out = '', buf = [], code = [], k, i = 0;
    function flushP() { if (buf.length) { out += '<span class="rich-p">' + prose(buf.join('\n')) + '</span>'; buf = []; } }
    function flushC() { while (code.length && !code[code.length - 1].trim()) code.pop(); if (code.length) { if (code.filter(function (l) { return l.trim(); }).length >= 2 || STRONG.test(code[0])) { flushP(); out += block(code); } else buf = buf.concat(code); code = []; } }
    for (; i < lines.length; i++) {
      k = lines[i];
      if (codeish(k) || (code.length && !k.trim())) code.push(k); else { flushC(); buf.push(k); }
    }
    flushC(); flushP(); return out;
  }
  w.HubRich = { html: html, esc: esc };
})(window);
