/* Minimal service worker: lets the chat show notifications (also on phones) and focus the app when one is tapped. */
self.addEventListener('install', function () { self.skipWaiting(); });
self.addEventListener('activate', function (e) { e.waitUntil(self.clients.claim()); });
self.addEventListener('notificationclick', function (e) {
  e.notification.close();
  var url = (e.notification.data && e.notification.data.url) || '/social';
  e.waitUntil(self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(function (cl) {
    for (var i = 0; i < cl.length; i++) { if ('focus' in cl[i]) { cl[i].postMessage({ type: 'open-chat', who: e.notification.data && e.notification.data.who }); return cl[i].focus(); } }
    return self.clients.openWindow(url);
  }));
});
