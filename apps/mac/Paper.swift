import AppKit
import SwiftUI

typealias Ink = NSColor
typealias Face = NSFont
typealias Outline = NSBezierPath
typealias Seen = NSView
typealias Scrolls = NSScrollView
typealias Drawn = NSViewRepresentable
nonisolated let phone = false
extension Ink {
  nonisolated static let words = labelColor, dim = secondaryLabelColor
  nonisolated static func each(_ light: UInt32, _ dark: UInt32, _ deep: CGFloat = 1) -> Ink { Ink(name: nil) { Ink($0.bestMatch(from: [.aqua, .darkAqua]) == .darkAqua ? dark : light).withAlphaComponent(deep) } }
}
extension Image {
  static func of(_ bytes: Data) -> Image? { NSImage(data: bytes).map { Image(nsImage: $0) } }
  nonisolated static func sign(_ name: String, _ size: CGFloat, _ ink: Ink) -> NSImage? {
    NSImage(systemSymbolName: signs[name] ?? name, accessibilityDescription: name)?.withSymbolConfiguration(.init(pointSize: size, weight: .regular).applying(.init(paletteColors: [ink])))
  }
}
extension Ground {
  func makeNSView(context: Context) -> Plain { plain() }
  func updateNSView(_: Plain, context: Context) {}
}
func copies(_ words: String) { NSPasteboard.general.clearContents(); NSPasteboard.general.setString(words, forType: .string) }
extension NSView { func settles() { layoutSubtreeIfNeeded() } }
extension NSScrollView {
  var inner: NSView { documentView! }
  var whole: CGSize { inner.frame.size }
  var sight: NSRect { let all = contentView.bounds, off = contentInsets; return NSRect(x: all.minX + off.left, y: all.minY + off.top, width: all.width - off.left - off.right, height: all.height - off.top - off.bottom) }
  func moves(_ x: CGFloat, _ y: CGFloat) { let clip = contentView; clip.scroll(to: clip.constrainBoundsRect(clip.bounds.offsetBy(dx: x, dy: y)).origin); reflectScrolledClipView(clip) }
}
extension NSTextView {
  var lays: NSLayoutManager { layoutManager! }
  var room: NSTextContainer { textContainer! }
  var signs: NSTextStorage { textStorage! }
  func high(_ wide: CGFloat) -> CGFloat {
    if room.size.width != wide { room.size = NSSize(width: wide, height: .greatestFiniteMagnitude) }
    lays.ensureLayout(for: room)
    return ceil(lays.usedRect(for: room).height)
  }
}
struct Words: NSViewRepresentable {
  let words: NSAttributedString
  var hugs = false, gutter: Gutter?
  @Environment(Page.self) private var page
  @Environment(\.inside) private var inside
  func makeNSView(context: Context) -> Paper { Paper(page) }
  func updateNSView(_ paper: Paper, context: Context) { paper.inside = inside?.id; paper.takes(words, gutter) }
  func sizeThatFits(_ proposal: ProposedViewSize, nsView paper: Paper, context: Context) -> CGSize? {
    let wide = hugs ? .infinity : proposal.width ?? .infinity, need = paper.needs(wide)
    return CGSize(width: wide == .infinity ? need.width : wide, height: need.height)
  }
}
final class Paper: NSTextView, NSTextViewDelegate {
  weak var page: Page?
  var inside: String?
  var gutter: Gutter? { didSet { room.widthTracksTextView = gutter == nil; sizes = [:]; fits(); needsDisplay = true } }
  /// Where each line begins, and those marked at the numbers.
  var begins = [0], from: Int?
  var over: Int? { didSet { if over != oldValue { needsDisplay = true } } }
  var picks: ClosedRange<Int>? { didSet { needsDisplay = true } }
  private var beside: CGFloat { (gutter?.wide ?? 0) + (gutter?.trail ?? 0) }
  convenience init(_ page: Page) {
    self.init(usingTextLayoutManager: false)  // the older layout alone says where each line stands
    self.page = page
    room.replaceLayoutManager(Lays()); lays.usesFontLeading = false  // or a sign of another font makes its row higher
    room.lineFragmentPadding = 0; isVerticallyResizable = false
    drawsBackground = false; isEditable = false; isSelectable = true; delegate = self
    linkTextAttributes = [.cursor: NSCursor.pointingHand]
    setContentHuggingPriority(.defaultLow, for: .horizontal)
    addTrackingArea(.init(rect: .zero, options: [.mouseMoved, .mouseEnteredAndExited, .activeInKeyWindow, .inVisibleRect], owner: self))
  }
  func sets(_ words: NSAttributedString) { signs.setAttributedString(words); sizes = [:]; needsDisplay = true }
  override var textContainerOrigin: NSPoint { NSPoint(x: gutter?.wide ?? 0, y: 0) }
  override func setFrameSize(_ size: NSSize) { let was = frame.size; super.setFrameSize(size); if size != was { fits(); needsDisplay = true } }
  private func fits() { if frame.width > beside { room.size = NSSize(width: frame.width - beside, height: .greatestFiniteMagnitude) } }
  func needs(_ wide: CGFloat) -> CGSize {
    if let known = sizes[wide] { return known }
    // With no end to its width each line would count as wide as the room.
    let most = ceil(attributedString().size().width) + 1, had = room.size, own = max(wide == .infinity ? most : wide - beside, 1), need = CGSize(width: own + beside, height: high(own))
    room.size = had; fits()  // only asked, it stays as wide
    sizes[wide] = need
    return need
  }
  var sizes: [CGFloat: CGSize] = [:]

