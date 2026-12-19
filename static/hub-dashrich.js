/* Inside subject dashboards: show code blocks in quiz questions/options (the dashboards set these with textContent). */
(function (w) {
  'use strict';
  if (!w.HubRich) return;
  var css = document.createElement('style');
  css.textContent = '.rich-code{font:.86rem/1.5 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;background:#1f2430;color:#e8ecf4;border-radius:8px;padding:10px 14px;margin:8px 0;overflow-x:auto;white-space:pre;tab-size:4;text-align:left}.rich-code code{font:inherit;background:none;color:inherit;padding:0}.qtext code,.opt code{font:.9em ui-monospace,Menlo,Consolas,monospace;background:rgba(120,120,120,.18);border-radius:4px;padding:0 4px}.opt .rich-code{margin:2px 0;font-size:.8rem}.rich-p{display:block}.qtext{white-space:normal!important}';
  document.head.appendChild(css);
  var busy = false, SEL = '#qtext, .qtext, .opt';
  function needs(t) { return /\n|`|^\s*(#\s*include|int\s+main)/.test(t); }
  function fix(root) {
    if (busy) return; busy = true;
    try {
      [].forEach.call((root.querySelectorAll ? root : document).querySelectorAll(SEL), function (n) {
        if (n.dataset.rich === n.textContent || n.querySelector('.rich-code')) return;
        var t = n.textContent; if (!needs(t)) { n.dataset.rich = t; return; }
        var m = n.classList.contains('opt') ? /^([A-F]\.\s)([\s\S]*)$/.exec(t) : null;
        n.innerHTML = m ? esc(m[1]) + HubRich.html(m[2]) : HubRich.html(t); n.dataset.rich = n.textContent;
      });
    } finally { busy = false; }
  }
  function esc(s) { return HubRich.esc(s); }
  var mo = new MutationObserver(function () { fix(document); });
  function boot() { fix(document); mo.observe(document.body, { childList: true, subtree: true, characterData: true }); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})(window);
