#if TRY
import AppKit
import UniformTypeIdentifiers

private final class Dragged: NSObject, NSDraggingInfo {
  let draggingLocation: NSPoint, draggingDestinationWindow: NSWindow?, draggingPasteboard = Board.dragged, draggingSourceOperationMask: NSDragOperation = .every, draggingSource: Any? = nil, draggingSequenceNumber = 7, draggedImage: NSImage? = nil, springLoadingHighlight: NSSpringLoadingHighlight = .none
  var draggedImageLocation: NSPoint { draggingLocation }
  var draggingFormation: NSDraggingFormation = .default, animatesToDestination = false, numberOfValidItemsForDrop = 1
  init(_ at: NSPoint, _ window: NSWindow) { draggingLocation = at; draggingDestinationWindow = window }
  func slideDraggedImage(to: NSPoint) {}
  func resetSpringLoading() {}
  func enumerateDraggingItems(options: NSDraggingItemEnumerationOptions, for: NSView?, classes: [AnyClass], searchOptions: [NSPasteboard.ReadingOptionKey: Any], using: (NSDraggingItem, Int, UnsafeMutablePointer<ObjCBool>) -> Void) {}
}
/// Only for a try: windows that look as the one in use and stand behind all others. Each line of the file TRY_DOES is done, and says what it did.
@MainActor enum Posed {
  /// The first press on a window that is not in front only brings it there, unless what stands under it takes that one too.
  static func firsts(_ at: NSPoint, _ window: NSWindow) {
    let yes: @convention(block) (AnyObject, NSEvent?) -> Bool = { _, _ in true }
    var under = window.contentView?.superview?.hitTest(at)
    while let view = under { gives(type(of: view), ["acceptsFirstMouse:"], yes); under = view.superview }
  }
  /// What a class says from here on when it is asked for one of these.
  static func gives(_ kind: AnyClass, _ names: [String], _ says: Any) { for name in names { if let one = class_getInstanceMethod(kind, Selector(name)) { method_setImplementation(one, imp_implementationWithBlock(says)) } } }
  static func begins() {
    let yes: @convention(block) (AnyObject) -> Bool = { _ in true }
    gives(NSWindow.self, ["isKeyWindow", "isMainWindow", "_hasActiveAppearance", "hasKeyAppearance", "hasMainAppearance"], yes); gives(NSApplication.self, ["isActive"], yes)
    let front: @convention(block) (AnyObject) -> NSWindow? = { _ in MainActor.assumeIsolated { window } }
    gives(NSApplication.self, ["keyWindow", "mainWindow"], front); setvbuf(stdout, nil, _IOLBF, 0)
    NSApp.setActivationPolicy(.accessory); UserDefaults.standard.set(true, forKey: "beside")
    let env = ProcessInfo.processInfo.environment
    NSApp.appearance = NSAppearance(named: env["LOOK"] == "dark" ? .darkAqua : .aqua)
    Task { await does((try? String(contentsOfFile: env["TRY_DOES"] ?? "", encoding: .utf8)) ?? "") }
  }
  static var nth = 0
  static var window: NSWindow? { let all = NSApp.windows.filter { $0.contentView != nil && $0.isVisible && $0.styleMask.contains(.titled) }.sorted { $0.windowNumber < $1.windowNumber }; return all.indices.contains(nth) ? all[nth] : all.first }
  static func talk(_ window: NSWindow) -> NSScrollView? { window.contentView!.inside(NSScrollView.self).max { $0.frame.width * $0.frame.height < $1.frame.width * $1.frame.height } }
  static func does(_ lines: String) async {
    while window == nil { try? await Task.sleep(for: .milliseconds(20)) }
    window!.orderBack(nil)
    NotificationCenter.default.post(name: NSApplication.didBecomeActiveNotification, object: NSApp); NotificationCenter.default.post(name: NSWindow.didBecomeKeyNotification, object: window); NotificationCenter.default.post(name: NSWindow.didBecomeMainNotification, object: window)
    for line in lines.split(separator: "\n") {
      let word = line.prefix { $0 != " " }, rest = String(line.dropFirst(word.count + 1)), window = window!; var those = rest.split(separator: " ").compactMap { Double($0) }
      if word == "click", those.isEmpty, let at = told().first(where: { $0.contains("\"\(rest)\" @") })?.split(separator: "@").last?.split(separator: " ").compactMap({ Double($0) }) { those = [at[0] + at[2] / 2, at[1] + at[3] / 2] }
      func place(_ n: Int) -> NSPoint { NSPoint(x: those[n], y: window.frame.height - those[n + 1]) }
      func mouse(_ kind: NSEvent.EventType, _ at: NSPoint) { if let one = NSEvent.mouseEvent(with: kind, location: at, modifierFlags: [], timestamp: ProcessInfo.processInfo.systemUptime, windowNumber: window.windowNumber, context: nil, eventNumber: 0, clickCount: 1, pressure: 1) { NSApp.postEvent(one, atStart: false) } }
      print("does", line)
      switch word {
      case "wait": try? await Task.sleep(for: .seconds(Double(rest) ?? 0))
      case "size": window.setContentSize(NSSize(width: those[0], height: those[1]))
      case "shot":
        let shot = Process(); shot.executableURL = URL(fileURLWithPath: "/usr/sbin/screencapture"); shot.arguments = ["-x", "-o", "-l", "\(window.windowNumber)", rest]
        try? shot.run(); while shot.isRunning { try? await Task.sleep(for: .milliseconds(20)) }
      case "type": for one in rest { press(String(one), 0, [], window) }
      case "key":
        let parts = rest.split(separator: "+").map(String.init), codes: [String: (UInt16, String)] = ["enter": (36, "\r"), "esc": (53, "\u{1b}"), "tab": (48, "\t"), "up": (126, "\u{f700}"), "down": (125, "\u{f701}"), "left": (123, "\u{f702}"), "right": (124, "\u{f703}"), "delete": (51, "\u{7f}"), "pageup": (116, "\u{f72c}")]
        let with = parts.dropLast().reduce(into: NSEvent.ModifierFlags()) { $0.insert(["cmd": .command, "shift": .shift, "alt": .option, "ctrl": .control][$1] ?? []) }, code = codes[parts.last!]
        if with.contains(.command) { try? await Task.sleep(for: .milliseconds(300)) }  // it acts at once, and what he typed before it is still on its way
        press(code?.1 ?? parts.last!, code?.0 ?? 0, with, window)
      case "click", "right":
        if word == "click" { firsts(place(0), window); mouse(.leftMouseDown, place(0)); mouse(.leftMouseUp, place(0)) } else { mouse(.rightMouseDown, place(0)); mouse(.rightMouseUp, place(0)) }
      case "press": Page.front!.presses(rest, in: nil)
      case "drag":
        let from = place(0), to = place(2)
        firsts(from, window)
        for n in 0...12 {
          let at = NSPoint(x: from.x + (to.x - from.x) * Double(min(n, 11)) / 11, y: from.y + (to.y - from.y) * Double(min(n, 11)) / 11)
          mouse(n == 0 ? .leftMouseDown : n == 12 ? .leftMouseUp : .leftMouseDragged, at)
          try? await Task.sleep(for: .milliseconds(16))
        }
      case "wheel":
        // As a hand does: again, until the page went his way.
        for _ in 0..<99 { if let page = talk(window), case let was = page.contentView.bounds.minY, let one = CGEvent(scrollWheelEvent2Source: nil, units: .pixel, wheelCount: 1, wheel1: Int32(rest) ?? 0, wheel2: 0, wheel3: 0).flatMap(NSEvent.init(cgEvent:)) { page.scrollWheel(with: one); try? await Task.sleep(for: .milliseconds(100)); if (was - page.contentView.bounds.minY) * (Double(rest) ?? 0) > 0 { break } } }
      case "watch":
        // Says how long the page stood empty or beside its end, and how far what he reads moved.
        func middle(_ view: NSView) -> CGFloat { view.convert(view.bounds, to: nil).midY }
        let half = window.frame.height / 2, begun = Date()
        let reads = window.contentView!.inside(Paper.self).filter { !$0.visibleRect.isEmpty && $0.frame.height < 300 }.min { abs(middle($0) - half) < abs(middle($1) - half) }
        var tick = begun, stall = 0.0, empty = 0.0, beside = 0.0, places: [CGFloat] = []
        while tick.timeIntervalSince(begun) < Double(rest)! {
          try? await Task.sleep(for: .milliseconds(16))
          let took = Date().timeIntervalSince(tick); tick += took; stall = max(stall, took)
          if let reads, reads.window != nil { places.append(middle(reads)) }
          guard let page = talk(window), let all = page.documentView else { continue }
          if all.inside(Paper.self).allSatisfy(\.visibleRect.isEmpty) { empty += took } else if abs(all.frame.height + page.contentInsets.bottom - page.contentView.bounds.maxY) > 4 { beside += took }
        }
        print("watched", Page.front!.talk.rows.count, "rows, empty", empty, "s, beside the end", beside, "s, what he reads moved", places.isEmpty || reads?.window == nil ? "away" : "\(Int(places.max()! - places.min()!))", "points, longest stall", Int(stall * 1000), "ms")
      case "window": nth = Int(rest)!; Page.front = Page.all.allObjects.first { $0.window === self.window }
      case "focus": Stays.looks = rest == "1"; Page.front!.says("focused", rest)
      case "answers":
        // As a press in a notice: `answers Ship it?|Yes`. Other words are his own.
        let two = rest.components(separatedBy: "|"), one = Page.front!.calls.first { $0.says == two[0] }!, on = one.answers.first { $0[0] == two[1] }?[1]
        Stays.takes(on ?? "gives \(one.id)", on == nil ? two[1] : nil, of: one.id, in: one.from)
      case "menu":
        func find(_ menu: NSMenu) -> (NSMenu, Int)? { for (n, one) in menu.items.enumerated() { if one.title == rest { return (menu, n) }; if let sub = one.submenu, let got = find(sub) { return got } }; return nil }
        if let (menu, n) = find(NSApp.mainMenu!) { menu.update(); print("menu", rest, menu.items[n].isEnabled); menu.performActionForItem(at: n) } else { print("menu", rest, "is not there") }
      case "board":
        // On a board of its own, so that what he copied and drags stays his.
        let own = NSPasteboard(name: .init("furb-try")), what = rest.prefix { $0 != " " }, said = String(rest.dropFirst(what.count + 1)); own.clearContents()
        if what == "words" { own.setString(said, forType: .string) } else if what == "picture" { own.setData(try! Data(contentsOf: URL(fileURLWithPath: said)), forType: .png) } else { own.writeObjects(said.split(separator: " ").map { NSURL(fileURLWithPath: String($0)) }) }
        Board.copied = own; Board.dragged = own
      case "drop":
        let info = Dragged(place(0), window)
        // As the system does it: the one on top that takes such a thing, by what each kind is.
        func takes(_ view: NSView) -> NSView? {
          guard !view.isHidden, view.bounds.contains(view.convert(info.draggingLocation, from: nil)) else { return nil }
          for one in view.subviews.reversed() { if let got = takes(one) { return got } }
          let kinds = (Board.dragged.types ?? []).map(\.rawValue)
          return view.registeredDraggedTypes.contains { mine in kinds.contains { kind in kind == mine.rawValue || UTType(kind).flatMap { one in UTType(mine.rawValue).map { one.conforms(to: $0) } } == true } } ? view : nil
        }
        var under = takes(window.contentView!.superview!)
        for _ in 0..<99 where under == nil { try? await Task.sleep(for: .milliseconds(50)); under = takes(window.contentView!.superview!) }  // he lets go once something takes it
        let yes = under?.draggingEntered(info) ?? []; _ = under?.draggingUpdated(info)
        print(word, under.map { "\(type(of: $0))" } ?? "nobody", yes.rawValue, under?.prepareForDragOperation(info) == true && under?.performDragOperation(info) == true)
        under?.concludeDragOperation(info)
      case "tells": print(told().joined(separator: "\n"))
      case "until":
        let ends = Date().addingTimeInterval(20)
        while !told().contains(where: { $0.contains(rest) }) { if Date() > ends { print("never came: \(rest)\n\(told().joined(separator: "\n"))"); exit(3) }; try? await Task.sleep(for: .milliseconds(50)) }
      case "marks": (window.firstResponder as? NSTextView)?.setMarkedText(rest, selectedRange: NSRange(location: rest.utf16.count, length: 0), replacementRange: NSRange(location: NSNotFound, length: 0))
      case "puts": (window.firstResponder as? NSTextView)?.insertText(rest, replacementRange: NSRange(location: NSNotFound, length: 0))
      case "quit": NSApp.terminate(nil)
      default: break
      }
    }
  }
  /// What a reader of the screen for the blind finds, each with its role and where it stands in the window. It asks as such a program does, since SwiftUI says nothing before one is there.
  static func told() -> [String] {
    for one in NSApp.windows { one.layoutIfNeeded() }  // as the next frame does
    (NSApp as NSObject).accessibilitySetValue(true as NSNumber, forAttribute: NSAccessibility.Attribute(rawValue: "AXEnhancedUserInterface"))
    func get(_ one: AXUIElement, _ what: String) -> Any? { var got: CFTypeRef?; return AXUIElementCopyAttributeValue(one, what as CFString, &got) == .success ? got : nil }
    func place(_ one: AXUIElement) -> CGRect { var at = CGRect.zero; if let got = get(one, "AXFrame") { AXValueGetValue(got as! AXValue, .cgRect, &at) }; return at }
    func walk(_ one: AXUIElement, _ from: CGPoint) -> [String] {
      let words = ["AXDescription", "AXTitle", "AXValue", "AXPlaceholderValue"].compactMap { get(one, $0) as? String }.filter { !$0.isEmpty }
      let at = words.isEmpty ? .zero : place(one).offsetBy(dx: -from.x, dy: -from.y)
      return (words.isEmpty ? [] : ["\(get(one, "AXRole") ?? "") \(words.map { "\"\($0)\"" }.joined(separator: " ")) @\(Int(at.minX)) \(Int(at.minY)) \(Int(at.width)) \(Int(at.height))"]) + (get(one, "AXChildren") as? [AXUIElement] ?? []).flatMap { walk($0, from) }
    }
    return (get(AXUIElementCreateApplication(getpid()), "AXWindows") as? [AXUIElement] ?? []).flatMap { walk($0, place($0).origin) }
  }
  static func press(_ said: String, _ code: UInt16, _ with: NSEvent.ModifierFlags, _ window: NSWindow) {
    for kind in [NSEvent.EventType.keyDown, .keyUp] { if let one = NSEvent.keyEvent(with: kind, location: .zero, modifierFlags: with, timestamp: ProcessInfo.processInfo.systemUptime, windowNumber: window.windowNumber, context: nil, characters: with.contains(.control) ? String(UnicodeScalar(said.utf8.first! & 31)) : said, charactersIgnoringModifiers: said, isARepeat: false, keyCode: code) { if with.contains(.command) { if kind == .keyDown { print("key", said, window.performKeyEquivalent(with: one) || NSApp.mainMenu!.performKeyEquivalent(with: one)) } } else { NSApp.postEvent(one, atStart: false) } } }
  }
}
#endif
