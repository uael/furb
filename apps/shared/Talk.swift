import SwiftUI

/// Each row has its true height, which a lazy stack only guesses. They stand in blocks, so a word that comes measures its own block alone.
struct TalkRows: View {
  @Environment(Page.self) private var page
  @Environment(\.letters) private var letters
  var body: some View {
    VStack(alignment: .leading, spacing: letters.words * 1.1) {
      if page.talk.more { ProgressView().controlSize(.small).frame(maxWidth: .infinity) }
      ForEach(page.talk.blocks) { one in BlockOf(keys: one.keys) }
      if page.talk.rows.isEmpty { each(page.head.first) { Tree(node: $1) }.padding(.top, 40) }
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
          RowOf(box: box).background { Ground(key: key) }.overlay(alignment: .top) { if key == page.talk.new { Parting(line: Line(how: How(), pieces: [Piece("New", "bold accent")])).frame(height: 0).offset(y: letters.words * -0.55) } }.id(key)
        }
      }
    }
  }
}
private struct RowOf: View {
  let box: Box<Node?>
  var body: some View { if let node = box.it { Tree(node: node) } }
}

/// How a session stands, by form and not by color alone.
struct Stands: View {
  let how: String, unread: Bool
  var body: some View {
    switch how {
    case "asks": Image(systemName: "questionmark.circle.fill").foregroundStyle(.white, Color.filled).accessibilityLabel("asks you")
    case "works", "opens": ProgressView().controlSize(.small).scaleEffect(phone ? 0.9 : 0.75).accessibilityLabel("works")
    case "halted": Image(systemName: "exclamationmark.triangle.fill").foregroundStyle(.yellow).accessibilityLabel("cannot go on")
    case "paused", "waits": Sign(piece: Piece("", "faint icon-\(how)"))
    default: if unread { Circle().fill(.blue).frame(width: 8, height: 8).accessibilityLabel("ended, not read yet").accessibilityAddTraits(.isImage) } else { Color.clear }
    }
  }
}
func ago(_ at: Double, _ now: Date) -> String {
  let past = Int(now.timeIntervalSince1970 - at)
  return past < 60 ? "now" : past < 3600 ? "\(past / 60)m" : past < 86400 ? "\(past / 3600)h" : "\(past / 86400)d"
}

/// As high as what it holds. In less room it scrolls, and a bar says how much is left.
struct Long<Held: View>: View {
  var least: CGFloat = 0
  @ViewBuilder let held: Held
  @State private var seen: ScrollGeometry?
  var body: some View {
    Hugs(least: least) {
      ScrollView { held }.scrollBounceBehavior(.basedOnSize).scrollIndicators(.never)
        .onScrollGeometryChange(for: ScrollGeometry.self) { $0 } action: { seen = $1 }
        .overlay(alignment: .topTrailing) {
          if let at = seen?.visibleRect, case let part = at.height / seen!.contentSize.height, part < 0.99 { Capsule().fill(.tertiary).frame(width: 3, height: at.height * part).offset(x: 9, y: at.minY * part) }
        }
    }
  }
}
struct Ask: View {
  let card: Card
  /// In less room than it needs the question scrolls apart from its answers, and these stay in sight.
  let high: CGFloat
  @Environment(Page.self) private var page
  @Environment(\.letters) private var letters
  var body: some View {
    Hugs(most: high) {
      VStack(alignment: .leading, spacing: 14) {
        if let asks = card.asks { Long(least: high / 3) { Tree(node: asks).environment(\.letters, Letters(words: letters.words + 1.5, code: letters.code)) } }
        if !card.final.isEmpty { Label(card.final, systemImage: "exclamationmark.triangle").foregroundStyle(Color(Ink.warn)).sized(letters.words - 1) }
        if !card.answers.isEmpty { let rows = { most in VStack(spacing: 8) { each(card.answers) { row($0, $1, most) } } }; ViewThatFits(in: .vertical) { rows(nil); rows(2); ScrollViewReader { to in Long { rows(2) }.onChange(of: card.lit, initial: true) { _, at in Task { to.scrollTo(at) } } } }.layoutPriority(1) }
      }
    }
  }
  private func row(_ n: Int, _ answer: Card.Answer, _ most: Int?) -> some View {
    // A finger that scrolls or reads could answer: a phone marks a weighed one first, and a button below sends it. With no weights the answer is the button.
    let on = card.many ? card.marked.contains(n) : card.lit == n && (card.gave || !phone || card.submits), plain = phone && !card.submits && !on, form = card.many ? "square" : "circle", sign = on ? "checkmark.\(form).fill" : form
    return Button { if !phone || card.many || !on { page.answers(n) } } label: {
      HStack(alignment: .firstTextBaseline, spacing: 10) {
        if !plain { Image(systemName: sign).foregroundStyle(on ? Color.accent : .faint).sized(letters.words + 2) }
        VStack(alignment: .leading, spacing: 5) {
          HStack(alignment: .firstTextBaseline) { Text(answer.name).fontWeight(plain ? .semibold : .medium).foregroundStyle(plain ? Color.accent : .primary); Spacer(); Text(answer.weighs).foregroundStyle(.secondary).monospacedDigit() }
          if on, let whole = answer.whole { Tree(node: whole).environment(\.letters, Letters(words: letters.words - 1, code: letters.code)).allowsHitTesting(!card.many) }
          else if !answer.says.blank { Text(letters.text(answer.says.close, size: letters.words - 1, ink: .dim)).lineLimit(on ? nil : most).fixedSize(horizontal: false, vertical: true) }
          if on, let shows = answer.shows { Long(least: high / 3) { Tree(node: shows) } }
        }.sized(letters.words).multilineTextAlignment(.leading).wide()
      }.padding(12).contentShape(.rect)
    }.buttonStyle(.plain).accessibilityValue(on ? "chosen \(answer.says.text)" : "")
      .background(on ? Color.accent.opacity(0.1) : .wash, in: .rect(cornerRadius: 12)).modifier(Lights(round: 12))
      .overlay { RoundedRectangle(cornerRadius: 12).strokeBorder(on ? Color.accent : .clear, lineWidth: 1.5) }
  }
}

