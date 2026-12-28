import SwiftUI

/// Draws what a widget says, each form with the part of the system that a person knows for it.
struct Tree: View {
  let node: Node
  @Environment(\.letters) private var letters
  @Environment(\.plated) private var plated
  var body: some View {
    switch node {
    case .words(let lines): Words(words: letters.page(lines)).frame(maxWidth: letters.line, alignment: .leading)
    case .code(let lines): Code(lines: lines)
    case .fence(let lines): Code(lines: lines, fence: true)
    case .line(let line): Row(line: line)
    case .parting(let line): Parting(line: line)
    case .column(let nodes): VStack(alignment: .leading, spacing: letters.words * (plated ? 0.6 : 0.8)) { each(nodes) { Tree(node: $1).environment(\.letters, letters.past(nodes[..<$0])) } }.frame(maxWidth: .infinity, alignment: .leading)
    case .row(let nodes): HStack(alignment: .firstTextBaseline, spacing: 10) { each(nodes) { Tree(node: $1).environment(\.letters, letters.past(nodes[..<$0])) } }
    case .plate(let how, let node): Plate(how: how, node: node)
    case .cells(let rows): Cells(rows: rows)
    case .field(let hint, let said): Fills(hint: hint, said: said)
    case .picture(let sha, let name, let on, let size): Shot(sha: sha, name: name, on: on, size: size)
    }
  }
}

