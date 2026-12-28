import AppKit
import SwiftUI
@preconcurrency import UserNotifications

@main struct FurbApp: App {
  @NSApplicationDelegateAdaptor private var stays: Stays
  @AppStorage("letters") private var letters = 14.0
  var body: some Scene {
    WindowGroup(for: Stood.self) { one in Opened(stood: one).environment(\.letters, Letters(words: letters, code: letters - 1.5)).tint(.accent) } defaultValue: { Stood(session: UserDefaults.standard.string(forKey: "last") ?? "") }
      .defaultSize(width: 1180, height: 840).windowToolbarStyle(.unified).commands { Menus(letters: $letters) }
  }
}
/// A window and the session in it. Two of them can show the same one.
struct Stood: Codable, Hashable { var id = UUID(), session = "", place: String? }
/// One window with its own furb, which opens again where it stood.
struct Opened: View {
  @Binding var stood: Stood
  @Environment(\.openWindow) private var brings
  @State private var page = Page()
  @State private var furb: Furb?
  var body: some View {
    SessionWindow().environment(page).background { Fronts(page: page) }.environment(\.openURL, OpenURLAction { to in if let name = to.press { page.says("click", name); return .handled }; return .systemAction })
      .onAppear { if furb == nil { opens(); returns() } }
      .onDisappear { furb?.ends(); furb = nil; page.calls = []; page.window = nil }
  }
  /// After the app began anew its first window brings back the others, each at its place and the one that was in front last.
  private func returns() {
    let those = UserDefaults.standard.array(forKey: "stood") as? [[String]] ?? []
    UserDefaults.standard.removeObject(forKey: "stood")
    for one in those.dropFirst() { brings(value: Stood(session: one[0], place: one[1])) }
    if let place = those.first?[1] ?? stood.place { stood.place = nil; DispatchQueue.main.async { page.window?.setFrame(from: place) } }
  }
  private func opens() {
    // One that never came, such as a session that is gone, opens as the last one in which somebody spoke.
    let one = Furb(page.ended != nil && page.head.id.isEmpty ? "" : stood.session) { [page] acts in
      for act in acts { page.hears(act); if case .form = act { Stays.renews(page) } }
    }
    page.ended = nil
    furb = one
    page.sends = { one.says($0) }
    page.again = { opens() }
    page.closes = { [weak page] in page?.window?.close() }
    page.opened = { stood.session = $0; UserDefaults.standard.set($0, forKey: "last") }
  }
}
/// What holds for all windows: the notices of the Mac, and the keys and buttons that belong to none of what stands in one.
final class Stays: NSObject, NSApplicationDelegate, UNUserNotificationCenterDelegate {
  /// What has or needs no notice any more, as what came where he looked.
  private static var told: Set<String> = []
  /// Each call that he does not see has a notice until it is over, with its answers. The Dock counts the questions.
  static func calls() {
    let pages = Page.all.allObjects, all = pages.flatMap(\.calls), asks = Set(all.filter { !$0.from.isEmpty }.map(\.id)).count, center = UNUserNotificationCenter.current()
    NSApp.dockTile.badgeLabel = asks > 0 ? "\(asks)" : nil
    let over = told.subtracting(all.map(\.id)); told.subtract(over); center.removeDeliveredNotifications(withIdentifiers: Array(over))
    center.setNotificationCategories(Set(all.map { one in UNNotificationCategory(identifier: one.id, actions: one.answers.map { UNNotificationAction(identifier: $0[1], title: $0[0].capital) } + (one.free ? [UNTextInputNotificationAction(identifier: "gives \(one.id)", title: "Answer…")] : []), intentIdentifiers: []) }))
    if looks { told.formUnion(Page.front?.calls.map(\.id) ?? []) }
    for page in pages { for one in page.calls where told.insert(one.id).inserted {
      let note = UNMutableNotificationContent(), id = one.from.isEmpty ? page.head.id : one.from
      note.title = one.who.isEmpty ? page.head.name : one.who; note.body = one.says; note.sound = .default; note.threadIdentifier = id; note.categoryIdentifier = one.id
      #if TRY
      print("notice", note.title, "|", note.body, "|", one.answers.map(\.[0].capital), one.free); continue
      #endif
      Task { if (try? await center.requestAuthorization(options: [.alert, .sound, .badge])) == true { try? await center.add(UNNotificationRequest(identifier: one.id, content: note, trigger: nil)) } }
    } }
  }
  #if TRY
  static var looks = false
  #else
  static var looks: Bool { NSApp.isActive }
  #endif
  nonisolated func userNotificationCenter(_ center: UNUserNotificationCenter, willPresent note: UNNotification) async -> UNNotificationPresentationOptions { [.banner, .list, .sound] }
  /// A press on a notice brings the window of its session, or shows it in the one in front. One on an answer gives it.
  nonisolated func userNotificationCenter(_ center: UNUserNotificationCenter, didReceive answer: UNNotificationResponse) async {
    let note = answer.notification.request.content, does = answer.actionIdentifier, words = (answer as? UNTextInputNotificationResponse)?.userText
    await MainActor.run { Stays.takes(does, words, of: note.categoryIdentifier, in: note.threadIdentifier) }
  }
  static func takes(_ does: String, _ words: String?, of call: String, in id: String) {
    guard does != UNNotificationDefaultActionIdentifier, let page = Page.all.allObjects.first(where: { $0.calls.contains { $0.id == call } }) else { return shows(id) }
    page.says("click", words.map { "\(does) \(String(decoding: try! JSONEncoder().encode($0), as: UTF8.self))" } ?? does)
  }
  static func shows(_ id: String) {
    NSApp.activate()
    if let page = Page.all.allObjects.first(where: { $0.head.id == id }) { page.window?.makeKeyAndOrderFront(nil) } else { Page.front?.window?.makeKeyAndOrderFront(nil); Page.front?.says("click", "near \(id)") }
  }
  /// The installer put a newer app in the place of this one. A window takes the newer furb once nobody uses it, and with the last of them the app begins anew.
  private static let file = number(), took = NSHashTable<Page>.weakObjects()
  private static func number() -> Int? { (try? FileManager.default.attributesOfItem(atPath: Bundle.main.executablePath!))?[.systemFileNumber] as? Int }
  static func renews(_ page: Page) {
    guard let now = number(), now != file else { return }
    took.add(page)
    let open = Page.all.allObjects.filter { $0.window != nil }.sorted { $0.window!.orderedIndex > $1.window!.orderedIndex }, how = NSWorkspace.OpenConfiguration()
    guard open.allSatisfy(took.contains) else { return }
    UserDefaults.standard.set(open.map { [$0.head.id, $0.window!.frameDescriptor] }, forKey: "stood"); UserDefaults.standard.set(open.first?.head.id, forKey: "last")
    how.createsNewApplicationInstance = true; how.activates = NSApp.isActive; how.arguments = ["-ApplePersistenceIgnoreState", "YES"]
    NSWorkspace.shared.openApplication(at: Bundle.main.bundleURL, configuration: how) { next, _ in if next != nil { DispatchQueue.main.async { NSApp.terminate(nil) } } }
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
    UNUserNotificationCenter.current().delegate = self; Page.called = Stays.calls
    NSEvent.addLocalMonitorForEvents(matching: [.keyDown, .otherMouseUp, .leftMouseDown]) { Stays.leads($0) }
    #if TRY
    Posed.begins()
    #endif
  }
  func applicationWillTerminate(_ note: Notification) { UNUserNotificationCenter.current().removeAllDeliveredNotifications(); _ = Furb.last.wait(timeout: .now() + 2) }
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
    CommandGroup(replacing: .help) { order("What You Can Do", "/help", "?") }
    CommandGroup(after: .sidebar) {
      Button("Larger Text") { letters = min(letters + 1, 24) }.keyboardShortcut("+"); Button("Smaller Text") { letters = max(letters - 1, 10) }.keyboardShortcut("-"); Button("Actual Size") { letters = 14 }.keyboardShortcut("0")
    }
    CommandMenu("Session") {
      says("Go to…", "key", "ctrl+p", "k"); says("Back", "click", "back", "["); says("Forward", "click", "ahead", "]"); Divider()
      says("Change Model…", "click", "view model", "m", [.command, .shift]); says("Think More or Less", "key", "f3", "e", [.command, .shift]); Divider()
      order("Rename…", "/rename"); order("Pin", "/pin"); order("Pause", "/pause"); order("Shorten Its Context", "/compact"); says("Write Python", "key", "ctrl+y"); Divider()
      order("Stop", "/stop", ".")
    }
  }
  private func does(_ name: String, _ key: KeyEquivalent?, _ with: EventModifiers = .command, _ act: @escaping (Page) -> Void) -> some View {
    Button(name) { if let page = Page.front { act(page) } }.keyboardShortcut(key.map { KeyboardShortcut($0, modifiers: with) })
  }
  private func says(_ name: String, _ how: String, _ what: String, _ key: KeyEquivalent? = nil, _ with: EventModifiers = .command) -> some View { does(name, key, with) { $0.says(how, what) } }
  private func order(_ name: String, _ line: String, _ key: KeyEquivalent? = nil) -> some View { says(name, "click", "orders \(line)", key) }
}
private struct NewWindow: View {
  @Environment(\.openWindow) private var opens
  var body: some View { Button("New Window") { opens(value: Stood(session: Page.front?.head.id ?? "")) }.keyboardShortcut("n", modifiers: [.command, .option]) }
}
