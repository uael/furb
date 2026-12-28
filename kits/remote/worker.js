// What furb sends to this page while nobody has it open. iOS 18.4 and newer show it by themselves and give it here as e.notification.
let last = Promise.resolve()  // several come at once after a time with no network, and one that is not on the screen yet would be lost to the next
addEventListener("push", e => e.waitUntil(last = last.catch(() => 0).then(async () => {
  const { notification: it } = e.data ? e.data.json() : e
  for (const one of await registration.getNotifications()) it.data.open.includes(one.tag) || one.close()
  if (e.data) await registration.showNotification(it.title, it)
})))
addEventListener("notificationclick", e => { e.notification.close(); e.waitUntil(clients.openWindow(e.notification.data.to)) })
