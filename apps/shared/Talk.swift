import SwiftUI

/// Each row has its true height, so no way through the talk rests on a guess. They stand in blocks, so a word that comes measures its own block alone.
struct TalkRows: View {
  @Environment(Page.self) private var page
  @Environment(\.letters) private var letters
  var body: some View {
    VStack(alignment: .leading, spacing: letters.words * 1.1) {
      if page.talk.more { ProgressView().controlSize(.small).frame(maxWidth: .infinity) }
      ForEach(page.talk.blocks) { one in BlockOf(keys: one.keys) }
      if page.talk.rows.isEmpty, !page.head.first.isEmpty { each(page.head.first) { Tree(node: $1) }.padding(.top, 40) }
    }
  }
}
private struct BlockOf: View {
  let keys: [String]
  @Environment(Page.self) private var page
  @Environment(\.letters) private var letters
  var body: some View {
    VStack(alignment: .leading, spacing: letters.words * 1.1) {
      ForEach(keys, id: \.self) { key in
        if let box = page.rows[key] {
          // The mark stands in the gap between two rows, so nothing moves as it comes and goes.
          RowOf(box: box).environment(\.letters, seeks(key)).background { Ground(key: key) }.overlay(alignment: .top) { if key == page.talk.new { Parting(line: Line(how: How(Said(nil)), pieces: [Piece("New", "bold accent")])).frame(height: 0).offset(y: letters.words * -0.55) } }.id(key)
        }
      }
    }
  }
  private func seeks(_ key: String) -> Letters { var one = letters; one.seeks = page.talk.seeks; one.hit = page.talk.hit == key ? page.talk.nth : nil; return one }
}
private struct RowOf: View {
  let box: Box<Node?>
  var body: some View { if let node = box.it { Tree(node: node) } }
}

/// How a session stands, told by its form too and not by its color alone.
struct Stands: View {
  let how: String, unread: Bool
  var body: some View {
    switch how {
    case "asks": Image(systemName: "questionmark.circle.fill").foregroundStyle(.white, Color.filled).accessibilityLabel("asks you")
    case "works", "opens": ProgressView().controlSize(.small).scaleEffect(phone ? 0.9 : 0.75).accessibilityLabel("works")
    case "waits": Image(systemName: "clock").foregroundStyle(.secondary).accessibilityLabel("waits")
    case "halted": Image(systemName: "exclamationmark.triangle.fill").foregroundStyle(.yellow).accessibilityLabel("cannot go on")
    case "paused": Image(systemName: "pause.circle").foregroundStyle(.tertiary).accessibilityLabel("paused")
    default: if unread { Circle().fill(.blue).frame(width: 8, height: 8).accessibilityLabel("ended, not read yet").accessibilityAddTraits(.isImage) } else { Color.clear }
    }
  }
}
/// How long ago, in as few letters as a list has room for.
func ago(_ at: Double, _ now: Date) -> String {
  let past = max(0, now.timeIntervalSince1970 - at)
  return past < 60 ? "now" : past < 3600 ? "\(Int(past / 60))m" : past < 86400 ? "\(Int(past / 3600))h" : "\(Int(past / 86400))d"
}

/// A question with its answers, each with what speaks for it and against it.
struct Ask: View {
  let card: Card
  @Environment(Page.self) private var page
  @Environment(\.letters) private var letters
  var body: some View {
    VStack(alignment: .leading, spacing: 14) {
      if let asks = card.asks { Tree(node: asks).environment(\.letters, Letters(words: letters.words + 1.5, code: letters.code)) }
      if !card.final.isEmpty { Label(card.final, systemImage: "exclamationmark.triangle").foregroundStyle(Color(Ink.warn)).font(.system(size: letters.words - 1)) }
      if !card.answers.isEmpty { VStack(spacing: 8) { each(card.answers) { row($0, $1) } } }
    }
  }
  /// What speaks for it and against it, by the sign at the head of its line.
  private func sides(_ all: AttributedString) -> AttributedString {
    var all = all
    for (sign, ink) in [("\n+ ", Ink.good), ("\n- ", .bad)] {
      var from = all.startIndex
      while let at = all[from...].range(of: sign) { all[at].foregroundColor = Color(ink); from = at.upperBound }
    }
    return all
  }
  private func row(_ n: Int, _ answer: Card.Answer) -> some View {
    // A finger that scrolls or reads could answer: a phone marks a weighed one first, and a button below sends it. With no weights the answer is the button.
    let plain = phone && !card.submits, on = !plain && (card.many ? card.marked.contains(n) : card.lit == n), sign = card.many ? (on ? "checkmark.square.fill" : "square") : (on ? "checkmark.circle.fill" : "circle")
    return Button { if !phone || card.many || !on { page.says("click", "answer \(card.key) \(n + 1)") } } label: {
      HStack(alignment: .firstTextBaseline, spacing: 10) {
        if !plain { Image(systemName: sign).foregroundStyle(on ? Color.accent : .faint).font(.system(size: letters.words + 2)) }
        VStack(alignment: .leading, spacing: 5) {
          HStack(alignment: .firstTextBaseline) { Text(["yes", "no"].contains(answer.name) ? answer.name.capital : answer.name).fontWeight(plain ? .semibold : .medium).foregroundStyle(plain ? Color.accent : .primary).multilineTextAlignment(.leading); Spacer(); Text(answer.weighs).foregroundStyle(.tertiary).monospacedDigit().help("Its weight, of 100") }
          if !answer.says.blank { Text(sides(letters.text(answer.says, size: letters.words - 1, ink: .dim))).lineLimit(on ? nil : 2).multilineTextAlignment(.leading) }
          if on, let shows = answer.shows { Tree(node: shows) }
        }.font(.system(size: letters.words)).frame(maxWidth: .infinity, alignment: .leading)
      }.padding(12).contentShape(.rect)
    }.buttonStyle(.plain)
      .background(on ? Color.accent.opacity(0.1) : .wash, in: .rect(cornerRadius: 12))
      .overlay { RoundedRectangle(cornerRadius: 12).strokeBorder(on ? Color.accent : .clear, lineWidth: 1.5) }
  }
}