/// One row that a press opens or that says when it was, with its sign at the left and its facts at the right.
struct Row: View {
  let line: Line
  @Environment(\.letters) private var letters
  @Environment(Page.self) private var page
  @State private var over = false
  var body: some View {
    HStack(alignment: .firstTextBaseline, spacing: 8) {
      ForEach(line.how.lead.signs, id: \.self) { sign in
        if sign.icon == "folded" || sign.icon == "open" { Image(systemName: "chevron.right").font(.system(size: size * 0.75, weight: .semibold)).rotationEffect(.degrees(sign.icon == "open" ? 90 : 0)).foregroundStyle(over ? .secondary : .tertiary).frame(width: size + 2).accessibilityLabel(sign.icon == "open" ? "open" : "folded") }
        else { Sign(piece: sign).font(.system(size: size)).frame(width: size + 2) }
      }
      Text(letters.read(line.pieces.trimmed, size: size)).lineLimit(line.how.cut ? 1 : nil).truncationMode(.tail).lineSpacing(3).frame(maxWidth: .infinity, alignment: .leading)
      Facts(pieces: line.how.right.filter { $0.icon != "open" && $0.icon != "folded" }, size: size)
    }.background { if line.how.fill == "mark" { RoundedRectangle(cornerRadius: 6).fill(Color.accent.opacity(0.16)).padding(.horizontal, -6).padding(.vertical, -3) } }
      .reach(0, phone ? 6 : 0).onHover { over = $0 && !line.how.on.isEmpty }
      .modifier(Pressed(name: line.how.on))
  }
  private var size: CGFloat { letters.words - 1 }
}
/// A press on all of it. What stands in it and does something goes first.
struct Pressed: ViewModifier {
  let name: String
  @Environment(Page.self) private var page
  @Environment(\.inside) private var inside
  func body(content: Content) -> some View {
    if name.isEmpty { content } else {
      content.onTapGesture { page.presses(name, in: inside?.id) }.accessibilityElement(children: .combine).accessibilityAddTraits(.isButton).accessibilityAction { page.presses(name, in: inside?.id) }
        #if os(macOS)
        .overlay { RightPress { page.holds(inside?.id); page.says("menu", name, 0, 0) } }
        #endif
    }
  }
}
struct Facts: View {
  let pieces: [Piece], size: CGFloat
  var ink = Ink.words
  @Environment(\.letters) private var letters
  @Environment(Page.self) private var page
  var body: some View {
    each(pieces.groups) { _, group in
      let on = group[0].on, words = group.words.map { Piece($0.text, $0.look) }
      let all = HStack(spacing: 4) { ForEach(group.signs, id: \.self) { Sign(piece: $0) }; if !words.isEmpty { Text(letters.text(words, size: size - 1, ink: ink)).monospacedDigit() } }.lineLimit(1)
      if on == "key esc" { Button("Close", systemImage: "xmark") { page.says("click", on) }.labelStyle(.iconOnly).small(14, 14).foregroundStyle(.secondary) }
      else if on.isEmpty || on.hasPrefix("tell ") { all.help(told(on)) }
      else { Button { page.says("click", on) } label: { all.contentShape(.rect) }.small(4, 12) }
    }
  }
  private func told(_ on: String) -> String { on.hasPrefix("tell when ") ? Double(on.dropFirst(10)).map { Date(timeIntervalSince1970: $0).formatted(date: .complete, time: .shortened) } ?? "" : "" }
}
struct Parting: View {
  let line: Line
  @Environment(\.letters) private var letters
  private var rule: some View { Rectangle().fill(Color.line).frame(minWidth: 16, minHeight: 1, maxHeight: 1) }
  var body: some View {
    HStack(spacing: 10) {
      rule
      if !line.pieces.blank { Text(letters.text(line.pieces.trimmed + line.how.right.map { Piece($0.text, "faint") }, size: letters.words - 2)).lineLimit(1).layoutPriority(1); rule }
    }.contentShape(.rect).modifier(Pressed(name: line.how.on))
  }
}
struct Plate: View {
  let how: How, node: Node
  @Environment(\.letters) private var letters
  var body: some View {
    if how.ink == "you" { his } else if how.edge == "quote" {
      Tree(node: node).foregroundStyle(.secondary).padding(.leading, 14).overlay(alignment: .leading) { Capsule().fill(Color.line).frame(width: 3) }
    } else {
      VStack(alignment: .leading, spacing: 8) {
        if !how.title.blank { Text(letters.text(how.title.trimmed, size: letters.words - 1, bold: true)) }
        Tree(node: node)
        if !how.foot.blank { Text(letters.text(how.foot.trimmed, size: letters.words - 1.5, ink: .dim)) }
      }.environment(\.plated, true).frame(maxWidth: .infinity, alignment: .leading).pad(14, 12)
        .background(["warn", "bad"].contains(how.ink) ? Color(how.ink == "bad" ? Ink.bad : .warn).opacity(0.1) : .wash, in: .rect(cornerRadius: 12))
        .modifier(Pressed(name: how.on))
    }
  }
  /// What a person said: a plate at the right, as in Messages, with its hour beside it, or below it on a phone.
  private var his: some View {
    let said = Hugs { Tree(node: node) }.environment(\.plated, true).pad(14, 9).background(Color.primary.opacity(0.08), in: .rect(cornerRadius: 18)), facts = HStack(spacing: 8) { Facts(pieces: how.right, size: letters.words - 1) }
    return Group {
      if phone { VStack(alignment: .trailing, spacing: 5) { said; if !how.right.blank { facts.padding(.trailing, 6) } }.padding(.leading, 44).frame(maxWidth: .infinity, alignment: .trailing) }
      else { HStack(alignment: .bottom, spacing: 8) { Spacer(minLength: 80); facts.padding(.bottom, 8); said } }
    }.padding(.vertical, 4)
  }
}
/// As wide as its words need, and no wider than it may be.
struct Hugs: Layout {
  func sizeThatFits(proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) -> CGSize {
    let one = subviews[0], wide = one.sizeThatFits(.unspecified).width
    return one.sizeThatFits(.init(width: min(wide, proposal.width ?? .infinity), height: nil))
  }
  func placeSubviews(in room: CGRect, proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) { subviews[0].place(at: room.origin, proposal: .init(room.size)) }
}