/// What he asked, once it stands above what he sees.
struct Edges: View {
  @Environment(Page.self) private var page
  @Environment(\.letters) private var letters
  var body: some View {
    VStack(spacing: 0) {
      if let asked = page.above, page.finds == nil {
        Button { page.presses("asked_above \(asked[0])") } label: { HStack(spacing: 10) { Text(asked[1]).lineLimit(1); Spacer(); Text(asked[2]).monospacedDigit() }.font(.callout).foregroundStyle(.secondary).padding(.vertical, 8).mid(letters.line).background(.background) }.help("Go to this message")
        Divider()
      }
      Spacer()
    }.buttonStyle(.plain)
  }
}
/// In a strip of its own over the field, so it hides no line.
struct Below: View {
  @Environment(Page.self) private var page
  @Environment(\.letters) private var letters
  var body: some View {
    Color.clear.frame(height: phone ? 50 : 38).overlay {
      if let new = page.below {
        let left = Int(page.left / letters.high)
        Button { page.key("ctrl+end") } label: { HStack(spacing: 10) { Label(new ? "New below" : left > 1 ? "\(left) more lines" : "To the end", systemImage: "arrow.down").fixedSize(); if !page.talk.asks.isEmpty { Text(page.talk.asks).foregroundStyle(.primary).lineLimit(1) } }.pad(14, phone ? 11 : 7).paper(.capsule) }
          .fontWeight(.semibold).foregroundStyle(new ? Color.accent : .secondary).buttonStyle(.plain)
      }
    }
  }
}
/// Where he stands in the talk. Nothing else moves the page.
@MainActor final class Reads: NSObject {
  private var follows = true
  /// Where furb brings him, until the page rests there. Then the first line at its upper edge keeps its place, at another width too: a row can be taller than the window.
  private var led: Goes?, from: CGFloat = 0  // where the row stood that he opens: it goes up only as far as that needs
  private struct Line { weak var paper: Paper?; let at: Int, off: CGFloat }
  private var lines: [Line] = [], own = false, was: CGFloat = 0, sized: [CGSize] = [], rest: Task<Void, Never>?, hears: [NSKeyValueObservation] = []
  private weak var ground: Ground.Plain?
  private let rows = NSMapTable<NSString, Ground.Plain>.strongToWeakObjects()
  /// What furb heard last, for how many rows it was asked for older ones, and in each session where the last row in his sight ended: there he comes back to it, though the page got lower as he left.
  private var said = "", asked = 0, stood: [String: CGFloat] = [:]
  private var past: Set<String> = []  // words over which he went on
  private unowned let page: Page
  init(_ page: Page) { self.page = page }
  private var view: Scrolls? { ground?.enclosingScrollView }