/// Where he stands in the talk. Nothing else moves the page, so each move that is not its own is one of his hand, however he makes it.
@MainActor final class Reads: NSObject {
  /// Whether he reads the end, which then stays in sight.
  private(set) var follows = true
  /// Where furb brings him, until the page rests there. Then the first line at its upper edge that is still there keeps its place, whatever changes above it, and at another width. No row can lead: one can be taller than the window.
  private var led: Talk.Goes?
  private struct Line { weak var paper: Paper?; let at: Int, off: CGFloat }
  private var lines: [Line] = [], own = false, was: CGFloat = 0, sized: [CGSize] = [], rest: Task<Void, Never>?, hears: [NSKeyValueObservation] = []
  private weak var ground: Ground.Plain?
  private let rows = NSMapTable<NSString, Ground.Plain>.strongToWeakObjects()
  /// What furb heard last, for how many rows it was asked for older ones, and in each session the last row that he saw, with how far it went on below.
  private var said = "", asked = 0, stood: [String: (key: String, off: CGFloat)] = [:]
  /// The rows as he read the end, in each session.
  private var newest: [String: [String]] = [:]
  private unowned let page: Page
  init(_ page: Page) { self.page = page }
  private var view: Scrolls? { ground?.enclosingScrollView }

  /// By so many pages, with two lines of the one before.
  func turns(_ by: CGFloat) { if let view { view.moves(0, by * (view.sight.height - 40)) } }
  func goes(_ to: Talk.Goes) {
    follows = to.key.isEmpty || !page.talk.rows.contains(to.key); led = follows ? nil : to; lines = []
    leads()
  }
  /// The whole talk or the row where furb brings him has another size, before anything is drawn in it. A text can still stand there as it did in the old one.
  func laid(_ one: Ground.Plain) {
    if !one.key.isEmpty { rows.setObject(one, forKey: one.key as NSString); if one.key != led?.key { return } } else if ground !== one {
      ground = one; follows = led == nil; said = ""; asked = 0
      if let view {
        #if os(macOS)
        let clip = view.contentView, tells = NotificationCenter.default
        clip.postsBoundsChangedNotifications = true; tells.addObserver(self, selector: #selector(moved), name: NSView.boundsDidChangeNotification, object: clip)
        clip.postsFrameChangedNotifications = true; tells.addObserver(self, selector: #selector(leads), name: NSView.frameDidChangeNotification, object: clip)
        hears = [view.observe(\.contentInsets) { [weak self] _, _ in MainActor.assumeIsolated { self?.leads() } }]
        #else
        hears = [view.observe(\.contentOffset) { [weak self] _, _ in MainActor.assumeIsolated { self?.moved() } }, view.observe(\.contentSize) { [weak self] view, _ in MainActor.assumeIsolated { if let self { self.sized = self.sizes(view); self.leads() } } }]
        #endif
      }
    }
    if let view, one === ground { sized = sizes(view) }
    leads()
  }
  /// Brings the page to its place, but not between a new height and the moment when all rows stand in it. What it goes by stays until his hand moves the page: a line chosen on the way would be one of a text that is not laid out yet.
  @objc func leads() {
    guard let view, sizes(view)[0] == sized.first else { return }
    places(view); sized = sizes(view); was = view.sight.minY; rests(8)
  }
  @discardableResult private func places(_ view: Scrolls) -> Bool {
    own = true; defer { own = false }
    if follows { view.moves(0, short(view)) } else if let led {
      if led.how == "hit", let shows = page.shows { return shows() }
      guard let at = row(led.key) else { return false }
      let had = stood[page.head.id]
      view.moves(0, led.how == "end" ? at.maxY - view.sight.maxY - (had?.key == led.key ? had!.off : 0) : at.minY - view.sight.minY - 24)
    } else if let line = lines.first(where: { $0.paper?.window != nil }) { view.moves(0, high(line.paper!, line.at) - line.off - view.sight.minY) }
    return true
  }
  /// In a new size the system moves the page too, and when that is a new height of the talk up to one of its ends. One who goes down to the last lines wants to stay there, and one who goes up a little wants to leave them.
  @objc private func moved() {
    guard let view, !own, case let y = view.sight.minY, y != was else { return }
    let down = y > was, short = short(view), now = sizes(view)
    if now[1] != sized.last || now[0] != sized[0] && (short < 1 || y < 1) { return leads() }
    led = nil; follows = short < (down ? 40 : 1)
    stands(view); rests(8)
  }
  private func row(_ key: String) -> CGRect? { rows.object(forKey: key as NSString).flatMap { $0.enclosingScrollView === view ? $0.convert($0.bounds, to: view?.inner) : nil } }
  private func rests(_ more: Int) {
    if let view, led == nil, page.talk.more, asked != page.talk.rows.count, view.sight.minY < view.sight.height * 3 { asked = page.talk.rows.count; page.says("older") }
    rest?.cancel()
    rest = Task {
      try? await Task.sleep(for: .milliseconds(60))
      guard !Task.isCancelled, let view else { return }
      if sizes(view) != sized { return leads() }
      if led != nil, more > 0, !places(view) { return rests(more - 1) }
      // An end that came up to him, as work that is over leaves the page, is no wish of his to go on with it.
      if short(view) < (led == nil ? 1 - view.sight.minY : 40) { follows = true }
      led = nil
      if lines.isEmpty || lines.contains(where: { $0.paper?.window == nil }) { stands(view) }
      // The last row in his sight. At its end furb hears each one that comes.
      guard ground?.of == page.head.id, let last = page.talk.rows.last(where: { row($0).map { $0.minY < view.sight.maxY - 8 } == true }) else { return }
      // A new row can stand above the last one, as what a program says that goes on. Older ones come before all that he saw.
      let id = page.head.id, rows = page.talk.rows
      if follows || short(view) < 1 { newest[id] = rows; page.below = nil } else {
        let had = Set(newest[id] ?? rows)
        page.below = rows.drop { !had.contains($0) }.contains { !had.contains($0) }
      }
      stood[id] = (last, row(last)!.maxY - view.sight.maxY)
      if said != "\(follows) \(last)" { said = "\(follows) \(last)"; page.says("sees", follows ? "" : last) }
    }
  }
  private func sizes(_ view: Scrolls) -> [CGSize] { [view.whole, view.sight.size] }
  /// How far below what he sees the end is.
  private func short(_ view: Scrolls) -> CGFloat { view.whole.height - view.sight.maxY }
  private func stands(_ view: Scrolls) {
    let edge = view.sight.minY, all = view.inner
    was = edge; lines = []
    if follows { return }
    let those = all.inside(Paper.self).map { ($0, edge - $0.convert(CGPoint.zero, to: all).y) }
    lines = those.filter { $1 + 4 < $0.bounds.height && $0.signs.length > 0 }.sorted { $0.1 > $1.1 }.prefix(6).map { paper, above in
      let at = paper.lays.characterIndexForGlyph(at: paper.lays.glyphIndex(for: CGPoint(x: 1, y: max(above, 0) + 4), in: paper.room))
      return Line(paper: paper, at: at, off: high(paper, at) - edge)
    }
  }
  private func high(_ paper: Paper, _ at: Int) -> CGFloat {
    paper.superview?.settles()
    return paper.convert(paper.lays.lineFragmentRect(forGlyphAt: paper.lays.glyphIndexForCharacter(at: min(at, paper.signs.length - 1)), effectiveRange: nil).origin, to: view!.inner).y
  }
}
/// Stands behind the whole talk, and with a key behind each row.
struct Ground: Drawn {
  var key = ""
  @Environment(Page.self) private var page
  final class Plain: Seen {
    var key = "", of = "", reads: Reads?
    private var had = CGSize.zero
    private func laid() { if bounds.size != had { had = bounds.size; reads?.laid(self) } }
    #if os(macOS)
    override func layout() { super.layout(); laid() }
    #else
    override func layoutSubviews() { super.layoutSubviews(); laid() }
    #endif
  }
  private func plain() -> Plain { let one = Plain(); one.key = key; one.of = page.head.id; one.reads = page.reads; return one }
  #if os(macOS)
  func makeNSView(context: Context) -> Plain { plain() }
  func updateNSView(_: Plain, context: Context) {}
  #else
  func makeUIView(context: Context) -> Plain { let one = plain(); one.isUserInteractionEnabled = false; return one }
  func updateUIView(_: Plain, context: Context) {}
  #endif
}