/// Lines of code with their numbers. In a view each one wraps, and in the talk what came of it stands at its right, where on a Mac a long one moves sideways.
struct Code: View {
  let lines: [Line]
  var fence = false
  @Environment(\.letters) private var letters
  @Environment(\.plated) private var plated
  @Environment(\.wraps) private var wraps
  @State private var over = false
  @State private var facts: CGFloat = 0
  /// The lines of a program that he opened on a phone.
  @State private var open: Set<Int> = []
  @State private var wide: CGFloat = 0
  /// What came of a line leaves it more than half.
  private var most: CGFloat { phone ? 150 : min(340, wide * 0.45) }
  private func came(_ n: Int) -> some View { HStack(spacing: 6) { Facts(pieces: lines[n].how.right, size: letters.words - 1) }.frame(maxWidth: most, alignment: .trailing).fixedSize(horizontal: true, vertical: false) }
  /// No pointer comes over it on a phone, so the button that copies an example always stands there, at the end of its first line, where the name of its language would cover code.
  private var copy: Bool { phone && fence }
  /// Where the code shows: each line fades out before what came of it. A ground of its own there would show, since the system tints a dark window by the desktop.
  private var free: some View {
    VStack(spacing: 0) {
      each(lines) { n, line in
        HStack(spacing: 0) {
          Rectangle()
          if !line.how.right.blank { LinearGradient(colors: [.black, .clear], startPoint: .leading, endPoint: .trailing).frame(width: 18); came(n).hidden() }
        }.frame(height: letters.high)
      }
      Rectangle()
    }
  }
  /// What came of each line, over the end of that line alone, so that the others have the whole width.
  private var beside: some View {
    VStack(alignment: .trailing, spacing: 0) {
      each(lines) { n, line in
        came(n).padding(.leading, line.how.right.blank ? 0 : 8).frame(height: letters.high)
          .opacity(over && n == 0 ? 0 : 1).contentShape(.rect).modifier(Pressed(name: line.how.on))
      }
    }.onGeometryChange(for: CGFloat.self) { $0.size.width } action: { facts = $0 }
  }
  /// On a phone nothing moves sideways: each line of a program stands in one row, and a press opens it whole. While he seeks in it all of it does.
  private func rows(_ gutter: Gutter?) -> some View {
    VStack(alignment: .leading, spacing: 0) {
      each(lines) { n, line in
        HStack(alignment: .firstTextBaseline, spacing: 0) {
          if let gutter { Text(AttributedString(gutter.rows[n].sign)).frame(width: gutter.wide, alignment: .leading) }
          Text(letters.read(line.pieces, code: true)).lineLimit(open.contains(n) ? nil : 1).lineSpacing(3).textSelection(.enabled).frame(maxWidth: .infinity, alignment: .leading)
          if !line.how.right.blank { came(n).padding(.leading, 8).contentShape(.rect).modifier(Pressed(name: line.how.on)) }
        }.frame(minHeight: letters.high).background(Color(Gutter.ground(line.how.fill) ?? .clear)).contentShape(.rect).onTapGesture { open.formSymmetricDifference([n]) }
      }
    }
  }
  var body: some View {
    let bare = wraps && !fence, whole = wraps || copy || phone && letters.hit != nil, gives = !fence && lines.contains { !$0.how.right.blank }, words = letters.lines(lines.map(\.pieces), beside: copy ? 24 : 0), gutter = Gutter(lines, letters, wraps: whole, pad: bare ? 6 : 0)
    if bare { Words(words: words, gutter: gutter) } else {
      Group {
        if whole { Words(words: words, gutter: gutter) } else if phone { rows(gutter) } else {
          ScrollView(.horizontal) { Words(words: words, hugs: true, gutter: gutter) }.scrollIndicators(.automatic).scrollBounceBehavior(.basedOnSize, axes: .horizontal).contentMargins(.trailing, min(facts, most), for: .scrollContent).frame(maxWidth: .infinity, alignment: .leading).onGeometryChange(for: CGFloat.self) { $0.size.width } action: { wide = $0 }
            .mask { if gives { free } else { Rectangle() } }.overlay(alignment: .topTrailing) { if gives { beside } }
        }
      }.padding(.horizontal, plated ? 0 : 14)
        .background(alignment: .top) { if !whole, !phone, lines.contains(where: { Gutter.ground($0.how.fill) != nil }) { VStack(spacing: 0) { each(lines) { Color(Gutter.ground($1.how.fill) ?? .clear).frame(height: letters.high) } } } }
        .padding(.vertical, plated ? 0 : 10).background(plated ? .clear : Color.wash, in: .rect(cornerRadius: 10))
        .overlay(alignment: .topTrailing) { if over || copy { Button("Copy", systemImage: "square.on.square") { copies(lines.map(\.pieces.text).joined(separator: "\n")) }.labelStyle(.iconOnly).small(11, 12).foregroundStyle(.secondary).padding(plated ? 0 : 9).help("Copy") } }
        .onHover { over = $0 }
    }
  }
}
/// What stands before lines of code, the ground behind each, and what a press on its number does.
struct Gutter: Equatable {
  struct Row: Equatable { let sign: NSAttributedString, fill, on: String }
  let rows: [Row], wide, trail: CGFloat, wraps: Bool
  init?(_ lines: [Line], _ letters: Letters, wraps: Bool, pad: CGFloat) {
    guard lines.contains(where: { !$0.how.lead.blank || Gutter.ground($0.how.fill) != nil }) else { return nil }
    let leads = lines.map(\.how.lead), bare = pad > 0 ? 0 : leads.filter { !$0.blank }.map { $0.text.prefix { $0 == " " }.count }.min() ?? 0
    rows = zip(lines, leads).map { line, lead in
      let sign = NSMutableAttributedString(attributedString: letters.lines([lead]))
      if !lead.blank { sign.deleteCharacters(in: NSRange(location: 0, length: bare)) }
      return Row(sign: sign, fill: line.how.fill, on: line.how.on)
    }
    wide = ceil(rows.map { $0.sign.size().width }.max() ?? 0) + pad; trail = pad; self.wraps = wraps
  }
  static func ground(_ fill: String) -> Ink? { ["plus": Ink.good.withAlphaComponent(0.14), "minus": .bad.withAlphaComponent(0.14), "mark": .accent.withAlphaComponent(0.16), "live": .accent.withAlphaComponent(0.08)][fill] }
}
extension EnvironmentValues { @Entry var wraps = false; @Entry var inside: Over? }

