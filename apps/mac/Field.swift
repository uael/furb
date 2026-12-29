import AppKit
import SwiftUI

/// Where he writes: a text field of the system. It tells furb each change, and takes what furb makes of it, such as a completed name.
struct Field: NSViewRepresentable {
  @Environment(Page.self) private var page
  @Environment(\.letters) private var letters
  func makeNSView(context: Context) -> NSScrollView {
    let around = NSScrollView(), field = Writes(page)
    around.drawsBackground = false; around.hasVerticalScroller = true; around.scrollerStyle = .overlay; around.documentView = field; around.verticalScrollElasticity = .none
    field.enabledTextCheckingTypes = NSTextCheckingResult.CheckingType.spelling.rawValue  // it marks a word, and writes none anew: a name or a command stays as he wrote it
    field.isVerticallyResizable = true; field.autoresizingMask = .width; field.minSize = .zero; field.maxSize = NSSize(width: 1e6, height: 1e6)
    page.takesKeys = { [weak field] in field?.window?.makeFirstResponder(field) }
    return around
  }
  func updateNSView(_ around: NSScrollView, context: Context) {
    let field = around.documentView as! Writes
    field.size = letters.words
    field.takes(page.draft)
  }
  func sizeThatFits(_ proposal: ProposedViewSize, nsView around: NSScrollView, context: Context) -> CGSize? {
    let wide = proposal.width ?? 400, line = ceil(letters.words * 1.3)
    return CGSize(width: wide, height: min(max((around.documentView as! Writes).high(wide), line), max(line * 9, (around.window?.frame.height ?? 0) * 0.45)))
  }
}

final class Writes: NSTextView, NSTextViewDelegate {
  private unowned var page: Page!
  private var draft = Draft(), takesNow = false, whose = ""
  var size: CGFloat = 14 { didSet { if size != oldValue { inks() } } }
  private func inks() { typingAttributes = how; textStorage?.addAttributes(how, range: NSRange(location: 0, length: textStorage!.length)) }
  private var how: [NSAttributedString.Key: Any] { [.font: draft.python ? NSFont.monospacedSystemFont(ofSize: size - 1, weight: .regular) : .systemFont(ofSize: size), .foregroundColor: NSColor.labelColor] }

  convenience init(_ page: Page) {
    self.init(usingTextLayoutManager: false)
    self.page = page
    textContainer!.lineFragmentPadding = 0
    drawsBackground = false; allowsUndo = true; isRichText = false; importsGraphics = false; delegate = self; typingAttributes = how
    // What he writes is often code, which must stay as he typed it.
    isAutomaticQuoteSubstitutionEnabled = false; isAutomaticDashSubstitutionEnabled = false; isAutomaticTextReplacementEnabled = false; isContinuousSpellCheckingEnabled = true
  }
  override func accessibilityPlaceholderValue() -> String? { draft.hint }
  override func accessibilityLabel() -> String? {
    let names = textStorage!.names
    return names.isEmpty ? nil : "with " + names.joined(separator: ", ")
  }
  func high(_ wide: CGFloat) -> CGFloat {
    guard let room = textContainer, let lays = layoutManager else { return 0 }
    if abs(room.size.width - wide) > 0.5 { room.size = NSSize(width: wide, height: .greatestFiniteMagnitude) }
    lays.ensureLayout(for: room)
    return ceil(lays.usedRect(for: room).height)
  }

  private var plain: String { textStorage!.signed(NSRange(location: 0, length: textStorage!.length)) }
  private func tells() { if !takesNow { page.writes(plain, textStorage!.signed(NSRange(location: 0, length: selectedRange().location)).unicodeScalars.count, draft.turn) } }
  func textDidChange(_ note: Notification) { page.held = nil; tells(); enclosingScrollView?.invalidateIntrinsicContentSize() }
  func textViewDidChangeSelection(_ note: Notification) { if let event = NSApp.currentEvent, event.type != .keyDown || event.specialKey != nil, plain == draft.text { tells() } }

  func takes(_ new: Draft) {
    let hinted = new.hint != draft.hint, turned = new.python != draft.python, comes = page.wrote == 0 || whose != page.head.id
    whose = page.head.id
    // What stood there before him is no step of his: cmd+z would empty it, or bring the draft of another session.
    defer { if comes { breakUndoCoalescing(); undoManager?.removeAllActions() } }
    draft = new
    if turned { inks() }
    if hinted { needsDisplay = true }
    guard new.n == page.wrote, new.text != plain else { return }
    takesNow = true; defer { takesNow = false }
    let (all, at) = Chip.words(new, size, how), whole = NSRange(location: 0, length: textStorage!.length)
    if shouldChangeText(in: whole, replacementString: all.string) { textStorage!.setAttributedString(all); didChangeText() }
    setSelectedRange(NSRange(location: at, length: 0)); typingAttributes = how
  }