  override func draw(_ dirty: NSRect) {
    // All of its own comes before the words: behind them the system shows none of it.
    let places = paints(dirty, picks)
    if inside != nil, let over, let place = places[over], let gutter, !gutter.rows[over].on.isEmpty {
      NSImage(systemSymbolName: "plus.square.fill", accessibilityDescription: nil)!.withSymbolConfiguration(.init(paletteColors: [.white, .filled]))!.draw(in: NSRect(x: gutter.trail, y: place.minY + 1, width: 17, height: 17))
    }
    super.draw(dirty)
  }
  private func number(_ event: NSEvent) -> Int? { number(convert(event.locationInWindow, from: nil)) }
  override func mouseMoved(with event: NSEvent) {
    over = number(event)
    if over != nil { NSCursor.pointingHand.set() } else { super.mouseMoved(with: event) }
  }
  override func mouseExited(with event: NSEvent) { over = nil; super.mouseExited(with: event) }
  override func mouseDown(with event: NSEvent) {
    guard let n = number(event) else { return super.mouseDown(with: event) }
    from = n; picks = n...n
  }
  override func mouseDragged(with event: NSEvent) {
    guard let from else { return super.mouseDragged(with: event) }
    if inside != nil { let n = line(min(max(convert(event.locationInWindow, from: nil).y, 0), bounds.height - 1)); picks = min(from, n)...max(from, n) }
  }
  override func mouseUp(with event: NSEvent) {
    guard let those = picks, let gutter else { return super.mouseUp(with: event) }
    from = nil; picks = nil
    let first = gutter.rows[those.lowerBound].on, last = gutter.rows[those.upperBound].on
    if let inside, !last.isEmpty { page?.says("spans", inside, first, last) } else { page?.presses(first) }
  }
  /// Words that he marked have the menu of the system, and a line that has one of its own that.
  override func menu(for event: NSEvent) -> NSMenu? {
    guard selectedRange().length == 0, let gutter, let n = number(CGPoint(x: 0, y: convert(event.locationInWindow, from: nil).y)) else { return super.menu(for: event) }
    page?.holds(inside); page?.says("menu", gutter.rows[n].on, 0, 0)
    return nil
  }
  func textView(_ view: NSTextView, clickedOnLink link: Any, at place: Int) -> Bool {
    guard let to = link as? URL else { return false }
    if let name = to.press { page?.presses(name, in: inside) } else { NSWorkspace.shared.open(to) }
    return true
  }
  override func scrollWheel(with event: NSEvent) { nextResponder?.scrollWheel(with: event) }
}