/// The rows of a view, of which only those near the screen are drawn. The head of a section stays while its rows pass below it.
struct Sections: View {
  let over: Over
  @Environment(Page.self) private var page
  var body: some View {
    ScrollViewReader { to in
      ScrollView {
        LazyVStack(alignment: .leading, spacing: 0, pinnedViews: .sectionHeaders) {
          ForEach(over.sections, id: \.self) { key in
            Color.clear.frame(height: 0).id(key)
            if let box = page.sections["\(over.id) \(key)"], case let one = box.it {
              Section {
                each(one.rows) { n, node in
                  if case .code = node { Tree(node: node).id("\(key)\n\(n)") } else { Tree(node: node).pad(14, 5).id("\(key)\n\(n)") }
                }
                if one.head != nil, !one.rows.isEmpty { Color.clear.frame(height: 14) }
              } header: { if let head = one.head { Tree(node: head).pad(14, 8).background(.bar) } }
            }
          }
        }
      }.task(id: over.goes) { await goes(to) }
    }.environment(\.wraps, true).environment(\.inside, over)
  }
  /// To the section where furb brings him, and in it to the line that is marked. How tall all before it is shows only as it is drawn.
  private func goes(_ to: ScrollViewProxy) async {
    guard over.goes.at > 0 else { return }
    let key = over.goes.key
    for n in 0..<12 {
      let lit = page.lit?()
      if lit == true { return }
      let at = page.sections["\(over.id) \(key)"]?.it.rows.firstIndex { if case .code(let lines) = $0 { lines.contains { $0.how.fill == "mark" } } else { false } }
      if lit == nil, at != nil || n < 4 { to.scrollTo(at.map { "\(key)\n\($0)" } ?? key, anchor: .top) }
      try? await Task.sleep(for: .milliseconds(60))
      if Task.isCancelled { return }
    }
  }
}
/// A field inside of a view, with what its keys do beside it.
struct Fills: View {
  let hint, said: String
  @Environment(Page.self) private var page
  @Environment(\.inside) private var inside
  @State private var text = ""
  @FocusState private var writes: Bool
  var body: some View {
    VStack(alignment: .leading, spacing: 10) {
      TextField(hint, text: $text, axis: .vertical).autocorrectionDisabled().textFieldStyle(.plain).lineLimit(1...12).focused($writes)
        .onKeyPress(keys: [.return]) { press in
          #if os(macOS)
          if press.modifiers.contains(.shift), let field = NSApp.keyWindow?.firstResponder as? NSTextView { field.insertNewlineIgnoringFieldEditor(nil); return .handled }
          #endif
          does("enter"); return .handled
        }.onKeyPress(.escape) { does("esc"); return .handled }
      if let keys = inside?.keys.filter({ $0.key == "enter" || $0.key == "esc" }) {
        HStack {
          Spacer()
          ForEach(keys.reversed(), id: \.self) { one in
            if one.key == "enter" { Button(one.does.capital) { does("enter") }.buttonStyle(.borderedProminent).tint(.filled) } else { Button("Cancel") { does("esc") }.buttonStyle(.bordered).tint(.primary) }
          }
        }.controlSize(.small)
      }
    }.onAppear { text = said; writes = true }.onChange(of: writes) { if $1 { page.lets() } }.onChange(of: text) { if $1 != said { page.holds(inside?.id); page.says("fills", $1) } }
  }
  private func does(_ key: String) { page.holds(inside?.id); page.says("key", key) }
}
/// An image of the session, whose bytes come once.
struct Shot: View {
  let sha, name, on: String, size: CGSize
  @Environment(Page.self) private var page
  var body: some View {
    if let image = page.images[sha] {
      image.resizable().aspectRatio(contentMode: .fit).frame(maxWidth: min(size.width / 2, 620), maxHeight: min(size.height / 2, 420), alignment: .leading)
        .clipShape(.rect(cornerRadius: 10)).overlay { RoundedRectangle(cornerRadius: 10).strokeBorder(Color.line) }.help(name).modifier(Pressed(name: on)).accessibilityLabel(name)
    } else { Text(name).foregroundStyle(.secondary) }
  }
}
/// A table. Where its words do not fit beside each other, as on a phone or beside the changes, each row stands as a part of its own.
struct Cells: View {
  let rows: [[[Piece]]]
  @Environment(\.letters) private var letters
  @State private var wide: CGFloat?
  /// A column takes 16 letters, or its longest text.
  private var needs: CGFloat { rows[0].indices.reduce(0) { sum, at in sum + 20 + letters.words / 2 * CGFloat(min(16, rows.map { at < $0.count ? $0[at].text.count : 0 }.max()!)) } }
  private func small(_ n: Int) -> Bool { rows.allSatisfy { n >= $0.count || $0[n].text.count < 14 } }
  var body: some View {
    Group { if phone && rows.map({ $0.reduce(0) { $0 + $1.text.count } }).max()! > 42 || needs > wide ?? .infinity { stacked } else { grid } }.frame(maxWidth: .infinity, alignment: .leading).onGeometryChange(for: CGFloat.self) { $0.size.width } action: { wide = $0 }
  }
  private var grid: some View {
    Grid(alignment: .topLeading, horizontalSpacing: 20, verticalSpacing: 0) {
      each(rows) { n, row in
        if n > 0 { Divider().gridCellUnsizedAxes(.horizontal) }
        GridRow {
          each(row) { at, cell in
            Text(letters.past { Node.cells([Array(rows[..<n].joined() + row[..<at])]).count(letters.seeks) }.read(cell.trimmed, size: letters.words - (n == 0 ? 1.5 : 0.5), bold: n == 0, ink: n == 0 ? .dim : .words)).lineSpacing(3).textSelection(.enabled)
              .fixedSize(horizontal: small(at), vertical: true).frame(maxWidth: small(at) ? nil : .infinity, alignment: .leading).padding(.vertical, 8)
          }
        }
      }
    }
  }
  /// A cell behind the name of its column, where more than one could be meant.
  private func named(_ at: Int, _ cell: [Piece]) -> [Piece] { rows[0].count > 2 && at < rows[0].count ? [Piece(rows[0][at].text + "  ", "faint")] + cell : cell }
  private var stacked: some View {
    VStack(alignment: .leading, spacing: 0) {
      each(Array(rows.dropFirst())) { n, row in
        if n > 0 { Divider() }
        VStack(alignment: .leading, spacing: 5) {
          HStack(alignment: .firstTextBaseline) {
            Text(letters.text(row.first ?? [], bold: true)).lineSpacing(3)
            Spacer(minLength: 12)
            each(row) { if $0 > 0, small($0) { Text(letters.text(named($0, $1), ink: .dim)).monospacedDigit() } }
          }
          each(row) { if $0 > 0, !small($0) { Text(letters.text(named($0, $1), size: letters.words - 1, ink: .dim)).lineSpacing(3) } }
        }.padding(.vertical, 11)
      }
    }.padding(.horizontal, 14).background(Color.wash, in: .rect(cornerRadius: 12))
  }
}