  func textView(_ view: NSTextView, doCommandBy what: Selector) -> Bool {
    let names = !draft.names.isEmpty, one = selectedRange()
    switch what {
    case #selector(insertNewline):
      if NSApp.currentEvent?.modifierFlags.isDisjoint(with: [.shift, .option]) == false { insertText("\n", replacementRange: one) } else { page.holds(nil); page.says("key", "enter") }
    case #selector(insertTab): page.holds(nil); page.says("key", "tab")
    case #selector(cancelOperation): if let pane = page.pane, page.held == pane.id || draft.text.isEmpty { page.says("leaves", pane.id); return true }; page.holds(nil); page.says("key", "esc")
    case #selector(scrollPageUp): page.reads.turns(-1)
    case #selector(scrollPageDown): page.reads.turns(1)
    case #selector(scrollToBeginningOfDocument): page.reads.turns(-1e5)
    case #selector(scrollToEndOfDocument): page.reads.turns(1e5)
    case #selector(moveUp): if !names && !atEdge(first: true) { return false }; page.holds(nil); page.says("key", "up")
    case #selector(moveDown): if !names && !atEdge(first: false) { return false }; page.holds(nil); page.says("key", "down")
    default: return false
    }
    return true
  }
  private func atEdge(first: Bool) -> Bool {
    guard let lays = layoutManager, textStorage!.length > 0 else { return true }
    let at = min(selectedRange().location, textStorage!.length - 1), here = lays.lineFragmentRect(forGlyphAt: lays.glyphIndexForCharacter(at: at), effectiveRange: nil)
    return first ? here.minY <= 0 : here.maxY >= lays.usedRect(for: textContainer!).maxY - 1
  }
  // A field of plain words refuses a picture before anybody asks it.
  override func validateUserInterfaceItem(_ item: any NSValidatedUserInterfaceItem) -> Bool { item.action == #selector(paste) || super.validateUserInterfaceItem(item) }
  override var acceptableDragTypes: [NSPasteboard.PasteboardType] { super.acceptableDragTypes + [.fileURL, .png, .tiff] }
  override func draggingEntered(_ from: any NSDraggingInfo) -> NSDragOperation { page.drops = Board.holds(from.draggingPasteboard); return page.drops ? .copy : super.draggingEntered(from) }
  override func draggingUpdated(_ from: any NSDraggingInfo) -> NSDragOperation { page.drops ? .copy : super.draggingUpdated(from) }
  override func draggingExited(_ from: (any NSDraggingInfo)?) { page.drops = false; super.draggingExited(from) }
  override func prepareForDragOperation(_ from: any NSDraggingInfo) -> Bool { page.drops || super.prepareForDragOperation(from) }
  override func draggingEnded(_ from: any NSDraggingInfo) { page.drops = false }
  override func performDragOperation(_ from: any NSDraggingInfo) -> Bool {
    page.drops = false
    guard let files = Board.files(from.draggingPasteboard) else { return super.performDragOperation(from) }
    tells(); page.brings(files); window?.makeFirstResponder(self); return true
  }
  override func becomeFirstResponder() -> Bool { page.holds(nil); return super.becomeFirstResponder() }
  override func paste(_ sender: Any?) {
    let board = Board.copied
    if let files = Board.files(board) { tells(); return page.brings(files) }
    guard let words = board.string(forType: .string) else { return }
    if words.count > 600 || words.split(separator: "\n", omittingEmptySubsequences: false).count > 6 { tells(); page.says("paste", words) } else { insertText(words, replacementRange: selectedRange()) }
  }
  override func draw(_ dirty: NSRect) {
    super.draw(dirty)
    if textStorage!.length == 0 { (draft.hint as NSString).draw(with: bounds, options: [.usesLineFragmentOrigin, .truncatesLastVisibleLine], attributes: [.font: NSFont.systemFont(ofSize: size), .foregroundColor: NSColor.placeholderTextColor]) }
  }
  override func viewDidMoveToWindow() { super.viewDidMoveToWindow(); window?.makeFirstResponder(self) }
}
enum Board {
  static var copied = NSPasteboard.general, dragged = NSPasteboard(name: .drag)
  private static let only: [NSPasteboard.ReadingOptionKey: Any] = [.urlReadingFileURLsOnly: true]
  /// A picture, and no words that hold one too, such as the cells of a table. A browser puts its address beside it.
  private static func pictures(_ board: NSPasteboard) -> Bool { board.canReadObject(forClasses: [NSImage.self]) && board.string(forType: .string).map { $0.hasPrefix("http") && !$0.contains(/\s/) } != false }
  static func holds(_ board: NSPasteboard) -> Bool { board.canReadObject(forClasses: [NSURL.self], options: only) || pictures(board) }
  /// The paths of its files, and of a picture with no file that of a copy.
  static func files(_ board: NSPasteboard) -> [String]? {
    if let files = board.readObjects(forClasses: [NSURL.self], options: only) as? [URL], !files.isEmpty { return files.map(\.path) }
    guard pictures(board), let image = NSImage(pasteboard: board), let bytes = image.tiffRepresentation.flatMap({ NSBitmapImageRep(data: $0) })?.representation(using: .png, properties: [:]) else { return nil }
    let at = FileManager.default.temporaryDirectory.appending(path: "furb-\(UUID().uuidString.prefix(8)).png")
    return (try? bytes.write(to: at)).map { [at.path] }
  }
}
/// The whole talk takes what he drops, and says so while it is over it.
struct Drops: ViewModifier {
  @Environment(Page.self) private var page
  func body(content: Content) -> some View {
    @Bindable var page = page
    content.onDrop(of: [.fileURL, .image], isTargeted: $page.drops) { _ in
      guard let files = Board.files(Board.dragged) else { return false }
      page.brings(files); page.takesKeys?(); return true
    }.overlay {
      if page.drops {
        RoundedRectangle(cornerRadius: 16).fill(.tint.opacity(0.06)).strokeBorder(.tint, lineWidth: 2).padding(8).allowsHitTesting(false)
          .overlay { Label("Add to your message", systemImage: "plus").font(.system(size: 14, weight: .medium)).pad(16, 10).glassEffect(.regular, in: .capsule).allowsHitTesting(false) }
      }
    }
  }
}