  func turns(_ by: CGFloat) { if let view { view.moves(0, by * (view.sight.height - 40)) } }
  func goes(_ to: Goes) {
    if let view { from = row(to.key).minY - view.sight.minY }
    follows = to.key.isEmpty || !page.talk.rows.contains(to.key); led = follows ? nil : to; lines = []
    leads()
  }
  /// The talk, or the row where furb brings him, has another size before anything is drawn in it: a text can still stand as in the old one.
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
        hears = [view.observe(\.contentOffset) { [weak self] _, _ in MainActor.assumeIsolated { self?.moved() } }, view.observe(\.contentSize) { [weak self] _, _ in MainActor.assumeIsolated { if let one = self?.ground { self?.laid(one) } } }]
        #endif
      }
    }
    if let view, one === ground { sized = sizes(view) }
    leads()
  }
  /// Brings the page to its place, once all rows stand in it. What it goes by stays until his hand moves the page: a line chosen on the way would be of a text that is not laid out yet.
  @objc func leads() {
    guard let view, sizes(view)[0] == sized.first else { return }
    places(view); sized = sizes(view); was = view.sight.minY; rests(8)
  }
  @discardableResult private func places(_ view: Scrolls) -> Bool {
    own = true; defer { own = false }
    if follows { stops(view) }
    if follows { view.moves(0, short(view)) } else if let led {
      if led.how == "hit", let shows = page.shows { return shows() }
      let at = row(led.key); if at.isNull { return false }
      view.moves(0, led.how == "end" ? at.maxY - (stood["\(page.head.id) \(led.key)"].map { view.sight.minY + $0 } ?? view.sight.maxY) : at.minY - view.sight.minY - (led.how == "said" ? 60 : led.how == "stays" ? from : led.how == "opens" ? max(24 - at.height, min(from, max(24, view.sight.height - at.height - 72))) : 24))
    } else if let line = lines.first(where: { $0.paper?.window != nil }) { view.moves(0, high(line.paper!, line.at) - line.off - view.sight.minY) }
    return true
  }
  /// New words that do not fit stop at their first line, under what he asked where that stands close above them.
  private func stops(_ view: Scrolls) {
    for says in page.talk.says where !past.contains(says) {
      let at = row(says); if at.isNull { continue }
      let asked = page.talk.asked.last { (0..<view.sight.height / 3).contains(at.minY - row($0[0]).minY) }?[0]
      if at.maxY - (asked.map(row)?.minY ?? at.minY - 36) + 24 > view.sight.height { follows = false; led = Goes(key: asked ?? says, how: asked == nil ? "said" : "top"); return }
    }
  }
  /// A new size moves the page too, and one of the talk alone up to its ends. Who goes down to the last lines wants to stay there, and who goes up a little to leave them.
  @objc private func moved() {
    guard let view, !own, case let y = view.sight.minY, abs(y - was) > 0.5 else { return }  // a phone rounds it
    let down = y > was, short = short(view), now = sizes(view)
    if now[0] == sized[0] ? now[1] != sized.last : short < 1 || y < 1 { return leads() }
    led = nil; follows = short < (down ? 40 : 1)
    if down, follows { past = Set(page.talk.says) }
    stands(view); rests(8)
  }
  private func row(_ key: String) -> CGRect { rows.object(forKey: key as NSString).flatMap { $0.enclosingScrollView === view ? $0.convert($0.bounds, to: view?.inner) : nil } ?? .null }
  private func rests(_ more: Int) {
    if let view, led == nil, page.talk.more, asked != page.talk.rows.count, view.sight.minY < view.sight.height * 3 { asked = page.talk.rows.count; page.says("older") }
    rest?.cancel()
    rest = Task {
      try? await Task.sleep(for: .milliseconds(60))
      guard !Task.isCancelled, let view else { return }
      if sizes(view) != sized { return leads() }
      if led != nil, more > 0, !places(view) { return rests(more - 1) }
      // An end that came up to him, as work that is over leaves the page, is no wish of his.
      if short(view) < (led == nil ? 1 - view.sight.minY : 40) { follows = true }
      led = nil
      if lines.isEmpty || lines.contains(where: { $0.paper?.window == nil }) { stands(view) }
      let id = page.head.id, rows = page.talk.rows
      if rows.isEmpty { page.below = nil; page.above = nil }
      // The last row in his sight. At its end furb hears each one that comes.
      guard ground?.of == id, let last = rows.last(where: { row($0).minY < view.sight.maxY - 8 }) else { return }
      page.below = follows || short(view) < 1 ? nil : rows.drop { $0 != last }.dropFirst().contains(where: page.talk.says.contains)
      page.left = last == rows.last ? short(view) : 0
      page.above = page.talk.asked.last { row($0[0]).minY < view.sight.maxY }.flatMap { row($0[0]).maxY < view.sight.minY ? $0 : nil }
      stood["\(id) \(last)"] = row(last).maxY - view.sight.minY
      let now = "\(follows) \(last)"
      if now != said || page.talk.unread { said = now; page.says("sees", follows ? "" : last, last) }
    }
  }
  private func sizes(_ view: Scrolls) -> [CGSize] { [view.whole, view.sight.size] }
  private func short(_ view: Scrolls) -> CGFloat { page.talk.rows.isEmpty ? 0 : view.whole.height - view.sight.maxY }
  private func stands(_ view: Scrolls) {
    was = view.sight.minY; lines = []
    if follows { return }
    let those = view.inner.inside(Paper.self).map { ($0, was - $0.convert(CGPoint.zero, to: view.inner).y) }
    lines = those.filter { $1 + 4 < $0.bounds.height && $0.signs.length > 0 }.sorted { $0.1 > $1.1 }.prefix(6).map { paper, above in
      let at = paper.lays.characterIndexForGlyph(at: paper.lays.glyphIndex(for: CGPoint(x: 1, y: max(above, 0) + 4), in: paper.room))
      return Line(paper: paper, at: at, off: high(paper, at) - was)
    }
  }
  private func high(_ paper: Paper, _ at: Int) -> CGFloat {
    paper.superview?.settles()
    return paper.convert(paper.lays.row(min(at, paper.signs.length - 1)).origin, to: view!.inner).y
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
  func plain() -> Plain { let one = Plain(); one.key = key; one.of = page.head.id; one.reads = page.reads; return one }
}