/// Each of them with its place among them.
func each<One, Drawn: View>(_ all: [One], @ViewBuilder _ draws: @escaping (Int, One) -> Drawn) -> some View { ForEach(Array(all.enumerated()), id: \.offset) { draws($0, $1) } }
extension View {
  func pad(_ sides: CGFloat, _ ends: CGFloat) -> some View { padding(.horizontal, sides).padding(.vertical, ends) }
  /// Hears a press so far around it too, and keeps its size.
  func reach(_ sides: CGFloat, _ ends: CGFloat) -> some View { pad(sides, ends).contentShape(.rect).pad(-sides, -ends) }
  /// A button drawn as a sign or a word alone. A finger needs 44 points, so on a phone it hears a press around it too.
  @ViewBuilder func small(_ sides: CGFloat, _ ends: CGFloat) -> some View { if phone { buttonStyle(Reaches(sides: sides, ends: ends)) } else { buttonStyle(.borderless) } }
}
struct Reaches: ButtonStyle {
  let sides, ends: CGFloat
  func makeBody(configuration one: Configuration) -> some View { one.label.reach(sides, ends).opacity(one.isPressed ? 0.5 : 1) }
}
func copies(_ words: String) {
  #if os(macOS)
  NSPasteboard.general.clearContents(); NSPasteboard.general.setString(words, forType: .string)
  #else
  UIPasteboard.general.string = words
  #endif
}

