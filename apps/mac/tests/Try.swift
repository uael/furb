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
/// Only for a try: windows that look as the one in use and stand behind all others, so nothing comes before his work. Each line of the file TRY_DOES is done, and says what it did.
@MainActor enum Posed {
  /// The first press on a window that is not in front only brings it there, unless what stands under it takes that one too.
  static func firsts(_ at: NSPoint, _ window: NSWindow) {
    let yes: @convention(block) (AnyObject, NSEvent?) -> Bool = { _, _ in true }
    var under = window.contentView?.superview?.hitTest(at)
    while let view = under { if let one = class_getInstanceMethod(type(of: view), #selector(NSView.acceptsFirstMouse)) { method_setImplementation(one, imp_implementationWithBlock(yes)) }; under = view.superview }
  }
  static func begins() {
    let yes: @convention(block) (AnyObject) -> Bool = { _ in true }
    for name in ["isKeyWindow", "isMainWindow", "_hasActiveAppearance", "hasKeyAppearance", "hasMainAppearance"] { if let one = class_getInstanceMethod(NSWindow.self, Selector(name)) { method_setImplementation(one, imp_implementationWithBlock(yes)) } }
    if let one = class_getInstanceMethod(NSApplication.self, #selector(getter: NSApplication.isActive)) { method_setImplementation(one, imp_implementationWithBlock(yes)) }
    let front: @convention(block) (AnyObject) -> NSWindow? = { _ in MainActor.assumeIsolated { window } }
    for name in ["keyWindow", "mainWindow"] { if let one = class_getInstanceMethod(NSApplication.self, Selector(name)) { method_setImplementation(one, imp_implementationWithBlock(front)) } }
    NSApp.setActivationPolicy(.accessory)
    let env = ProcessInfo.processInfo.environment
    NSApp.appearance = NSAppearance(named: env["LOOK"] == "dark" ? .darkAqua : .aqua)
    Task { await does((try? String(contentsOfFile: env["TRY_DOES"] ?? "", encoding: .utf8)) ?? "") }
  }
  static var nth = 0
  static var window: NSWindow? { let all = NSApp.windows.filter { $0.contentView != nil && $0.isVisible && $0.styleMask.contains(.titled) }.sorted { $0.windowNumber < $1.windowNumber }; return all.indices.contains(nth) ? all[nth] : all.first }
  static func inside<One: NSView>(_ view: NSView, _ kind: One.Type) -> [One] { (view as? One).map { [$0] } ?? view.subviews.flatMap { inside($0, kind) } }
  static func talk(_ window: NSWindow) -> NSScrollView? { inside(window.contentView!, NSScrollView.self).max { $0.frame.width * $0.frame.height < $1.frame.width * $1.frame.height } }
  static func does(_ lines: String) async {
    while window == nil { try? await Task.sleep(for: .milliseconds(20)) }
    window!.orderBack(nil)
    NotificationCenter.default.post(name: NSApplication.didBecomeActiveNotification, object: NSApp); NotificationCenter.default.post(name: NSWindow.didBecomeKeyNotification, object: window); NotificationCenter.default.post(name: NSWindow.didBecomeMainNotification, object: window)
    for line in lines.split(separator: "\n") {
      let word = line.prefix { $0 != " " }, rest = String(line.dropFirst(word.count + 1)), window = window!
      print("does", line); fflush(stdout)
      switch word {
      case "wait": try? await Task.sleep(for: .seconds(Double(rest) ?? 0))
      case "size": let two = rest.split(separator: " ").compactMap { Double($0) }; window.setContentSize(NSSize(width: two[0], height: two[1]))
      case "shot":
        let shot = Process(); shot.executableURL = URL(fileURLWithPath: "/usr/sbin/screencapture"); shot.arguments = ["-x", "-o", "-l", "\(window.windowNumber)", rest]
        try? shot.run(); while shot.isRunning { try? await Task.sleep(for: .milliseconds(20)) }
      case "type": for one in rest { press(String(one), 0, [], window) }
      case "key":
        let parts = rest.split(separator: "+").map(String.init), codes: [String: (UInt16, String)] = ["enter": (36, "\r"), "esc": (53, "\u{1b}"), "tab": (48, "\t"), "up": (126, "\u{f700}"), "down": (125, "\u{f701}"), "left": (123, "\u{f702}"), "right": (124, "\u{f703}"), "delete": (51, "\u{7f}")]
        let with = parts.dropLast().reduce(into: NSEvent.ModifierFlags()) { $0.insert(["cmd": .command, "shift": .shift, "alt": .option, "ctrl": .control][$1] ?? []) }, code = codes[parts.last!]
        press(code?.1 ?? parts.last!, code?.0 ?? 0, with, window)
      case "click", "right":
        let two = rest.split(separator: " ").compactMap { Double($0) }, at = NSPoint(x: two[0], y: window.frame.height - two[1])
        if word == "click" { firsts(at, window) }
        for kind in word == "click" ? [NSEvent.EventType.leftMouseDown, .leftMouseUp] : [.rightMouseDown, .rightMouseUp] { if let one = NSEvent.mouseEvent(with: kind, location: at, modifierFlags: [], timestamp: ProcessInfo.processInfo.systemUptime, windowNumber: window.windowNumber, context: nil, eventNumber: 0, clickCount: 1, pressure: 1) { NSApp.postEvent(one, atStart: false) } }
      case "press": Page.front!.presses(rest, in: nil)
      case "drag":
        let four = rest.split(separator: " ").compactMap { Double($0) }, from = NSPoint(x: four[0], y: window.frame.height - four[1]), to = NSPoint(x: four[2], y: window.frame.height - four[3])
        firsts(from, window)
        for n in 0...12 {
          let at = NSPoint(x: from.x + (to.x - from.x) * Double(n) / 11, y: from.y + (to.y - from.y) * Double(min(n, 11)) / 11)
          if let one = NSEvent.mouseEvent(with: n == 0 ? .leftMouseDown : n == 12 ? .leftMouseUp : .leftMouseDragged, location: n == 12 ? to : at, modifierFlags: [], timestamp: ProcessInfo.processInfo.systemUptime, windowNumber: window.windowNumber, context: nil, eventNumber: 0, clickCount: 1, pressure: 1) { NSApp.postEvent(one, atStart: false) }
          try? await Task.sleep(for: .milliseconds(16))
        }
      case "wheel": if let one = CGEvent(scrollWheelEvent2Source: nil, units: .pixel, wheelCount: 1, wheel1: Int32(rest) ?? 0, wheel2: 0, wheel3: 0).flatMap(NSEvent.init(cgEvent:)) { talk(window)?.scrollWheel(with: one) }
      case "watch":
        // Says how long the page stood empty or beside its end, how far what he reads moved, and what it cost.
        func middle(_ view: NSView) -> CGFloat { view.convert(view.bounds, to: nil).midY }
        func spent() -> Double { var one = rusage(); getrusage(RUSAGE_SELF, &one); return Double(one.ru_utime.tv_sec + one.ru_stime.tv_sec) + Double(one.ru_utime.tv_usec + one.ru_stime.tv_usec) / 1e6 }
        let half = window.frame.height / 2, begun = Date(), used = spent()
        let reads = inside(window.contentView!, Paper.self).filter { !$0.visibleRect.isEmpty && $0.frame.height < 300 }.min { abs(middle($0) - half) < abs(middle($1) - half) }
        var tick = begun, stall = 0.0, empty = 0.0, beside = 0.0, places: [CGFloat] = []
        while tick.timeIntervalSince(begun) < Double(rest)! {
          try? await Task.sleep(for: .milliseconds(16))
          let took = Date().timeIntervalSince(tick); tick += took; stall = max(stall, took)
          if let reads, reads.window != nil { places.append(middle(reads)) }
          guard let page = talk(window), let all = page.documentView else { continue }
          if inside(all, Paper.self).allSatisfy(\.visibleRect.isEmpty) { empty += took } else if abs(all.frame.height + page.contentInsets.bottom - page.contentView.bounds.maxY) > 4 { beside += took }
        }
        var use = task_vm_info_data_t(), n = mach_msg_type_number_t(MemoryLayout<task_vm_info_data_t>.size / 4)
        _ = withUnsafeMutablePointer(to: &use) { $0.withMemoryRebound(to: integer_t.self, capacity: Int(n)) { task_info(mach_task_self_, task_flavor_t(TASK_VM_INFO), $0, &n) } }
        print("watched", Page.front!.talk.rows.count, "rows, empty", empty, "s, beside the end", beside, "s, what he reads moved", places.isEmpty || reads?.window == nil ? "away" : "\(Int(places.max()! - places.min()!))", "points, longest stall", Int(stall * 1000), "ms, memory", use.phys_footprint >> 20, "MB, processor", Int((spent() - used) / tick.timeIntervalSince(begun) * 100), "%"); fflush(stdout)
      case "window": nth = Int(rest)!; Page.front = Page.all.allObjects.first { $0.window === self.window }; print("window", NSApp.windows.filter { $0.isVisible && $0.styleMask.contains(.titled) }.map { "\($0.title) \($0.frame.size)" }); fflush(stdout)
      case "focus": Page.front!.says("focused", rest)
      case "menu":
        func find(_ menu: NSMenu) -> (NSMenu, Int)? { for (n, one) in menu.items.enumerated() { if one.title == rest { return (menu, n) }; if let sub = one.submenu, let got = find(sub) { return got } }; return nil }
        if let (menu, n) = find(NSApp.mainMenu!) { menu.update(); print("menu", rest, menu.items[n].isEnabled); menu.performActionForItem(at: n) } else { print("menu", rest, "is not there") }; fflush(stdout)
      case "board":
        // On a board of its own, so that what he copied and drags stays his.
        let own = NSPasteboard(name: .init("furb-try")), what = rest.prefix { $0 != " " }, said = String(rest.dropFirst(what.count + 1)); own.clearContents()
        if what == "words" { own.setString(said, forType: .string) } else if what == "picture" { own.setData(try! Data(contentsOf: URL(fileURLWithPath: said)), forType: .png) } else { own.writeObjects(said.split(separator: " ").map { NSURL(fileURLWithPath: String($0)) }) }
        Board.copied = own; Board.dragged = own
      case "over", "drop":
        let two = rest.split(separator: " ").compactMap { Double($0) }, info = Dragged(NSPoint(x: two[0], y: window.frame.height - two[1]), window)
        // As the system does it: the one on top that takes such a thing, by what each kind is.
        func takes(_ view: NSView) -> NSView? {
          guard !view.isHidden, view.bounds.contains(view.convert(info.draggingLocation, from: nil)) else { return nil }
          for one in view.subviews.reversed() { if let got = takes(one) { return got } }
          let kinds = (Board.dragged.types ?? []).map(\.rawValue)
          return view.registeredDraggedTypes.contains { mine in kinds.contains { kind in kind == mine.rawValue || UTType(kind).flatMap { one in UTType(mine.rawValue).map { one.conforms(to: $0) } } == true } } ? view : nil
        }
        let under = takes(window.contentView!.superview!)
        let yes = under?.draggingEntered(info) ?? []; _ = under?.draggingUpdated(info)
        print(word, under.map { "\(type(of: $0))" } ?? "nobody", yes.rawValue, word == "drop" ? "\(under?.prepareForDragOperation(info) == true && under?.performDragOperation(info) == true)" : ""); fflush(stdout)
        if word == "drop" { under?.concludeDragOperation(info) }
      case "tells": print(told().joined(separator: "\n")); fflush(stdout)
      case "until":
        let ends = Date().addingTimeInterval(20)
        while !told().contains(where: { $0.contains(rest) }) { if Date() > ends { print("never came: \(rest)\n\(told().joined(separator: "\n"))"); fflush(stdout); exit(3) }; try? await Task.sleep(for: .milliseconds(50)) }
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
    for kind in [NSEvent.EventType.keyDown, .keyUp] { if let one = NSEvent.keyEvent(with: kind, location: .zero, modifierFlags: with, timestamp: ProcessInfo.processInfo.systemUptime, windowNumber: window.windowNumber, context: nil, characters: said, charactersIgnoringModifiers: said, isARepeat: false, keyCode: code) { if with.contains(.command) { if kind == .keyDown { print("key", said, window.performKeyEquivalent(with: one) || NSApp.mainMenu!.performKeyEquivalent(with: one)); fflush(stdout) } } else { NSApp.postEvent(one, atStart: false) } } }
  }
}
#endif
