import AppKit
import SwiftUI
@preconcurrency import UserNotifications

@main struct FurbApp: App {
  @NSApplicationDelegateAdaptor private var stays: Stays
  @AppStorage("letters") private var letters = 14.0
  var body: some Scene {
    WindowGroup(for: Stood.self) { one in Opened(session: one.session).environment(\.letters, Letters(words: letters, code: letters - 1.5)).tint(.ember) } defaultValue: { Stood(session: UserDefaults.standard.string(forKey: "last") ?? "") }
      .defaultSize(width: 1180, height: 840).windowToolbarStyle(.unified).commands { Menus(letters: $letters) }
  }
}
/// A window and the session in it. Two of them can show the same one.
struct Stood: Codable, Hashable { var id = UUID(), session = "" }
/// One window with its own furb, which opens again where it stood.
struct Opened: View {
  @Binding var session: String
  @State private var page = Page()
  @State private var furb: Furb?
  var body: some View {
    SessionWindow().environment(page).background { Fronts(page: page) }.environment(\.openURL, OpenURLAction { to in if let name = to.press { page.says("click", name); return .handled }; return .systemAction })
      .onAppear { if furb == nil { opens() } }
      .onDisappear { furb?.ends(); furb = nil }
  }
  private func opens() {
    // One that never came, such as a session that is gone, opens as the last one in which somebody spoke.
    let one = Furb(page.ended != nil && page.head.id.isEmpty ? "" : session) { [page] acts in
      for act in acts { page.hears(act) }
      let asks = page.sessions.values.count { $0.it.how == "asks" }, badge = asks > 0 ? "\(asks)" : nil
      if NSApp.dockTile.badgeLabel != badge { NSApp.dockTile.badgeLabel = badge }
    }
    page.ended = nil
    furb = one
    page.sends = { one.says($0) }
    page.again = { opens() }
    page.calls = { Stays.tells($0, page) }
    page.closes = { [weak page] in page?.window?.close() }
    page.opened = { session = $0; UserDefaults.standard.set($0, forKey: "last") }
  }
}
/// What holds for all windows: the notices of the Mac, and the keys and buttons that belong to none of what stands in one.
final class Stays: NSObject, NSApplicationDelegate, UNUserNotificationCenterDelegate {
  static func tells(_ words: String, _ page: Page) {
    let note = UNMutableNotificationContent(), words = words.hasPrefix("furb ") ? String(words.dropFirst(5)) : words
    note.title = page.head.name; note.body = words.prefix(1).uppercased() + words.dropFirst(); note.sound = .default; note.threadIdentifier = page.head.id
    #if TRY
    return print("notice", note.title, "|", note.body)
    #endif
    let center = UNUserNotificationCenter.current(), one = UNNotificationRequest(identifier: page.head.id, content: note, trigger: nil)
    Task { if (try? await center.requestAuthorization(options: [.alert, .sound, .badge])) == true { try? await center.add(one) } }
  }
  /// A press on a notice brings the window of its session, or shows it in the one in front.
  nonisolated func userNotificationCenter(_ center: UNUserNotificationCenter, didReceive answer: UNNotificationResponse) async {
    let id = answer.notification.request.identifier
    await MainActor.run { Stays.shows(id) }
  }
  static func shows(_ id: String) {
    NSApp.activate()
    if let page = Page.all.allObjects.first(where: { $0.head.id == id }) { page.window?.makeKeyAndOrderFront(nil) } else { Page.front?.window?.makeKeyAndOrderFront(nil); Page.front?.says("click", "near \(id)") }
  }
  /// What he types while words are marked or the side has the keys goes to where he writes. The side buttons of a mouse go back and forward.
  private static var held: [NSEvent] = []
  static func leads(_ event: NSEvent) -> NSEvent? {
    guard let page = Page.front, event.window === page.window else { return event }
    if event.type == .otherMouseUp { if event.buttonNumber == 3 || event.buttonNumber == 4 { page.says("click", event.buttonNumber == 3 ? "back" : "ahead"); return nil }; return event }
    let holds = event.window?.firstResponder
    // A press in the list of the sessions chooses one, and what he types next is for it.
    if event.type == .leftMouseDown { DispatchQueue.main.async { if event.window?.firstResponder is NSTableView { page.takesKeys?() } }; return event }
    if page.holdsKeys, event.modifierFlags.isDisjoint(with: .command) { held.append(event); page.letsKeys = { let those = held; held = []; for one in those.reversed() { NSApp.postEvent(one, atStart: true) } }; return nil }
    if event.keyCode == 53, let pane = page.pane, holds is Paper || holds is NSWindow { page.says("leaves", pane.id); return nil }
    if holds is Paper || holds is NSWindow || holds is NSTableView, event.modifierFlags.isDisjoint(with: [.command, .control, .function]), let sign = event.characters?.unicodeScalars.first?.value, sign > 31, sign != 127, !(0xF700...0xF8FF).contains(sign) { page.takesKeys?() }
    return event
  }
  func applicationDidFinishLaunching(_ note: Notification) {
    signal(SIGPIPE, SIG_IGN)
    UNUserNotificationCenter.current().delegate = self
    NSEvent.addLocalMonitorForEvents(matching: [.keyDown, .otherMouseUp, .leftMouseDown]) { Stays.leads($0) }
    #if TRY
    Posed.begins()
    #endif
  }
  func applicationWillTerminate(_ note: Notification) { _ = Furb.last.wait(timeout: .now() + 2) }
  func applicationShouldTerminateAfterLastWindowClosed(_ app: NSApplication) -> Bool { false }
}
private struct Fronts: NSViewRepresentable {
  let page: Page
  func makeNSView(context: Context) -> Sees { let one = Sees(); one.page = page; return one }
  func updateNSView(_ view: Sees, context: Context) {}
  final class Sees: NSView {
    weak var page: Page?
    override func viewDidMoveToWindow() {
      guard let window else { return }
      Page.front = page; page?.window = window
      NotificationCenter.default.addObserver(self, selector: #selector(fronts), name: NSWindow.didBecomeKeyNotification, object: window)
      NotificationCenter.default.addObserver(self, selector: #selector(leaves), name: NSWindow.didResignKeyNotification, object: window)
      if window.isKeyWindow { fronts() }
    }
    @objc func fronts() { Page.front = page; page?.says("focused", "1") }
    @objc func leaves() { page?.says("focused", "") }
  }
}

struct Menus: Commands {
  @Binding var letters: Double
  var body: some Commands {
    CommandGroup(replacing: .newItem) { order("New Session", "/new", "n"); NewWindow() }
    CommandGroup(replacing: .appSettings) { order("Settings…", "/config", ",") }
    CommandGroup(after: .textEditing) {
      does("Find…", "f") { if let again = $0.takesFind { again() } else { $0.says("key", "ctrl+f") } }
      does("Find Older", "g") { $0.seeks(older: true) }; does("Find Newer", "g", [.command, .shift]) { $0.seeks(older: false) }
    }
    SidebarCommands()
    CommandGroup(after: .sidebar) {
      Button("Larger Text") { letters = min(letters + 1, 24) }.keyboardShortcut("+"); Button("Smaller Text") { letters = max(letters - 1, 10) }.keyboardShortcut("-"); Button("Actual Size") { letters = 14 }.keyboardShortcut("0")
    }
    CommandMenu("Session") {
      key("Go to…", "ctrl+p", "k"); press("Back", "back", "["); press("Forward", "ahead", "]"); Divider()
      press("Change Model…", "view model", "m", [.command, .shift]); key("Think More or Less", "f3", "e", [.command, .shift]); Divider()
      order("Rename…", "/rename"); order("Pin", "/pin"); order("Pause", "/pause"); order("Shorten Its Context", "/compact"); Divider()
      order("Stop", "/stop", ".")
    }
  }
  private func does(_ name: String, _ key: KeyEquivalent?, _ with: EventModifiers = .command, _ act: @escaping (Page) -> Void) -> some View {
    Button(name) { if let page = Page.front { act(page) } }.keyboardShortcut(key.map { KeyboardShortcut($0, modifiers: with) })
  }
  private func says(_ name: String, _ key: KeyEquivalent?, _ with: EventModifiers, _ words: String...) -> some View { does(name, key, with) { $0.says(words[0], words[1]) } }
  private func order(_ name: String, _ line: String, _ key: KeyEquivalent? = nil) -> some View { says(name, key, .command, "click", "orders \(line)") }
  private func press(_ name: String, _ on: String, _ key: KeyEquivalent? = nil, _ with: EventModifiers = .command) -> some View { says(name, key, with, "click", on) }
  private func key(_ name: String, _ says: String, _ key: KeyEquivalent? = nil, _ with: EventModifiers = .command) -> some View { self.says(name, key, with, "key", says) }
}
private struct NewWindow: View {
  @Environment(\.openWindow) private var opens
  var body: some View { Button("New Window") { opens(value: Stood(session: Page.front?.head.id ?? "")) }.keyboardShortcut("n", modifiers: [.command, .option]) }
}