extension Seen { func inside<One: Seen>(_ kind: One.Type) -> [One] { (self as? One).map { [$0] } ?? subviews.flatMap { $0.inside(kind) } } }
/// Lines of code with what stands before and behind each, and words that are sought, as both systems show them.
extension Paper {
  /// What is new of it. `lit` and `shows` of the page then ask here.
  func takes(_ words: NSAttributedString, _ new: Gutter?) {
    if gutter != new { gutter = new; if new?.rows.contains(where: { $0.fill == "mark" }) == true { page?.lit = { [weak self] in self?.lit() } } }
    if signs.isEqual(to: words) { return }
    sets(words); begins = [0]
    if new != nil { for (n, sign) in words.string.utf16.enumerated() where sign == 10 { begins.append(n + 1) } }
    words.enumerateAttribute(.hit, in: NSRange(location: 0, length: words.length)) { yes, at, _ in if yes != nil { page?.shows = { [weak self] in self?.shows(at) ?? false } } }
  }
  /// Where a line stands, with all the rows into which it breaks.
  private func place(_ n: Int) -> CGRect {
    let ends = n + 1 < begins.count ? begins[n + 1] : signs.length
    if ends <= begins[n] { let last = lays.extraLineFragmentRect; return CGRect(x: 0, y: last.minY, width: bounds.width, height: last.height) }
    let those = lays.glyphRange(forCharacterRange: NSRange(location: begins[n], length: ends - begins[n]), actualCharacterRange: nil)
    let first = lays.lineFragmentRect(forGlyphAt: those.location, effectiveRange: nil), last = lays.lineFragmentRect(forGlyphAt: max(NSMaxRange(those) - 1, those.location), effectiveRange: nil)
    return CGRect(x: 0, y: first.minY, width: bounds.width, height: last.maxY - first.minY)
  }
  func line(_ y: CGFloat) -> Int {
    guard signs.length > 0 else { return 0 }
    if y >= lays.extraLineFragmentRect.minY, lays.extraLineFragmentRect.height > 0 { return begins.count - 1 }
    let sign = lays.characterIndexForGlyph(at: lays.glyphIndex(for: CGPoint(x: 0, y: y), in: room))
    return max((begins.firstIndex { $0 > sign } ?? begins.count) - 1, 0)
  }
  /// The line whose number stands at this place, where a press on it does something.
  func number(_ at: CGPoint) -> Int? {
    guard let gutter, at.x >= 0, at.x < gutter.wide, bounds.contains(at), case let n = line(at.y), gutter.rows.indices.contains(n), !gutter.rows[n].on.isEmpty else { return nil }
    return n
  }
  /// Draws what is not of the words, and gives where each of these lines stands.
  @discardableResult func paints(_ dirty: CGRect, _ picks: ClosedRange<Int>? = nil) -> [Int: CGRect] {
    guard let gutter, gutter.rows.count == begins.count, case let first = line(dirty.minY) else { return [:] }
    let those = Dictionary(uniqueKeysWithValues: (first...max(line(dirty.maxY), first)).map { ($0, place($0)) })
    for (n, at) in those {
      if gutter.wraps, let ink = picks?.contains(n) == true ? Ink.accent.withAlphaComponent(0.22) : Gutter.ground(gutter.rows[n].fill) { ink.setFill(); Outline(rect: at).fill() }
      gutter.rows[n].sign.draw(at: CGPoint(x: gutter.trail, y: at.minY))
    }
    return those
  }
  /// Whether the line that is marked stands on the screen, to which it goes. Nothing when none is.
  func lit() -> Bool? {
    guard window != nil, let n = gutter?.rows.firstIndex(where: { $0.fill == "mark" }), begins.indices.contains(n) else { return nil }
    return shows(NSRange(location: begins[n], length: 0))
  }
  /// Brings some of its words onto the screen, with room around them.
  func shows(_ at: NSRange) -> Bool {
    guard window != nil, NSMaxRange(at) <= signs.length else { return false }
    let place = lays.boundingRect(forGlyphRange: lays.glyphRange(forCharacterRange: at, actualCharacterRange: nil), in: room).offsetBy(dx: gutter?.wide ?? 0, dy: 0)
    var stands = true, around = enclosingScrollView
    // A view scrolls only the one right around it, which here moves a long line sideways.
    while let one = around {
      let all = one.inner, free = one.sight, here = convert(place, to: all)
      if !free.contains(here) {
        stands = false
        one.moves(here.minX < free.minX || here.maxX > free.maxX ? here.midX - free.midX : 0, here.minY < free.minY || here.maxY > free.maxY ? here.midY - free.midY : 0)
      }
      around = one.superview?.enclosingScrollView
    }
    return stands
  }
}
