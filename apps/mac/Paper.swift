import AppKit
import SwiftUI

/// What `shared` takes from this system: the text that a person marks, what scrolls it, and what draws a view.
typealias Seen = NSView
typealias Scrolls = NSScrollView
typealias Drawn = NSViewRepresentable
extension NSView { func settles() { layoutSubtreeIfNeeded() } }
extension NSScrollView {
  var inner: NSView { documentView! }
  var whole: CGSize { inner.frame.size }
  /// What of its page no bar covers.
  var sight: NSRect { let all = contentView.bounds, off = contentInsets; return NSRect(x: all.minX + off.left, y: all.minY + off.top, width: all.width - off.left - off.right, height: all.height - off.top - off.bottom) }
  func moves(_ x: CGFloat, _ y: CGFloat) { let clip = contentView; clip.scroll(to: clip.constrainBoundsRect(clip.bounds.offsetBy(dx: x, dy: y)).origin); reflectScrolledClipView(clip) }
}
/// Words that a person marks over all their paragraphs, looks up and copies, as in every text of the system.
struct Words: NSViewRepresentable {
  let words: NSAttributedString
  var hugs = false, gutter: Gutter?
  @Environment(Page.self) private var page
  @Environment(\.inside) private var inside
  func makeNSView(context: Context) -> Paper { Paper(page) }
  func updateNSView(_ paper: Paper, context: Context) { paper.inside = inside?.id; paper.takes(words, gutter) }
  func sizeThatFits(_ proposal: ProposedViewSize, nsView paper: Paper, context: Context) -> CGSize? {
    let need = paper.needs(hugs ? .infinity : proposal.width ?? .infinity)
    return CGSize(width: hugs || proposal.width == nil || proposal.width == .infinity ? need.width : proposal.width!, height: need.height)
  }
}
final class Paper: NSTextView, NSTextViewDelegate {
  weak var page: Page?
  var inside: String?
  var lays: NSLayoutManager { layoutManager! }
  var room: NSTextContainer { textContainer! }
  var signs: NSTextStorage { textStorage! }
  var gutter: Gutter? { didSet { textContainer!.widthTracksTextView = gutter == nil; sizes = [:]; fits(); needsDisplay = true } }
  /// Where each line begins, the one under the mouse, and those over which he draws at their numbers.
  var begins = [0], over: Int?, from: Int?, picks: ClosedRange<Int>?
  private var beside: CGFloat { (gutter?.wide ?? 0) + (gutter?.trail ?? 0) }
  convenience init(_ page: Page) {
    self.init(usingTextLayoutManager: false)  // the older layout alone says where each line stands
    self.page = page
    textContainer!.lineFragmentPadding = 0; isVerticallyResizable = false
    drawsBackground = false; isEditable = false; isSelectable = true; delegate = self
    linkTextAttributes = [.cursor: NSCursor.pointingHand]
    setContentHuggingPriority(.defaultLow, for: .horizontal)
    addTrackingArea(NSTrackingArea(rect: .zero, options: [.mouseMoved, .mouseEnteredAndExited, .activeInKeyWindow, .inVisibleRect], owner: self))
  }
  func sets(_ words: NSAttributedString) { signs.setAttributedString(words); sizes = [:]; needsDisplay = true }
  override var textContainerOrigin: NSPoint { NSPoint(x: gutter?.wide ?? 0, y: 0) }
  /// Another size needs all of it drawn anew: what was drawn before it stood in the old one.
  override func setFrameSize(_ size: NSSize) { let was = frame.size; super.setFrameSize(size); if size != was { fits(); needsDisplay = true } }
  private func fits() { if gutter != nil, frame.width > beside { textContainer!.size = NSSize(width: frame.width - beside, height: .greatestFiniteMagnitude) } }
  func needs(_ wide: CGFloat) -> CGSize {
    guard let room = textContainer, let lays = layoutManager else { return .zero }
    if let known = sizes[wide] { return known }
    // With no end to its width each line would count as wide as the room.
    let most = ceil(attributedString().size().width) + 1, had = room.size, own = max(min(wide - beside, most), 1)
    room.size = NSSize(width: own, height: .greatestFiniteMagnitude)
    lays.ensureLayout(for: room)
    let need = CGSize(width: own + beside, height: ceil(lays.usedRect(for: room).height))
    room.size = frame.width > beside ? NSSize(width: frame.width - beside, height: had.height) : had  // it was only asked, and stands as wide as before
    sizes[wide] = need
    return need
  }
  /// How large its words are in each width for which that was asked.
  var sizes: [CGFloat: CGSize] = [:]

  override func draw(_ dirty: NSRect) {
    // All of its own comes before the words: behind them the system shows none of it.
    let places = paints(dirty, picks)
    if inside != nil, let over, let place = places[over], let gutter, !gutter.rows[over].on.isEmpty {
      let plus = NSRect(x: gutter.trail, y: place.minY + 1, width: 17, height: 17)
      Ink.filled.setFill(); NSBezierPath(roundedRect: plus, xRadius: 5, yRadius: 5).fill()
      Ink.white.setFill(); NSRect(x: plus.midX - 4.5, y: plus.midY - 0.75, width: 9, height: 1.5).fill(); NSRect(x: plus.midX - 0.75, y: plus.midY - 4.5, width: 1.5, height: 9).fill()
    }
    super.draw(dirty)
  }
  private func number(_ event: NSEvent) -> Int? { number(convert(event.locationInWindow, from: nil)) }
  override func mouseMoved(with event: NSEvent) {
    let now = number(event)
    if now != over { over = now; needsDisplay = true }
    if now != nil { NSCursor.pointingHand.set() } else { super.mouseMoved(with: event) }
  }
  override func mouseExited(with event: NSEvent) { if over != nil { over = nil; needsDisplay = true }; super.mouseExited(with: event) }
  override func mouseDown(with event: NSEvent) {
    guard let n = number(event) else { return super.mouseDown(with: event) }
    from = n; picks = n...n; needsDisplay = true
  }
  override func mouseDragged(with event: NSEvent) {
    guard let from else { return super.mouseDragged(with: event) }
    if inside != nil { let n = line(min(max(convert(event.locationInWindow, from: nil).y, 0), bounds.height - 1)); picks = min(from, n)...max(from, n); needsDisplay = true }
  }
  override func mouseUp(with event: NSEvent) {
    guard from != nil, let those = picks, let gutter else { return super.mouseUp(with: event) }
    from = nil; picks = nil; needsDisplay = true
    let first = gutter.rows[those.lowerBound].on, last = gutter.rows[those.upperBound].on
    if let inside, !last.isEmpty { page?.says("spans", inside, first, last) } else { page?.says("click", first) }
  }
  /// Words that he marked have the menu of the system, and a line that has one of its own that.
  override func menu(for event: NSEvent) -> NSMenu? {
    guard selectedRange().length == 0, let gutter, case let n = line(convert(event.locationInWindow, from: nil).y), gutter.rows.indices.contains(n), !gutter.rows[n].on.isEmpty else { return super.menu(for: event) }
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
